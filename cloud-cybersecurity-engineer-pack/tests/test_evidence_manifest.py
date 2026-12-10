"""Tests for evidence_manifest.py: building and verifying an EVIDENCE-MANIFEST. Works on copies in temporary folders."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess  # nosec B404 - runs cmd by absolute path to make a junction in a temporary folder
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from support import FIXTURES, call, call_legacy_console, load, run

manifest_tool = load("evidence_manifest")
COLLECTED = "2026-12-09T15:00:00Z"
FILES = ["exports/bucket-policy.json", "exports/notes.txt", "iam-summary.json"]


def make_link(link: Path, target: Path) -> str | None:
    """Create a link to a file or folder. Returns its kind, or None when this account cannot create one."""
    try:
        os.symlink(target, link, target_is_directory=target.is_dir())
        return "symlink"
    except (OSError, NotImplementedError):
        pass
    cmd = shutil.which("cmd") if sys.platform == "win32" else None
    if cmd and target.is_dir():  # a junction needs no privilege
        # cmd runs by the absolute path found on PATH; the arguments are a list of temporary test paths, never a shell string.
        made = subprocess.run([cmd, "/c", "mklink", "/J", str(link), str(target)],  # noqa: S603  # nosec B603
                              capture_output=True, timeout=30)
        if made.returncode == 0:
            return "junction"
    return None


class ManifestCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.folder = self.base / "evidence"
        shutil.copytree(FIXTURES / "evidence-sample", self.folder)
        self.manifest = self.base / "evidence-manifest.json"

    def build(self, folder: Path | None = None, output: Path | None = None, *extra: str) -> tuple[int, str, str]:
        return call(manifest_tool, ["build", str(folder or self.folder), "--collector", "security-evidence-collector",
                                    "--source", "aws account 111122223333, read-only export",
                                    "--collected-at", COLLECTED, "-o", str(output or self.manifest), *extra])

    def verify(self, *extra: str) -> tuple[int, dict]:
        code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder), "--json", *extra])
        return code, json.loads(out)

    def loaded(self) -> dict:
        return json.loads(self.manifest.read_text(encoding="utf-8"))


class BuildTests(ManifestCase):
    def test_manifest_content(self):
        code, out, _ = self.build()
        self.assertEqual(0, code)
        self.assertIn("3 files, 0 links skipped", out)
        manifest = self.loaded()
        self.assertEqual(("evidence-manifest/1", 3, COLLECTED), (manifest["schema"], manifest["file_count"], manifest["collected_at"]))
        self.assertEqual(FILES, [entry["path"] for entry in manifest["files"]])
        for entry in manifest["files"]:
            data = (self.folder / entry["path"]).read_bytes()
            with self.subTest(path=entry["path"]):
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry["sha256"])
                self.assertEqual(len(data), entry["size_bytes"])
                self.assertEqual(("security-evidence-collector", "aws account 111122223333, read-only export"),
                                 (entry["collector"], entry["source"]))
                self.assertRegex(entry["modified_utc"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertEqual(sum(entry["size_bytes"] for entry in manifest["files"]), manifest["total_bytes"])

    def test_file_contents_never_appear_in_the_manifest(self):
        self.build()
        self.assertNotIn("Synthetic evidence note", self.manifest.read_text(encoding="utf-8"))

    def test_output_is_deterministic(self):
        self.build()
        first = self.manifest.read_bytes()
        self.assertEqual(0, self.build(None, None, "--force")[0])
        self.assertEqual(first, self.manifest.read_bytes())
        other = self.base / "second.json"
        result = run("evidence_manifest", "build", str(self.folder), "--collector", "security-evidence-collector",
                     "--source", "aws account 111122223333, read-only export", "--collected-at", COLLECTED, "-o", str(other))
        self.assertEqual(0, result.returncode)
        self.assertEqual(first, other.read_bytes())

    def test_the_same_files_in_another_folder_give_the_same_file_list(self):
        self.build()
        copy = self.base / "copy"
        copy.mkdir()
        for name in reversed(FILES):  # created in another order
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.folder / name, copy / name)
        self.build(copy, self.base / "copy.json")
        self.assertEqual(self.loaded()["files"], json.loads((self.base / "copy.json").read_text(encoding="utf-8"))["files"])

    def test_no_time_is_invented(self):
        code, out, err = call(manifest_tool, ["build", str(self.folder), "--collector", "a", "--source", "b",
                                              "-o", str(self.manifest)])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("--collected-at", err)
        self.assertFalse(self.manifest.exists())

    def test_the_collection_time_must_be_an_iso_8601_time_with_an_offset(self):
        for value in ("not-a-date", "", " ", "yesterday", "2026-12-09", "2026-12-09T15:00:00", "2026-13-40T00:00:00Z",
                      "2026-12-09 15:00:00Z", "15:00:00Z", "1765292400"):
            with self.subTest(collected_at=value):
                code, out, err = call(manifest_tool, ["build", str(self.folder), "--collector", "a", "--source", "b",
                                                      "--collected-at", value, "-o", str(self.manifest)])
                self.assertEqual((2, ""), (code, out))
                self.assertIn("--collected-at must be an ISO 8601 time", err)
                self.assertFalse(self.manifest.exists())
        for index, value in enumerate(("2026-12-09T15:00:00Z", "2026-12-09T15:00:00+00:00", "2026-12-09T09:00:00-06:00",
                                       " 2026-12-09T15:00:00z ")):
            with self.subTest(collected_at=value):
                output = self.base / f"time-{index}.json"
                code, _, _ = call(manifest_tool, ["build", str(self.folder), "--collector", "a", "--source", "b",
                                                  "--collected-at", value, "-o", str(output)])
                self.assertEqual(0, code)
                self.assertEqual(value.strip(), json.loads(output.read_text(encoding="utf-8"))["collected_at"])

    def test_an_existing_manifest_is_not_overwritten_without_force(self):
        self.assertEqual(0, self.build()[0])
        first = self.manifest.read_bytes()
        (self.folder / "added-later.txt").write_text("new evidence", encoding="utf-8")
        code, out, err = self.build()
        self.assertEqual((2, ""), (code, out))
        self.assertIn("manifest already exists", err)
        self.assertIn("--force", err)
        self.assertEqual(first, self.manifest.read_bytes())
        other = self.base / "notes.txt"
        other.write_text("not a manifest", encoding="utf-8")
        self.assertEqual(2, self.build(output=other)[0])
        self.assertEqual("not a manifest", other.read_text(encoding="utf-8"))
        self.assertEqual(2, self.build(output=self.folder)[0])
        dated = self.base / "evidence-manifest-2026-12-10.json"
        self.assertEqual(0, self.build(output=dated)[0])
        self.assertEqual(first, self.manifest.read_bytes())
        self.assertEqual(4, json.loads(dated.read_text(encoding="utf-8"))["file_count"])
        code, out, _ = self.build(None, None, "--force")
        self.assertEqual(0, code)
        self.assertIn("4 files", out)
        self.assertEqual(4, self.loaded()["file_count"])

    def test_a_manifest_inside_the_folder_is_not_listed(self):
        inside = self.folder / "evidence-manifest.json"
        self.assertEqual(0, self.build(output=inside)[0])
        self.assertEqual(0, self.build(self.folder, inside, "--force")[0])
        self.assertEqual(FILES, [entry["path"] for entry in json.loads(inside.read_text(encoding="utf-8"))["files"]])
        self.assertEqual(0, call(manifest_tool, ["verify", str(inside), str(self.folder)])[0])


class VerifyTests(ManifestCase):
    def setUp(self):
        super().setUp()
        self.build()

    def test_unchanged_folder_matches(self):
        code, result = self.verify()
        self.assertEqual((0, "match"), (code, result["result"]))
        self.assertEqual(([], [], []), (result["missing"], result["extra"], result["changed"]))

    def test_changed_content_of_the_same_size_is_detected(self):
        target = self.folder / "iam-summary.json"
        data = target.read_bytes()
        target.write_bytes(data.replace(b"3", b"4"))
        self.assertEqual(len(data), target.stat().st_size)
        code, result = self.verify()
        self.assertEqual((1, [{"path": "iam-summary.json", "differs": ["sha256"]}]), (code, result["changed"]))

    def test_changed_size_is_detected(self):
        with open(self.folder / "exports" / "notes.txt", "ab") as handle:
            handle.write(b"appended line\n")
        code, result = self.verify()
        self.assertEqual((1, [{"path": "exports/notes.txt", "differs": ["sha256", "size_bytes"]}]), (code, result["changed"]))

    def test_missing_file_is_detected(self):
        (self.folder / "exports" / "bucket-policy.json").unlink()
        code, result = self.verify()
        self.assertEqual((1, ["exports/bucket-policy.json"], [], []), (code, result["missing"], result["extra"], result["changed"]))

    def test_extra_file_is_detected(self):
        (self.folder / "exports" / "added-later.json").write_bytes(b"{}")
        (self.folder / "new").mkdir()
        (self.folder / "new" / "empty.txt").write_bytes(b"")
        code, result = self.verify()
        self.assertEqual((1, ["exports/added-later.json", "new/empty.txt"]), (code, result["extra"]))

    def test_a_renamed_file_is_missing_and_extra(self):
        (self.folder / "iam-summary.json").rename(self.folder / "iam-summary-v2.json")
        code, result = self.verify()
        self.assertEqual((1, ["iam-summary.json"], ["iam-summary-v2.json"]), (code, result["missing"], result["extra"]))

    def test_all_three_differences_in_one_run_and_text_output(self):
        (self.folder / "iam-summary.json").write_bytes(b"{}")
        (self.folder / "exports" / "notes.txt").unlink()
        (self.folder / "extra.txt").write_bytes(b"x")
        code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual(1, code)
        for line in ("result: differences", "missing: 1", "  exports/notes.txt", "extra: 1", "  extra.txt", "changed: 1",
                     "  iam-summary.json (sha256, size_bytes)"):
            self.assertIn(line + "\n", out)

    def test_a_changed_time_alone_is_not_a_difference(self):
        os.utime(self.folder / "iam-summary.json", (946684800, 946684800))
        code, result = self.verify()
        self.assertEqual((0, ["iam-summary.json"]), (code, result["modified_time_only"]))

    def test_upper_case_digests_in_the_manifest_still_match(self):
        manifest = self.loaded()
        for entry in manifest["files"]:
            entry["sha256"] = entry["sha256"].upper()
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(0, self.verify()[0])

    def test_verify_is_deterministic(self):
        (self.folder / "b-extra.txt").write_bytes(b"b")
        (self.folder / "a-extra.txt").write_bytes(b"a")
        first = run("evidence_manifest", "verify", str(self.manifest), str(self.folder), "--json")
        second = run("evidence_manifest", "verify", str(self.manifest), str(self.folder), "--json")
        self.assertEqual((1, first.stdout), (first.returncode, second.stdout))
        self.assertEqual(["a-extra.txt", "b-extra.txt"], json.loads(first.stdout)["extra"])


class LinkTests(ManifestCase):
    def setUp(self):
        super().setUp()
        self.outside = self.base / "outside"
        self.outside.mkdir()
        self.outside_file = self.outside / "not-evidence.txt"
        self.outside_file.write_bytes(b"content that lives outside the evidence folder\n")
        self.outside_digest = hashlib.sha256(self.outside_file.read_bytes()).hexdigest()

    def link_or_skip(self, link: Path, target: Path) -> None:
        if make_link(link, target) is None:
            self.skipTest("this account cannot create symbolic links or junctions, so link handling was not exercised")

    def test_a_linked_file_is_listed_as_skipped_and_never_hashed(self):
        self.link_or_skip(self.folder / "linked.txt", self.outside_file)
        self.assertEqual(0, self.build()[0])
        manifest = self.loaded()
        self.assertEqual((FILES, ["linked.txt"]), ([entry["path"] for entry in manifest["files"]], manifest["skipped_links"]))
        self.assertNotIn(self.outside_digest, self.manifest.read_text(encoding="utf-8"))

    def test_a_linked_folder_is_not_walked(self):
        self.link_or_skip(self.folder / "linked-folder", self.outside)
        self.assertEqual(0, self.build()[0])
        manifest = self.loaded()
        self.assertEqual((FILES, ["linked-folder"]), ([entry["path"] for entry in manifest["files"]], manifest["skipped_links"]))
        self.assertNotIn("not-evidence.txt", self.manifest.read_text(encoding="utf-8"))
        code, result = self.verify()
        self.assertEqual((0, ["linked-folder"]), (code, result["skipped_links"]))

    def test_a_file_replaced_by_a_link_to_identical_content_is_reported_missing(self):
        self.build()
        target = self.folder / "iam-summary.json"
        moved = self.outside / "iam-summary.json"
        shutil.move(target, moved)
        self.link_or_skip(target, moved)
        code, result = self.verify()
        self.assertEqual((1, ["iam-summary.json"], ["iam-summary.json"]), (code, result["missing"], result["skipped_links"]))

    def test_a_link_added_after_the_build_is_a_difference(self):
        self.build()
        self.link_or_skip(self.folder / "linked-folder", self.outside)
        code, result = self.verify()
        self.assertEqual((1, "differences", [], ["linked-folder"], ["linked-folder"], []),
                         (code, result["result"], result["extra"], result["skipped_links"],
                          result["skipped_not_in_manifest"], result["skipped_only_in_manifest"]))

    def test_a_link_removed_after_the_build_is_a_difference(self):
        self.link_or_skip(self.folder / "linked-folder", self.outside)
        self.build()
        os.rmdir(self.folder / "linked-folder") if (self.folder / "linked-folder").is_dir() and sys.platform == "win32" \
            else os.unlink(self.folder / "linked-folder")
        code, result = self.verify()
        self.assertEqual((1, [], ["linked-folder"]),
                         (code, result["skipped_not_in_manifest"], result["skipped_only_in_manifest"]))


class SkippedSetTests(ManifestCase):
    """The skipped set is compared without needing the privilege to create a link: scan results are substituted."""

    def setUp(self):
        super().setUp()
        self.build()
        self.real_scan = manifest_tool.scan

    def scan_with(self, *skipped: str):
        def scan(folder, exclude=None):
            entries, found = self.real_scan(folder, exclude=exclude)
            return entries, sorted([*found, *skipped])
        return mock.patch.object(manifest_tool, "scan", scan)

    def test_an_entry_skipped_now_but_not_at_build_time_is_a_difference(self):
        for added in (["new-link"], ["exports/device-file", "new-link"]):
            with self.subTest(added=added), self.scan_with(*added):
                code, result = self.verify()
                self.assertEqual((1, "differences", added, []), (code, result["result"],
                                                                 result["skipped_not_in_manifest"],
                                                                 result["skipped_only_in_manifest"]))
                self.assertEqual(([], [], []), (result["missing"], result["extra"], result["changed"]))
                code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
                self.assertEqual(1, code)
                self.assertIn("result: differences\n", out)
                self.assertIn(f"skipped now but not in the manifest: {len(added)}\n  {added[0]}\n", out)

    def test_an_entry_skipped_at_build_time_and_gone_now_is_a_difference(self):
        manifest = self.loaded()
        manifest["skipped_links"] = ["old-link"]
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        code, result = self.verify()
        self.assertEqual((1, "differences", [], ["old-link"]), (code, result["result"], result["skipped_not_in_manifest"],
                                                                result["skipped_only_in_manifest"]))
        with self.scan_with("old-link"):
            self.assertEqual((0, "match"), (self.verify()[0], self.verify()[1]["result"]))

    def test_a_manifest_without_a_skipped_list_treats_every_skipped_entry_as_new(self):
        manifest = self.loaded()
        del manifest["skipped_links"]
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(0, self.verify()[0])
        with self.scan_with("new-link"):
            self.assertEqual(1, self.verify()[0])
        for bad in ("linked.txt", [7], [["x"]], {"a": 1}):
            with self.subTest(skipped_links=bad):
                manifest["skipped_links"] = bad
                self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
                code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
                self.assertEqual((2, ""), (code, out))
                self.assertIn("skipped_links", err)


class HeaderTests(ManifestCase):
    def setUp(self):
        super().setUp()
        self.build()

    def rejected(self, change, expected: str) -> None:
        manifest = self.loaded()
        change(manifest)
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((2, ""), (code, out))
        self.assertTrue(err.startswith("error: "), err)
        self.assertIn(expected, err)
        self.assertNotIn("Traceback", err)

    def test_the_schema_is_checked(self):
        for value in ("evidence-manifest/2", "", None, 1, ...):
            with self.subTest(schema=value):
                self.rejected(lambda doc: doc.pop("schema") if value is ... else doc.update(schema=value), "schema")

    def test_file_count_must_agree_with_the_entries(self):
        for value in (2, 4, 0, "3", None, True, 3.0, ...):
            with self.subTest(file_count=value):
                self.rejected(lambda doc: doc.pop("file_count") if value is ... else doc.update(file_count=value),
                              "file_count")

    def test_total_bytes_must_agree_with_the_entries(self):
        total = self.loaded()["total_bytes"]
        for value in (total + 1, 0, str(total), None, True, ...):
            with self.subTest(total_bytes=value):
                self.rejected(lambda doc: doc.pop("total_bytes") if value is ... else doc.update(total_bytes=value),
                              "total_bytes")

    def test_a_removed_entry_with_a_stale_header_is_caught(self):
        self.rejected(lambda doc: doc["files"].pop(), "file_count")

    def test_a_size_must_be_a_whole_number_that_is_not_negative(self):
        for value in (True, False, -1, 1.5):
            with self.subTest(size_bytes=value):
                self.rejected(lambda doc: doc["files"][0].update(size_bytes=value), "size_bytes")

    def test_an_unchanged_manifest_still_matches(self):
        self.assertEqual(0, call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])[0])


class RobustInputTests(ManifestCase):
    def test_an_out_of_range_modification_time_exits_two(self):
        real = os.lstat

        def far_future(path, *args, **kwargs):
            info = real(path, *args, **kwargs)
            return types.SimpleNamespace(st_mode=info.st_mode, st_size=info.st_size, st_mtime=1e20,
                                         st_file_attributes=getattr(info, "st_file_attributes", 0),
                                         st_reparse_tag=getattr(info, "st_reparse_tag", 0))
        with mock.patch.object(manifest_tool.os, "lstat", far_future):
            code, out, err = self.build()
        self.assertEqual((2, ""), (code, out))
        self.assertIn("modification time is out of range", err)
        self.assertFalse(self.manifest.exists())
        self.assertEqual(0, self.build()[0])
        with mock.patch.object(manifest_tool.os, "lstat", far_future):
            code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("modification time is out of range", err)

    def test_an_oversized_manifest_exits_two(self):
        self.build()
        with mock.patch.object(manifest_tool, "MAX_MANIFEST_BYTES", self.manifest.stat().st_size - 1):
            code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("manifest is larger than", err)
        self.assertGreaterEqual(manifest_tool.MAX_MANIFEST_BYTES, 8 * 1024 * 1024)

    def test_duplicate_keys_and_deep_nesting_exit_two(self):
        self.build()
        text = self.manifest.read_text(encoding="utf-8")
        doubled = text.replace('"files": [', '"files": [], "files": [', 1)
        self.assertNotEqual(text, doubled)
        for label, content, expected in (("duplicate key", doubled, "duplicate key"),
                                         ("deep nesting", "[" * 100000 + "]" * 100000, "nested too deeply")):
            with self.subTest(case=label):
                self.manifest.write_text(content, encoding="utf-8")
                code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
                self.assertEqual((2, ""), (code, out))
                self.assertIn(expected, err)
                self.assertNotIn("Traceback", err)

    def test_control_characters_in_names_are_escaped_in_text_output(self):
        self.build()
        manifest = self.loaded()
        forged = "exports/gone.txt\nresult: match"
        manifest["files"].append({"path": forged, "sha256": "0" * 64, "size_bytes": 0})
        manifest["files"].append({"path": "bell\x07\x1b[2K.txt", "sha256": "0" * 64, "size_bytes": 0})
        manifest["file_count"] += 2
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual(1, code)
        lines = out.splitlines()
        self.assertEqual(["result: differences"], [line for line in lines if line.startswith("result:")])
        self.assertIn("  exports/gone.txt\\nresult: match", lines)
        self.assertIn("  bell\\x07\\x1b[2K.txt", lines)
        self.assertNotIn("\x1b", out)
        code, result = self.verify()
        self.assertEqual((1, sorted(["bell\x07\x1b[2K.txt", forged])), (code, result["missing"]))
        manifest["files"][-1]["path"] = "../x\nresult: match"
        self.manifest.write_text(json.dumps(manifest), encoding="utf-8")
        code, _, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((2, 1), (code, len(err.splitlines())))

    def test_a_link_to_the_manifest_is_listed_as_skipped(self):
        link = self.folder / "manifest-link.json"
        if make_link(link, self.manifest) != "symlink":
            self.skipTest("this account cannot create a symbolic link to a file, so a link to the manifest was not exercised")
        self.assertEqual(0, self.build()[0])
        manifest = self.loaded()
        self.assertEqual((FILES, ["manifest-link.json"]),
                         ([entry["path"] for entry in manifest["files"]], manifest["skipped_links"]))
        code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder), "--json"])
        result = json.loads(out)
        self.assertEqual((0, ["manifest-link.json"], []), (code, result["skipped_links"], result["skipped_not_in_manifest"]))
        os.unlink(link)
        code, out, _ = call(manifest_tool, ["verify", str(self.manifest), str(self.folder), "--json"])
        self.assertEqual((1, ["manifest-link.json"]), (code, json.loads(out)["skipped_only_in_manifest"]))

    def test_the_link_test_runs_before_the_manifest_exclusion(self):
        # Needs no privilege: the manifest sits inside the folder and is reported as a link by a stand-in.
        inside = self.folder / "manifest.json"
        self.assertEqual(0, self.build(None, inside)[0])
        entries, skipped = manifest_tool.scan(str(self.folder), exclude=str(inside))
        self.assertEqual((FILES, []), ([entry["path"] for entry in entries], skipped))
        real = manifest_tool._is_link
        with mock.patch.object(manifest_tool, "_is_link", lambda path: Path(path).name == "manifest.json" or real(path)):
            entries, skipped = manifest_tool.scan(str(self.folder), exclude=str(inside))
        self.assertEqual((FILES, ["manifest.json"]), ([entry["path"] for entry in entries], skipped))

    def test_a_manifest_with_a_byte_order_mark_still_verifies(self):
        self.assertEqual(0, self.build()[0])
        self.manifest.write_bytes(b"\xef\xbb\xbf" + self.manifest.read_bytes())
        code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((0, ""), (code, err))
        self.assertIn("result: match", out)

    def test_text_output_survives_a_console_that_is_not_utf_8(self):
        self.assertEqual(0, self.build()[0])
        try:
            (self.folder / "snow-\u2603.txt").write_bytes(b"added after the build\n")
        except OSError:
            self.skipTest("this file system cannot hold the test file name")
        code, out, err = call_legacy_console(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
        self.assertEqual((1, ""), (code, err))
        self.assertIn("  snow-\\u2603.txt", out.splitlines())
        code, out, err = call_legacy_console(manifest_tool, ["verify", str(self.base / "missing-\u2603.json"), str(self.folder)])
        self.assertEqual((2, ""), (code, out))
        self.assertTrue(err.startswith("error: cannot read manifest"), err)
        output = self.base / "snow-\u2603.json"
        code, out, err = call_legacy_console(manifest_tool, ["build", str(self.folder), "--collector", "c", "--source", "s",
                                                             "--collected-at", COLLECTED, "-o", str(output)])
        self.assertEqual((0, ""), (code, err))
        self.assertIn("snow-\\u2603.json", out)

    def test_nesting_that_the_loader_accepts_never_raises(self):
        self.assertEqual(0, self.build()[0])
        marker = "@@DEEP@@"
        deep = "[" * 3000 + '"x"' + "]" * 3000
        changes = {"a file path": lambda doc: doc["files"][0].update(path=marker),
                   "a digest": lambda doc: doc["files"][0].update(sha256=marker),
                   "a modification time": lambda doc: doc["files"][0].update(modified_utc=marker),
                   "the skipped list": lambda doc: doc.update(skipped_links=[marker]),
                   "the schema": lambda doc: doc.update(schema=marker),
                   "the collector": lambda doc: doc.update(collector=marker),
                   "an unknown key": lambda doc: doc.update(notes=marker)}
        original = self.manifest.read_text(encoding="utf-8")
        for label, change in changes.items():
            document = json.loads(original)
            change(document)
            self.manifest.write_text(json.dumps(document).replace(json.dumps(marker), deep), encoding="utf-8")
            for extra in ([], ["--json"]):
                with self.subTest(where=label, extra=extra):
                    code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder), *extra])
                    self.assertIn(code, (0, 1, 2))
                    self.assertNotIn("Traceback", out + err)


class InputTests(ManifestCase):
    def test_build_usage_and_unreadable_input_exit_two(self):
        cases = [
            ["build", str(self.base / "no-such-folder"), "--collector", "a", "--source", "b", "-o", str(self.manifest)],
            ["build", str(self.folder / "iam-summary.json"), "--collector", "a", "--source", "b", "-o", str(self.manifest)],
            ["build", str(self.folder), "--collector", " ", "--source", "b", "-o", str(self.manifest)],
            ["build", str(self.folder), "--collector", "a", "--source", "", "-o", str(self.manifest)],
            ["build", str(self.folder), "--collector", "a", "--source", "b", "-o", str(self.base / "no-dir" / "m.json")],
        ]
        for argv in cases:
            with self.subTest(argv=argv[:1] + argv[2:]):
                self.assertEqual(2, call(manifest_tool, argv + ["--collected-at", COLLECTED])[0])
                self.assertFalse(self.manifest.exists())
        for argv in (["build", str(self.folder)], ["build"], [], ["explode"],
                     ["build", str(self.folder), "--collector", "a", "--source", "b", "-o", str(self.manifest)]):
            with self.subTest(argv=argv[:1] + argv[2:]):
                self.assertEqual(2, call(manifest_tool, argv)[0])

    def test_malformed_manifests_exit_two(self):
        good = {"path": "iam-summary.json", "sha256": "0" * 64, "size_bytes": 1}
        documents = ["not json", "[]", '{"files": "iam-summary.json"}', json.dumps({"files": ["iam-summary.json"]}),
                     json.dumps({"files": [dict(good, path="")]}), json.dumps({"files": [dict(good, path="../outside/x")]}),
                     json.dumps({"files": [dict(good, path="exports/../../x")]}), json.dumps({"files": [dict(good, path="/etc/hosts")]}),
                     json.dumps({"files": [dict(good, path="C:/Windows/win.ini")]}),
                     json.dumps({"files": [dict(good, path="exports\\notes.txt")]}), json.dumps({"files": [good, good]}),
                     json.dumps({"files": [dict(good, sha256=None)]}), json.dumps({"files": [dict(good, size_bytes="1")]})]
        for text in documents:
            with self.subTest(manifest=text[:60]):
                self.manifest.write_text(text, encoding="utf-8")
                code, out, err = call(manifest_tool, ["verify", str(self.manifest), str(self.folder)])
                self.assertEqual((2, ""), (code, out))
                self.assertTrue(err.startswith("error: "))

    def test_verify_with_missing_manifest_or_folder_exits_two(self):
        self.build()
        self.assertEqual(2, call(manifest_tool, ["verify", str(self.base / "missing.json"), str(self.folder)])[0])
        self.assertEqual(2, call(manifest_tool, ["verify", str(self.manifest), str(self.base / "no-such-folder")])[0])
        self.assertEqual(2, call(manifest_tool, ["verify", str(self.manifest)])[0])

    def test_separate_process_exit_codes(self):
        self.build()
        self.assertEqual(0, run("evidence_manifest", "verify", str(self.manifest), str(self.folder)).returncode)
        (self.folder / "iam-summary.json").write_bytes(b"changed")
        self.assertEqual(1, run("evidence_manifest", "verify", str(self.manifest), str(self.folder)).returncode)
        self.assertEqual(2, run("evidence_manifest", "verify", str(self.manifest)).returncode)
        helped = run("evidence_manifest", "--help")
        self.assertEqual(0, helped.returncode)
        self.assertIn("never followed", " ".join(helped.stdout.split()))


if __name__ == "__main__":
    unittest.main()
