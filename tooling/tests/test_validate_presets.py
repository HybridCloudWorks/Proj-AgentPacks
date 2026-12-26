"""Tests for the reviewed pack preset catalog."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import yaml

from tooling.validate_presets import validate_presets


def preset(preset_id: str = "sample") -> dict:
    return {
        "id": preset_id,
        "packs": ["sample-pack"],
        "reason": "Sample files were found.",
        "signals": {"files": ["sample.cfg", "**/playbooks/**/*.yml", "**/sample*.txt"]},
    }


class ValidatePresetsTests(unittest.TestCase):
    def setUp(self) -> None:
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.catalog_path = self.root / "pack-presets.yml"
        self.add_pack("sample-pack")

    def add_pack(self, name: str) -> None:
        pack = self.root / name
        pack.mkdir(parents=True)
        (pack / "apm.yml").write_text(f"name: {pack.name}\n", encoding="utf-8")

    def write_catalog(self, *presets: dict, **fields: object) -> None:
        catalog = {"version": 1, "presets": list(presets), **fields}
        self.catalog_path.write_text(yaml.safe_dump(catalog, allow_unicode=True), encoding="utf-8")

    def test_valid_catalog_and_exact_limits(self) -> None:
        packs = ["sample-pack", *(f"extra-{i}-pack" for i in range(4))]
        for name in packs[1:]:
            self.add_pack(name)
        first = preset("a" * 64)
        first["packs"] = packs
        first["reason"] = "\u00e9" * 200
        first["signals"]["files"] = ["a" * 100, *(f"**/sample{i}*.txt" for i in range(9))]
        self.write_catalog(first, *(preset(f"sample-{i}") for i in range(99)))
        content = self.catalog_path.read_bytes()
        self.catalog_path.write_bytes(content + b"#" + b" " * (65536 - len(content) - 1))
        self.assertEqual(validate_presets(self.root), 100)

    def test_empty_catalog(self) -> None:
        self.write_catalog()
        self.assertEqual(validate_presets(self.root), 0)

    def test_unknown_or_missing_keys(self) -> None:
        missing = preset()
        del missing["reason"]
        cases = (
            (preset(), {"extra": 0}, r"^catalog must contain exactly"),
            ({**preset(), "extra": 0}, {}, r"^preset #1 must contain exactly"),
            ({**preset(), "signals": {"files": ["a"], "tasks": ["build"]}}, {}, r"\.signals must contain exactly"),
            (missing, {}, r"^preset #1 must contain exactly"),
        )
        for item, fields, error in cases:
            with self.subTest(item=item, fields=fields):
                self.write_catalog(item, **fields)
                with self.assertRaisesRegex(ValueError, error):
                    validate_presets(self.root)

    def test_wrong_version_or_preset_list(self) -> None:
        for version in (True, 1.0, "1", 2):
            with self.subTest(version=version):
                self.write_catalog(version=version)
                with self.assertRaisesRegex(ValueError, "version must be the integer 1"):
                    validate_presets(self.root)
        for invalid in ({}, [preset(f"sample-{i}") for i in range(101)]):
            self.write_catalog(presets=invalid)
            with self.assertRaisesRegex(ValueError, "presets must be a list of at most 100 entries"):
                validate_presets(self.root)

    def test_bad_and_duplicate_ids(self) -> None:
        for value in ("", "-start", "Not-lowercase", "bad_id", "a" * 65, 42):
            with self.subTest(value=value):
                self.write_catalog({**preset(), "id": value})
                with self.assertRaisesRegex(ValueError, r"\.id must match"):
                    validate_presets(self.root)
        self.write_catalog(preset(), preset())
        with self.assertRaisesRegex(ValueError, r"\.id is a duplicate"):
            validate_presets(self.root)

    def test_pack_references_must_be_unique_top_level_packs_with_manifests(self) -> None:
        (self.root / "manifestless-pack").mkdir()
        self.add_pack("subdir/nested-pack")
        self.add_pack("not-a-pack-name")
        for pack in ("missing-pack", "manifestless-pack", "subdir/nested-pack", "not-a-pack-name", 42):
            with self.subTest(pack=pack):
                self.write_catalog({**preset(), "packs": [pack]})
                with self.assertRaisesRegex(ValueError, r"\.packs entry #1 must name a top-level"):
                    validate_presets(self.root)
        self.write_catalog({**preset(), "packs": ["sample-pack", "sample-pack"]})
        with self.assertRaisesRegex(ValueError, r"\.packs contains a duplicate pack"):
            validate_presets(self.root)

    def test_pack_and_glob_list_limits(self) -> None:
        for values in ([], ["sample-pack"] * 6, "sample-pack"):
            self.write_catalog({**preset(), "packs": values})
            with self.assertRaisesRegex(ValueError, r"\.packs must be a list of 1 to 5"):
                validate_presets(self.root)
        for values in ([], ["a"] * 11, "a"):
            self.write_catalog({**preset(), "signals": {"files": values}})
            with self.assertRaisesRegex(ValueError, r"\.signals\.files must be a list of 1 to 10"):
                validate_presets(self.root)

    def test_reason_must_be_nonblank_plain_text_within_limit(self) -> None:
        for reason in ("", " ", "a\nb", "a" * 201, False):
            with self.subTest(reason=reason):
                self.write_catalog({**preset(), "reason": reason})
                with self.assertRaisesRegex(ValueError, r"\.reason must be"):
                    validate_presets(self.root)

    def test_bad_globs(self) -> None:
        for glob in (
            "", "a" * 101, 42, "/tmp/*.tf", "C:/tmp/*.tf", "a/../*.tf", r"a\*.tf",
            "*.{yml,yaml}", "a/[bc].tf", "a/?.tf", "!*.tf", "a//*.tf", "a/./*.tf",
            "a**.tf", "***/a.tf",
        ):
            with self.subTest(glob=glob):
                self.write_catalog({**preset(), "signals": {"files": [glob]}})
                with self.assertRaisesRegex(ValueError, "not a valid repository-relative glob"):
                    validate_presets(self.root)

    def test_invalid_yaml_and_encoding(self) -> None:
        cases = (
            (b"version: 1\nversion: 1\npresets: []\n", "duplicate YAML key"),
            (b"version: 1\n<<: {presets: []}\n", "YAML merge key"),
            (b"version: 1\npresets: [\n", "invalid YAML"),
            (b"\xff", "file must be UTF-8"),
        )
        for data, error in cases:
            with self.subTest(data=data):
                self.catalog_path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, error):
                    validate_presets(self.root)

    def test_oversize_file_even_when_yaml_would_be_valid(self) -> None:
        content = b"version: 1\npresets: []\n#"
        self.catalog_path.write_bytes(content.ljust(65537, b" "))
        with self.assertRaisesRegex(ValueError, "file exceeds 64 KiB"):
            validate_presets(self.root)


if __name__ == "__main__":
    unittest.main()
