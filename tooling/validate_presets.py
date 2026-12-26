"""Check the versioned catalog of suggested packs: python tooling/validate_presets.py."""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml
from yaml.nodes import MappingNode

FILENAME = "pack-presets.yml"
MAX_FILE_BYTES = 64 * 1024
PRESET_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
FORBIDDEN_GLOB_CHARS = frozenset("\\{}[]?!")


class PresetLoader(yaml.SafeLoader):
    """Keep safe YAML types without allowing keys to be merged or silently overwritten."""

    def construct_mapping(self, node: MappingNode, deep: bool = False) -> dict[object, object]:
        if any(key.tag == "tag:yaml.org,2002:merge" for key, _ in node.value):
            raise ValueError(f"YAML merge key at line {node.start_mark.line + 1} is not allowed")
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ValueError(f"duplicate YAML key in mapping at line {node.start_mark.line + 1}")
        return result


def _load(path: Path) -> object:
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("file exceeds 64 KiB")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("file must be UTF-8") from exc
    try:
        return yaml.load(text, Loader=PresetLoader)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        location = f" at line {mark.line + 1}" if mark is not None else ""
        raise ValueError(f"invalid YAML{location}") from exc
    except RecursionError as exc:
        raise ValueError("YAML nesting is too deep") from exc


def _require_keys(value: object, keys: set[str], field: str) -> dict[object, object]:
    if not isinstance(value, dict) or value.keys() != keys:
        raise ValueError(f"{field} must contain exactly these keys: {', '.join(sorted(keys))}")
    return value


def _valid_glob(value: object) -> bool:
    if (
        not isinstance(value, str)
        or not 1 <= len(value) <= 100
        or not value.isprintable()
        or ".." in value
        or FORBIDDEN_GLOB_CHARS.intersection(value)
        or re.match(r"[A-Za-z]:", value)
    ):
        return False
    return all(
        segment not in ("", ".") and (segment == "**" or "**" not in segment)
        for segment in value.split("/")
    )


def validate_presets(root: Path) -> int:
    """Return the number of valid presets, or raise an error naming the invalid field."""
    catalog = _require_keys(_load(root / FILENAME), {"version", "presets"}, "catalog")
    if type(catalog["version"]) is not int or catalog["version"] != 1:
        raise ValueError("version must be the integer 1")
    presets = catalog["presets"]
    if not isinstance(presets, list) or len(presets) > 100:
        raise ValueError("presets must be a list of at most 100 entries")

    available_packs = {
        path.name for path in root.iterdir()
        if path.name.endswith("-pack") and path.is_dir() and (path / "apm.yml").is_file()
    }
    seen_ids: set[str] = set()
    for index, value in enumerate(presets, start=1):
        field = f"preset #{index}"
        preset = _require_keys(value, {"id", "packs", "reason", "signals"}, field)
        preset_id = preset["id"]
        if not isinstance(preset_id, str) or not PRESET_ID.fullmatch(preset_id):
            raise ValueError(f"{field}.id must match {PRESET_ID.pattern}")
        if preset_id in seen_ids:
            raise ValueError(f"{field}.id is a duplicate: {preset_id}")
        seen_ids.add(preset_id)
        field = f"preset {preset_id}"

        packs = preset["packs"]
        if not isinstance(packs, list) or not 1 <= len(packs) <= 5:
            raise ValueError(f"{field}.packs must be a list of 1 to 5 pack names")
        for pack_index, pack in enumerate(packs, start=1):
            if not isinstance(pack, str) or pack not in available_packs:
                raise ValueError(f"{field}.packs entry #{pack_index} must name a top-level *-pack with apm.yml")
        if len(set(packs)) != len(packs):
            raise ValueError(f"{field}.packs contains a duplicate pack")

        reason = preset["reason"]
        if (
            not isinstance(reason, str)
            or not 1 <= len(reason) <= 200
            or not reason.strip()
            or not reason.isprintable()
        ):
            raise ValueError(f"{field}.reason must be 1 to 200 characters of nonblank plain text")

        signals = _require_keys(preset["signals"], {"files"}, f"{field}.signals")
        files = signals["files"]
        if not isinstance(files, list) or not 1 <= len(files) <= 10:
            raise ValueError(f"{field}.signals.files must be a list of 1 to 10 globs")
        for glob_index, glob in enumerate(files, start=1):
            if not _valid_glob(glob):
                raise ValueError(f"{field}.signals.files entry #{glob_index} is not a valid repository-relative glob")
    return len(presets)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        count = validate_presets(root)
    except (OSError, ValueError) as exc:
        print(f"{FILENAME}: {exc}", file=sys.stderr)
        return 1
    print(f"{FILENAME}: {count} presets validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
