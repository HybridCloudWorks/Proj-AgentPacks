#!/usr/bin/env python3
"""Build and verify an evidence manifest for a folder of collected evidence.

The manifest lists every regular file under a folder with its relative path,
size, SHA-256 digest and modification time in UTC, together with the collector
and the source the evidence came from. It lets a reviewer confirm later that
the evidence set is the one that was collected: nothing missing, nothing
added, nothing changed.

This tool checks files on local disk. It never contacts a network, never
follows a symbolic link, and never copies file contents into its output: a
file is read only to compute its digest.

`build` needs --collected-at, an ISO 8601 time with a UTC offset or "Z" that
the caller supplies, and it refuses to replace an existing manifest unless
--force is given: a new collection gets a new dated manifest and the old one
is kept. The manifest is written to the path given with -o, which may be
inside or outside the evidence folder; the tool does not restrict it.

`verify` also compares the entries it skips (symbolic links, junctions and
special files) with the manifest's `skipped_links` list: one that was added
or removed since the build is a difference. It checks the manifest header
first: `schema`, and that `file_count` and `total_bytes` agree with the file
entries. Empty folders are not recorded in a manifest, so an added or removed
empty folder is not detected.

Exit codes: 0 the folder matches the manifest (or the build succeeded),
1 differences were found, 2 usage error or unreadable input, including a
--collected-at value that is not a time, an output file that already
exists, and a manifest whose header does not agree with its entries.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

SCHEMA = "evidence-manifest/1"
CHUNK = 1024 * 1024
MAX_MANIFEST_BYTES = 64 * 1024 * 1024


class InputError(Exception):
    """Raised for unreadable or malformed input; mapped to exit code 2."""


def _printable(value: object) -> str:
    """Escape control and other non-printing characters, so a file name cannot start an output line of its own."""
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in str(value))


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """Build a JSON object, refusing a key that appears twice: the later value would silently replace the first."""
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key[:80]!r} in a JSON object")
        result[key] = value
    return result


def _is_link(path: str) -> bool:
    if os.path.islink(path):
        return True
    isjunction = getattr(os.path, "isjunction", None)
    return bool(isjunction and isjunction(path))


def _inside(root_real: str, path: str) -> bool:
    real = os.path.realpath(path)
    try:
        return os.path.commonpath([root_real, real]) == root_real
    except ValueError:
        return False


def _sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def _utc(timestamp: float) -> str:
    moment = datetime.fromtimestamp(int(timestamp), tz=timezone.utc)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def scan(folder: str, exclude: str | None = None) -> tuple[list[dict], list[str]]:
    """Return (file entries, skipped link paths), both sorted by path."""
    if not os.path.isdir(folder):
        raise InputError(f"not a folder: {folder}")
    root_real = os.path.realpath(folder)
    exclude_real = os.path.realpath(exclude) if exclude else None
    entries: list[dict] = []
    skipped: list[str] = []

    def fail(error: OSError) -> None:
        raise InputError(f"cannot read folder entry: {error}")

    for current, dirnames, filenames in os.walk(folder, followlinks=False, onerror=fail):
        dirnames.sort()
        for name in list(dirnames):
            full = os.path.join(current, name)
            if _is_link(full) or not _inside(root_real, full):
                dirnames.remove(name)
                skipped.append(_relative(folder, full))
        for name in sorted(filenames):
            full = os.path.join(current, name)
            # The link test comes first: a link that points at the manifest is still a link, and it is listed.
            if _is_link(full) or not _inside(root_real, full):
                skipped.append(_relative(folder, full))
                continue
            if exclude_real and os.path.realpath(full) == exclude_real:
                continue
            if not os.path.isfile(full):
                skipped.append(_relative(folder, full))
                continue
            try:
                info = os.lstat(full)
                digest = _sha256(full)
            except OSError as error:
                raise InputError(f"cannot read file: {_relative(folder, full)}: {error.strerror}")
            try:
                modified = _utc(info.st_mtime)
            except (OverflowError, ValueError, OSError):
                raise InputError(f"modification time is out of range: {_relative(folder, full)}")
            entries.append(
                {
                    "path": _relative(folder, full),
                    "size_bytes": info.st_size,
                    "sha256": digest,
                    "modified_utc": modified,
                }
            )
    entries.sort(key=lambda item: item["path"])
    skipped.sort()
    return entries, skipped


def _relative(folder: str, full: str) -> str:
    return os.path.relpath(full, folder).replace(os.sep, "/")


def collection_time(value: str) -> str:
    """Return the caller's collection time unchanged apart from surrounding spaces, or raise InputError."""
    text = value.strip()
    try:
        moment = datetime.fromisoformat(text[:-1] + "+00:00" if text.endswith(("Z", "z")) else text)
    except ValueError:
        moment = None
    if moment is None or moment.tzinfo is None or "T" not in text.upper():
        raise InputError("--collected-at must be an ISO 8601 time with a UTC offset, for example 2026-12-09T15:00:00Z")
    return text


def build(args: argparse.Namespace) -> int:
    for label, value in (("--collector", args.collector), ("--source", args.source)):
        if not value.strip():
            raise InputError(f"{label} must not be empty")
    collected_at = collection_time(args.collected_at)
    if os.path.lexists(args.output) and not args.force:
        raise InputError(f"manifest already exists: {args.output}; write a new dated manifest and keep the old one, "
                         "or pass --force to replace it")
    entries, skipped = scan(args.folder, exclude=args.output)
    for entry in entries:
        entry["collector"] = args.collector
        entry["source"] = args.source
    manifest = {
        "schema": SCHEMA,
        "collector": args.collector,
        "source": args.source,
        "collected_at": collected_at,
        "file_count": len(entries),
        "total_bytes": sum(entry["size_bytes"] for entry in entries),
        "files": entries,
        "skipped_links": skipped,
    }
    text = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    try:
        with open(args.output, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError as error:
        raise InputError(f"cannot write manifest: {error.strerror}")
    print(f"wrote {_printable(args.output)}: {len(entries)} files, {len(skipped)} links skipped")
    return 0


def load_manifest(path: str) -> dict:
    try:
        with open(path, "rb") as handle:
            data = handle.read(MAX_MANIFEST_BYTES + 1)
    except OSError as error:
        raise InputError(f"cannot read manifest: {error.strerror}")
    if len(data) > MAX_MANIFEST_BYTES:
        raise InputError(f"manifest is larger than {MAX_MANIFEST_BYTES} bytes")
    try:
        manifest = json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    except RecursionError:
        raise InputError("manifest is not valid JSON: it is nested too deeply")
    except ValueError as error:
        raise InputError(f"manifest is not valid JSON: {error}")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        raise InputError("manifest has no 'files' list")
    seen: set[str] = set()
    for entry in manifest["files"]:
        if not isinstance(entry, dict):
            raise InputError("manifest file entry is not an object")
        path_value = entry.get("path")
        if not isinstance(path_value, str) or not path_value:
            raise InputError("manifest file entry has no 'path'")
        parts = path_value.split("/")
        if path_value.startswith("/") or "\\" in path_value or ":" in parts[0] or ".." in parts:
            raise InputError(f"manifest path is not a clean relative path: {path_value}")
        if path_value in seen:
            raise InputError(f"manifest lists a path twice: {path_value}")
        seen.add(path_value)
        size = entry.get("size_bytes")
        if not isinstance(entry.get("sha256"), str) or not isinstance(size, int):
            raise InputError(f"manifest entry lacks sha256 or size_bytes: {path_value}")
        if isinstance(size, bool) or size < 0:
            raise InputError(f"manifest entry size_bytes must be a whole number of bytes: {path_value}")
    if manifest.get("schema") != SCHEMA:
        raise InputError(f"manifest schema must be {SCHEMA!r}")
    for field, actual in (("file_count", len(manifest["files"])),
                          ("total_bytes", sum(entry["size_bytes"] for entry in manifest["files"]))):
        stated = manifest.get(field)
        if isinstance(stated, bool) or not isinstance(stated, int) or stated != actual:
            raise InputError(f"manifest header {field} does not agree with its file entries ({actual})")
    recorded = manifest.get("skipped_links", [])
    if not isinstance(recorded, list) or not all(isinstance(item, str) for item in recorded):
        raise InputError("manifest 'skipped_links' must be a list of paths")
    return manifest


def verify(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.manifest)
    entries, skipped = scan(args.folder, exclude=args.manifest)
    expected = {entry["path"]: entry for entry in manifest["files"]}
    actual = {entry["path"]: entry for entry in entries}
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    changed = []
    time_only = []
    for path in sorted(set(expected) & set(actual)):
        want, have = expected[path], actual[path]
        reasons = []
        if want["sha256"].lower() != have["sha256"]:
            reasons.append("sha256")
        if want["size_bytes"] != have["size_bytes"]:
            reasons.append("size_bytes")
        if reasons:
            changed.append({"path": path, "differs": reasons})
        elif want.get("modified_utc") not in (None, have["modified_utc"]):
            time_only.append(path)
    recorded = set(manifest.get("skipped_links", []))
    skipped_new = sorted(set(skipped) - recorded)
    skipped_gone = sorted(recorded - set(skipped))
    match = not (missing or extra or changed or skipped_new or skipped_gone)
    result = {
        "result": "match" if match else "differences",
        "files_in_manifest": len(expected),
        "files_in_folder": len(actual),
        "missing": missing,
        "extra": extra,
        "changed": changed,
        "modified_time_only": time_only,
        "skipped_links": skipped,
        "skipped_not_in_manifest": skipped_new,
        "skipped_only_in_manifest": skipped_gone,
    }
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"result: {result['result']}")
        print(f"files in manifest: {len(expected)}; files in folder: {len(actual)}")
        for label, items in (("missing", missing), ("extra", extra)):
            print(f"{label}: {len(items)}")
            for item in items:
                print(f"  {_printable(item)}")
        print(f"changed: {len(changed)}")
        for item in changed:
            print(f"  {_printable(item['path'])} ({', '.join(item['differs'])})")
        print(f"modified time only (content identical, not a difference): {len(time_only)}")
        for item in time_only:
            print(f"  {_printable(item)}")
        print(f"links skipped, never followed: {len(skipped)}")
        for item in skipped:
            print(f"  {_printable(item)}")
        for label, items in (("skipped now but not in the manifest", skipped_new),
                             ("skipped in the manifest but not found now", skipped_gone)):
            print(f"{label}: {len(items)}")
            for item in items:
                print(f"  {_printable(item)}")
    return 0 if match else 1


def parser() -> argparse.ArgumentParser:
    top = argparse.ArgumentParser(
        prog="evidence_manifest.py",
        description=(
            "Build or verify an EVIDENCE-MANIFEST: relative path, size, SHA-256 and "
            "modification time (UTC) for every regular file in an evidence folder, with "
            "collector and source. Local files only; symbolic links are listed and never "
            "followed; file contents never appear in the output. build needs --collected-at and "
            "does not replace an existing manifest without --force. verify also reports a link or "
            "special file added or removed since the build as a difference. "
            "Exit 0 match or built, 1 differences, 2 usage or unreadable input."
        ),
    )
    commands = top.add_subparsers(dest="command", required=True)

    make = commands.add_parser("build", help="walk a folder and write a manifest")
    make.add_argument("folder", help="evidence folder to walk")
    make.add_argument("--collector", required=True, help="person, role or agent that collected the evidence")
    make.add_argument("--source", required=True, help="where it came from, for example the system and scope")
    make.add_argument(
        "--collected-at",
        required=True,
        help="collection time to record, ISO 8601 with a UTC offset or Z, for example 2026-12-09T15:00:00Z; "
        "supplied by the caller so output stays deterministic",
    )
    make.add_argument(
        "-o",
        "--output",
        required=True,
        help="manifest file to write (JSON); any path the caller chooses, inside or outside the evidence folder",
    )
    make.add_argument(
        "--force",
        action="store_true",
        help="replace an existing manifest file; without it an existing file is never overwritten",
    )
    make.set_defaults(run=build)

    check = commands.add_parser("verify", help="compare a folder with a manifest")
    check.add_argument("manifest", help="manifest file written by build")
    check.add_argument("folder", help="evidence folder to compare")
    check.add_argument("--json", action="store_true", help="print the comparison as JSON")
    check.set_defaults(run=verify)
    return top


def _safe_output() -> None:
    """Keep a character the console or pipe cannot encode from raising: it is written as a backslash escape."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _safe_output()
    args = parser().parse_args(argv)
    try:
        return args.run(args)
    except InputError as error:
        print(f"error: {_printable(error)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
