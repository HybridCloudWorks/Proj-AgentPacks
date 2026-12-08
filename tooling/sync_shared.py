#!/usr/bin/env python3
"""Copy each shared primitive into every pack that ships it, or check that every copy is identical.

A shared primitive (skill, agent, instruction or prompt) ships under the same name in several packs. All of those
packs install it into the same user-profile location, so a later install overwrites an earlier one harmlessly only
when every copy is identical. The canonical copies live in shared-primitives/, laid out like a pack's .apm/ folder:

  shared-primitives/skills/<name>/                      -> <pack>/.apm/skills/<name>/
  shared-primitives/agents/<name>.agent.md              -> <pack>/.apm/agents/<name>.agent.md
  shared-primitives/instructions/<name>.instructions.md -> <pack>/.apm/instructions/<name>.instructions.md
  shared-primitives/prompts/<name>.prompt.md            -> <pack>/.apm/prompts/<name>.prompt.md

shared-primitives/consumers.json lists, per kind, the packs that ship each name. Edit the canonical copy, then run
this script; never edit a pack's copy.

A pack's copy is replaced only when it is missing or still matches the version that was synchronized last. A copy
that matches neither that version nor the canonical one was changed in the pack: it is a conflict, nothing at all
is written, and the copy is replaced only when it is named with --overwrite.

shared-primitives/checksums.json is the record of what was synchronized last. This script writes it; never edit it
by hand. It holds the SHA-256 of every shared file, taken over the bytes with CRLF line endings turned into LF, so
the same content gives the same checksum on every operating system.

shared-primitives/foundation.json is optional and the repository has none now. Where one exists it is maintained by
hand: it names a versioned set of shared skills, the version of the set and of each skill, and the version each
consuming pack was validated against; a skill in it whose content changed must have its version, and the version of
the set, raised before it is synchronized. The Draw.io foundation that used it was retired on 2026-12-08: the six
cloud packs own their Draw.io skills and this script no longer copies or checks them.

Usage: python tooling/sync_shared.py [--check | --dry-run] [--overwrite PATH ...]
  --check      write nothing; exit 1 when a copy differs from its canonical copy, a listed pack is missing, a pack
               that is not listed ships a primitive with a shared name, the checksum record is out of date, or the
               foundation metadata is invalid
  --dry-run    write nothing; print what a run would create, update or refuse, and exit 1 when it would refuse
  --overwrite  replace this conflicting copy; PATH is the copy as the conflict message prints it. Repeatable
After copying, the script regenerates tests/skill-coverage.yml for every pack whose skills changed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parents[1]
SHARED = "shared-primitives"
CHECKSUMS = "checksums.json"
FOUNDATION = "foundation.json"
ALGORITHM = "sha256-lf"
CHECKSUMS_ABOUT = ("Written by tooling/sync_shared.py; do not edit by hand. The SHA-256 of every shared primitive file as last "
                   "synchronized, over the file's bytes with CRLF line endings turned into LF. 'digest' is the SHA-256 of the "
                   "sorted '<file sha256>  <path>' lines of one primitive. 'foundation' is the foundation version and skill "
                   "versions that were synchronized with these checksums.")
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
IGNORED = {"__pycache__", ".pytest_cache"}
# kind -> (folder under .apm and under shared-primitives, file suffix; None means the primitive is a folder)
KINDS = {"skills": ("skills", None), "agents": ("agents", ".agent.md"),
         "instructions": ("instructions", ".instructions.md"), "prompts": ("prompts", ".prompt.md")}


def files(path: Path) -> dict[str, bytes]:
    """Relative path to content for a primitive file or folder, ignoring caches and line-ending differences."""
    if path.is_file():
        return {path.name: path.read_bytes().replace(b"\r\n", b"\n")}
    if not path.is_dir():
        return {}
    return {p.relative_to(path).as_posix(): p.read_bytes().replace(b"\r\n", b"\n") for p in sorted(path.rglob("*"))
            if p.is_file() and not (IGNORED & set(p.relative_to(path).parts)) and p.suffix != ".pyc"}


def locate(root: Path, kind: str, name: str) -> Path:
    folder, suffix = KINDS[kind]
    return root / folder / (name if suffix is None else name + suffix)


def manifest(repo: Path = REPO) -> dict[str, dict[str, list[str]]]:
    data = json.loads((repo / SHARED / "consumers.json").read_text(encoding="utf-8"))
    unknown = set(data) - set(KINDS) - {"about"}
    if unknown:
        raise SystemExit(f"{SHARED}/consumers.json has unknown sections: {sorted(unknown)}")
    return {kind: data.get(kind, {}) for kind in KINDS}


def checksums(content: dict[str, bytes]) -> dict[str, object]:
    """Checksum entry for one primitive: a SHA-256 per file and one digest for the set, both independent of line endings."""
    per_file = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(content.items())}
    lines = "".join(f"{value}  {name}\n" for name, value in per_file.items())
    return {"digest": hashlib.sha256(lines.encode("utf-8")).hexdigest(), "files": per_file}


def read_json(path: Path) -> dict | None:
    """The JSON object in a file, or None when the file does not exist."""
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise SystemExit(f"{path.name} is not valid JSON: {error}")
    if not isinstance(data, dict):
        raise SystemExit(f"{path.name} must hold a JSON object")
    return data


def foundation(repo: Path = REPO) -> dict | None:
    """The hand-maintained foundation metadata, or None when the repository has none."""
    return read_json(repo / SHARED / FOUNDATION)


def record(repo: Path = REPO) -> dict:
    """The checksum record of the last synchronization; empty when there has been none."""
    data = read_json(repo / SHARED / CHECKSUMS) or {}
    sections = [data.get(kind, {}) for kind in KINDS]
    entries = [entry for section in sections if isinstance(section, dict) for entry in section.values()]
    if not all(isinstance(item, dict) for item in sections + entries + [data.get("foundation", {})]):
        raise SystemExit(f"{SHARED}/{CHECKSUMS} is malformed; restore it from version control")
    return data


def expected_record(repo: Path = REPO) -> dict:
    """The checksum record that matches the canonical copies and the foundation metadata as they are now."""
    result: dict[str, object] = {"about": CHECKSUMS_ABOUT, "algorithm": ALGORITHM}
    meta = foundation(repo)
    if meta is not None:
        result["foundation"] = {"version": meta.get("version"), "skills": meta.get("skills")}
    for kind, names in manifest(repo).items():
        entries = {name: checksums(files(locate(repo / SHARED, kind, name))) for name in sorted(names)}
        if entries:
            result[kind] = entries
    return result


def version_of(value: object) -> tuple[int, int, int] | None:
    match = SEMVER.fullmatch(value) if isinstance(value, str) else None
    return (int(match[1]), int(match[2]), int(match[3])) if match else None


def foundation_problems(repo: Path = REPO) -> list[str]:
    """Everything wrong with the foundation metadata; empty when it is valid or the repository has none."""
    meta = foundation(repo)
    if meta is None:
        return []
    where = f"{SHARED}/{FOUNDATION}"
    problems = []
    unknown = set(meta) - {"about", "name", "version", "skills", "consumers"}
    if unknown:
        problems.append(f"{where} has unknown sections: {sorted(unknown)}")
    current = version_of(meta.get("version"))
    if current is None:
        problems.append(f"{where}: version must be a semantic version such as 1.0.0")
    skills, consumers = meta.get("skills"), meta.get("consumers")
    if not isinstance(skills, dict) or not skills:
        return problems + [f"{where}: skills must map each foundation skill to its version"]
    if not isinstance(consumers, dict) or not consumers:
        return problems + [f"{where}: consumers must map each consuming pack to the foundation version it was validated against"]
    shared_skills = manifest(repo)["skills"]
    for name, value in sorted(skills.items()):
        if version_of(value) is None:
            problems.append(f"{where}: skill {name} must have a semantic version such as 1.0.0")
        if name not in shared_skills:
            problems.append(f"{where}: skill {name} is not a shared skill in {SHARED}/consumers.json")
        elif sorted(shared_skills[name]) != sorted(consumers):
            problems.append(f"{where}: skill {name} is shipped by {sorted(shared_skills[name])} but the consumers are {sorted(consumers)}")
    for pack, value in sorted(consumers.items()):
        declared = version_of(value)
        if declared is None:
            problems.append(f"{where}: consumer {pack} must declare a semantic version such as 1.0.0")
        elif current is not None and (declared[0] != current[0] or declared > current):
            problems.append(f"{where}: consumer {pack} was validated against {value}, which is not compatible with foundation {meta['version']}")
    # A foundation skill whose content changed since the last synchronization must carry a higher version.
    last = record(repo)
    before = last.get("foundation", {})
    before_skills = before.get("skills") if isinstance(before.get("skills"), dict) else {}
    recorded = last.get("skills", {})
    raised = False
    for name, value in sorted(skills.items()):
        old, new = version_of(before_skills.get(name)), version_of(value)
        if old is None or new is None:
            continue
        if new < old:
            problems.append(f"{where}: skill {name} went from {before_skills[name]} down to {value}")
        raised = raised or new > old
        content = files(locate(repo / SHARED, "skills", name))
        if new == old and name in recorded and checksums(content)["digest"] != recorded[name].get("digest"):
            problems.append(f"{where}: skill {name} changed since it was synchronized as {value}; raise its version")
            raised = True
    old_set = version_of(before.get("version"))
    removed = sorted(set(before_skills) - set(skills))
    if removed and current is not None and old_set is not None and current[0] <= old_set[0]:
        problems.append(f"{where}: {', '.join(removed)} left the foundation; removing or renaming a skill needs a major version above {before['version']}")
    if current is not None and old_set is not None:
        if current < old_set:
            problems.append(f"{where}: the foundation went from {before['version']} down to {meta['version']}")
        elif current == old_set and raised:
            problems.append(f"{where}: a foundation skill changed; raise the foundation version above {meta['version']}")
    return problems


def packs_in(repo: Path) -> list[str]:
    return sorted(p.name for p in repo.iterdir() if p.is_dir() and (p / "apm.yml").is_file())


def drift(repo: Path = REPO) -> list[str]:
    """Every way the packs disagree with shared-primitives/; empty when all copies are current."""
    problems = []
    packs = packs_in(repo)
    for kind, names in manifest(repo).items():
        for name, listed in sorted(names.items()):
            canonical_path = locate(repo / SHARED, kind, name)
            canonical = files(canonical_path)
            if not canonical or (kind == "skills" and "SKILL.md" not in canonical):
                problems.append(f"{canonical_path.relative_to(repo).as_posix()} is missing")
                continue
            for pack in listed:
                if pack not in packs:
                    problems.append(f"{pack} is listed for {kind} {name} but is not a pack in this repository")
                    continue
                copy_path = locate(repo / pack / ".apm", kind, name)
                copy = files(copy_path)
                if copy != canonical:
                    changed = sorted(k for k in set(copy) | set(canonical) if copy.get(k) != canonical.get(k))
                    problems.append(f"{copy_path.relative_to(repo).as_posix()} differs from the shared copy: {', '.join(changed[:6])}")
            for pack in packs:
                if pack not in listed and locate(repo / pack / ".apm", kind, name).exists():
                    problems.append(f"{pack} ships {kind[:-1]} {name} but is not listed for it in {SHARED}/consumers.json")
    problems += foundation_problems(repo)
    stored = record(repo)
    if stored and stored != expected_record(repo):
        problems.append(f"{SHARED}/{CHECKSUMS} is out of date; run python tooling/sync_shared.py")
    elif not stored and foundation(repo) is not None:
        problems.append(f"{SHARED}/{CHECKSUMS} is missing; run python tooling/sync_shared.py")
    return problems


class Blocked(Exception):
    """Synchronization would overwrite a copy that was changed in a pack, or the metadata is invalid. Nothing was written."""

    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def canonical_problems(repo: Path = REPO) -> list[str]:
    """Listed primitives whose canonical copy is missing or empty. Copying one would delete every pack's copy."""
    problems = []
    for kind, names in manifest(repo).items():
        for name in sorted(names):
            path = locate(repo / SHARED, kind, name)
            content = files(path)
            if not content or (kind == "skills" and "SKILL.md" not in content):
                problems.append(f"{path.relative_to(repo).as_posix()} is missing")
    return problems


def plan(repo: Path = REPO) -> list[tuple[str, str, str, str]]:
    """Every copy that is not current, as (state, copy path, kind, name). sync() writes exactly these and nothing else.

    missing:  the pack has no copy, or only an empty or cache-only folder; it is created.
    outdated: the copy still matches the version synchronized last; it is replaced.
    conflict: the copy matches neither that version nor the canonical one, so it was changed in the pack.
    A primitive whose canonical copy is missing or empty is left out; canonical_problems() reports it.
    """
    stored = record(repo)
    broken = set(canonical_problems(repo))
    steps = []
    for kind, names in manifest(repo).items():
        for name, listed in sorted(names.items()):
            source = locate(repo / SHARED, kind, name)
            if f"{source.relative_to(repo).as_posix()} is missing" in broken:
                continue
            canonical = files(source)
            entry = stored.get(kind, {}).get(name, {})
            for pack in listed:
                if not (repo / pack / "apm.yml").is_file():
                    continue
                dest = locate(repo / pack / ".apm", kind, name)
                copy = files(dest)
                if copy == canonical:
                    continue
                if not copy and not dest.is_file():
                    state = "missing"
                else:
                    state = "outdated" if checksums(copy)["digest"] == entry.get("digest") else "conflict"
                steps.append((state, dest.relative_to(repo).as_posix(), kind, name))
    return steps


def copy_paths(overwrite: tuple[str, ...] | list[str]) -> set[str]:
    """--overwrite values as repository-relative POSIX paths, the same on every operating system."""
    return {str(PurePosixPath(item.replace("\\", "/"))) for item in overwrite}


def blockers(repo: Path = REPO, overwrite: tuple[str, ...] | list[str] = ()) -> list[str]:
    """Why a synchronization must not write anything; empty when it may run."""
    allowed = copy_paths(overwrite)
    conflicts = {path for state, path, _, _ in plan(repo) if state == "conflict"}
    problems = canonical_problems(repo)
    problems += [f"{path} was changed in the pack and matches neither the shared copy nor the version synchronized last; "
                 f"move the change to {SHARED}/ or rerun with --overwrite {path}" for path in sorted(conflicts - allowed)]
    problems += [f"--overwrite {path} does not name a conflicting copy" for path in sorted(allowed - conflicts)]
    return problems + foundation_problems(repo)


def sync(repo: Path = REPO, overwrite: tuple[str, ...] | list[str] = ()) -> list[str]:
    """Copy each canonical primitive into its listed packs; return the packs that changed.

    Raises Blocked, having written nothing, when a copy was changed in a pack and is not named in overwrite, when a
    canonical copy is missing, or when the foundation metadata is invalid.
    """
    problems = blockers(repo, overwrite)
    if problems:
        raise Blocked(problems)
    changed, skills_changed = set(), set()
    for _, path, kind, name in plan(repo):
        source, dest = locate(repo / SHARED, kind, name), repo / path
        pack = path.split("/", 1)[0]
        if dest.is_dir():
            shutil.rmtree(dest)
        elif dest.exists():
            dest.unlink()
        dest.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, dest, ignore=shutil.ignore_patterns(*IGNORED, "*.pyc"))
            skills_changed.add(pack)
        else:
            shutil.copyfile(source, dest)
        changed.add(pack)
    if skills_changed:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import skill_coverage  # noqa: E402
        for pack in sorted(skills_changed):
            (repo / pack / "tests" / "skill-coverage.yml").write_text(skill_coverage.render(skill_coverage.build(repo / pack)), encoding="utf-8")
    expected = expected_record(repo)
    if record(repo) != expected:
        (repo / SHARED / CHECKSUMS).write_bytes((json.dumps(expected, indent=2) + "\n").encode("utf-8"))
    return sorted(changed)


def preview(repo: Path = REPO, overwrite: tuple[str, ...] | list[str] = ()) -> tuple[list[str], list[str]]:
    """What a synchronization would do, as lines to print, and why it would refuse. Writes nothing."""
    allowed = copy_paths(overwrite)
    words = {"missing": "would create", "outdated": "would update"}
    lines, skill_packs = [], set()
    for state, path, kind, _ in plan(repo):
        if state == "conflict":
            lines.append(f"{'would overwrite' if path in allowed else 'conflict'}: {path}")
        else:
            lines.append(f"{words[state]}: {path}")
        if kind == "skills":
            skill_packs.add(path.split("/", 1)[0])
    lines += [f"would regenerate: {pack}/tests/skill-coverage.yml" for pack in sorted(skill_packs)]
    if record(repo) != expected_record(repo):
        lines.append(f"would update: {SHARED}/{CHECKSUMS}")
    return lines, blockers(repo, overwrite)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--dry-run", action="store_true")
    parser.add_argument("--overwrite", action="append", default=[], metavar="PATH")
    args = parser.parse_args()
    if args.check and args.overwrite:
        parser.error("--overwrite has no effect with --check")
    if args.dry_run:
        lines, refused = preview(overwrite=args.overwrite)
        for line in lines + refused:
            print(line)
        print(f"dry run: {len(lines)} change(s), {len(refused)} reason(s) to refuse; nothing was written")
        return 1 if refused else 0
    if not args.check:
        try:
            changed = sync(overwrite=args.overwrite)
        except Blocked as blocked:
            for line in blocked.problems:
                print(line)
            print(f"refused: {len(blocked.problems)} problem(s); nothing was written. Preview with --dry-run")
            return 1
        print(f"updated {len(changed)} pack(s): {', '.join(changed) or 'none'}")
    problems = drift()
    for line in problems:
        print(line)
    counts = {kind: (len(names), sum(len(v) for v in names.values())) for kind, names in manifest().items()}
    summary = ", ".join(f"{n} {kind} in {c} copies" for kind, (n, c) in counts.items() if n)
    print(f"shared: {summary}; {'all identical' if not problems else f'{len(problems)} problem(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
