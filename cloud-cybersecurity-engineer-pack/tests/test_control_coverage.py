"""Tests for control_coverage.py: the CONTROL-MAP checks and the coverage summary. Offline, temporary files only."""
from __future__ import annotations

import json
import tempfile
import unittest

from support import call, call_legacy_console, fixture, load, run, write_json

coverage = load("control_coverage")


def control(**changes) -> dict:
    base = fixture("control-map.valid.json")["controls"][0]
    base.update(changes)
    return {key: value for key, value in base.items() if value is not ...}


def checks(*controls, **options) -> list[tuple[str, str]]:
    result = coverage.check_control_map(list(controls), **options)
    return [(issue["check"], issue["message"]) for issue in result["issues"]]


class SatisfiedTests(unittest.TestCase):
    def test_a_supported_satisfied_control_is_complete(self):
        self.assertEqual([], checks(control()))

    def test_satisfied_without_evidence_fails(self):
        for refs in (..., [], [""], "", ["  "], None, [None], {"id": "EV-1"}):
            with self.subTest(evidence_refs=refs):
                self.assertIn(("satisfied-evidence", "Satisfied without an evidence reference"),
                              checks(control(evidence_refs=refs)))

    def test_satisfied_without_an_evidence_level_fails(self):
        for level in (..., "", None, 4):
            with self.subTest(evidence_level=level):
                self.assertIn(("satisfied-evidence", "Satisfied without an evidence level"),
                              checks(control(evidence_level=level)))

    def test_satisfied_at_level_stated_fails(self):
        found = checks(control(evidence_level="stated"))
        self.assertEqual(["satisfied-evidence"], [check for check, _ in found])
        self.assertIn("a statement alone does not support it", found[0][1])

    def test_every_level_above_stated_supports_satisfied(self):
        for level in ("documented", "static", "configuration", "tested", "observed-over-time"):
            with self.subTest(evidence_level=level):
                self.assertEqual([], checks(control(evidence_level=level)))

    def test_satisfied_without_a_test_method_fails(self):
        self.assertIn(("test-method", "Satisfied without a test method (examine, interview or test)"),
                      checks(control(test_method=...)))
        self.assertEqual([], checks(control(test_method="examine")))

    def test_evidence_is_not_demanded_for_other_conclusions(self):
        self.assertEqual([], checks(control(conclusion="Other Than Satisfied", gap="Rule missing in one account",
                                            evidence_refs=..., evidence_level=..., test_method=...)))


class ConclusionTests(unittest.TestCase):
    def test_not_applicable_needs_a_reason(self):
        for reason in (..., "", "   ", None, 0):
            with self.subTest(reason=reason):
                self.assertIn(("not-applicable-reason", "Not Applicable without a reason"),
                              checks(control(conclusion="Not Applicable", reason=reason)))
        self.assertEqual([], checks(control(conclusion="Not Applicable", reason="No data centre is operated.")))

    def test_other_than_satisfied_needs_a_gap(self):
        self.assertIn(("gap", "Other Than Satisfied without a gap description"),
                      checks(control(conclusion="Other Than Satisfied")))

    def test_not_assessed_is_a_gap_unless_allowed(self):
        item = control(conclusion="Not Assessed")
        self.assertEqual(["not-assessed"], [check for check, _ in checks(item)])
        result = coverage.check_control_map([item], allow_not_assessed=True)
        self.assertTrue(result["complete"])
        self.assertEqual(["CTL-ACC-01"], result["not_assessed"])

    def test_only_the_four_conclusions_are_allowed(self):
        for value in ("satisfied", "Compliant", "Passed", "Partially Satisfied", "N/A"):
            with self.subTest(conclusion=value):
                self.assertIn("conclusion", [check for check, _ in checks(control(conclusion=value))])
        self.assertIn(("required-field", "missing or empty required field: conclusion"), checks(control(conclusion=...)))


class FieldTests(unittest.TestCase):
    def test_each_documented_defect_is_reported(self):
        cases = [
            ("control id missing", control(control_id=...), "required-field"),
            ("obligation blank", control(obligation=" "), "required-field"),
            ("implementation missing", control(implementation=...), "required-field"),
            ("no framework reference", control(framework_refs=[]), "required-field"),
            ("framework references not a list", control(framework_refs="NIST SP 800-53 AC-2"), "framework-ref"),
            ("framework reference without ref", control(framework_refs=[{"framework": "NIST SP 800-53"}]), "framework-ref"),
            ("owner missing", control(owner=...), "owner"),
            ("evidence level not allowed", control(evidence_level="verified"), "evidence-level"),
            ("responsibility not allowed", control(responsibility="provider"), "responsibility"),
            ("inherited without a source", control(responsibility="inherited"), "inheritance"),
        ]
        for label, item, expected in cases:
            with self.subTest(defect=label):
                self.assertIn(expected, [check for check, _ in checks(item)])

    def test_duplicate_ids_and_entries_that_are_not_objects(self):
        self.assertEqual([("duplicate", "control_id is used more than once")], checks(control(), control()))
        self.assertEqual([("structure", "control is not a JSON object")] * 2, checks(None, "CTL-1"))
        self.assertEqual([("structure", "the control map has no controls")], checks())

    def test_required_framework(self):
        self.assertEqual([], checks(control(), require_frameworks=("ISO/IEC 27001",)))
        found = checks(control(), require_frameworks=("PCI DSS", "ISO/IEC 27002"))
        self.assertEqual(["framework-coverage", "framework-coverage"], [check for check, _ in found])

    def test_framework_names_are_counted_without_regard_to_letter_case(self):
        refs = lambda *names: [{"framework": name, "ref": "A.5.15"} for name in names]  # noqa: E731
        result = coverage.check_control_map([
            control(control_id="CTL-A", framework_refs=refs("ISO/IEC 27001", "NIST SP 800-53")),
            control(control_id="CTL-B", framework_refs=refs("iso/iec 27001")),
            control(control_id="CTL-C", framework_refs=refs("Iso/Iec  27001", "ISO/IEC 27001", "nist sp 800-53")),
            control(control_id="CTL-D", framework_refs=refs("ISO/IEC 27002")),
        ])
        self.assertEqual(["ISO/IEC 27001", "ISO/IEC 27002", "NIST SP 800-53"], list(result["by_framework"]))
        self.assertEqual([3, 1, 2], [sum(counts.values()) for counts in result["by_framework"].values()])
        first_spelling = coverage.check_control_map([control(framework_refs=refs("pci dss", "PCI DSS"))])
        self.assertEqual({"pci dss": 1}, {name: sum(counts.values()) for name, counts in first_spelling["by_framework"].items()})
        self.assertEqual([], checks(control(), require_frameworks=("iso/iec 27001", " ISO/IEC  27001 ", "nist sp 800-53")))
        found = checks(control(), require_frameworks=("pci dss",))
        self.assertEqual([("framework-coverage", "no control is mapped to required framework 'pci dss'")], found)

    def test_coverage_counts(self):
        result = coverage.check_control_map(fixture("control-map.valid.json")["controls"])
        self.assertTrue(result["complete"])
        self.assertEqual({"Satisfied": 1, "Other Than Satisfied": 1, "Not Assessed": 0, "Not Applicable": 1,
                          "(invalid or missing)": 0}, result["by_conclusion"])
        self.assertEqual(["ISO/IEC 27001", "NIST SP 800-53"], list(result["by_framework"]))
        self.assertEqual(2, sum(result["by_framework"]["NIST SP 800-53"].values()))

    def test_gap_fixture(self):
        result = coverage.check_control_map(fixture("control-map.gaps.json")["controls"])
        self.assertFalse(result["complete"])
        self.assertEqual([("CTL-GAP-01", "satisfied-evidence"), ("CTL-GAP-02", "satisfied-evidence"),
                          ("CTL-GAP-03", "not-applicable-reason"), ("CTL-GAP-04", "not-assessed")],
                         [(issue["control"], issue["check"]) for issue in result["issues"]])


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.valid = write_json(self.folder.name, "valid.json", fixture("control-map.valid.json"))
        self.gaps = write_json(self.folder.name, "gaps.json", fixture("control-map.gaps.json"))

    def test_exit_zero_for_a_complete_map(self):
        code, out, _ = call(coverage, [self.valid])
        self.assertEqual(0, code)
        self.assertIn("Result: COMPLETE", out)
        self.assertIn("It does not show that a control operates or that a framework is met.", out)

    def test_exit_one_for_gaps(self):
        code, out, _ = call(coverage, [self.gaps, "--format", "json"])
        self.assertEqual(1, code)
        self.assertFalse(json.loads(out)["complete"])
        code, out, _ = call(coverage, [self.gaps, "--allow-not-assessed"])
        self.assertEqual(1, code)
        self.assertIn("Issues: 3", out)
        self.assertEqual(1, call(coverage, [self.valid, "--require-framework", "PCI DSS"])[0])
        self.assertEqual(0, call(coverage, [self.valid, "--require-framework", "iso/iec 27001"])[0])

    def test_a_bare_array_is_accepted(self):
        path = write_json(self.folder.name, "array.json", fixture("control-map.valid.json")["controls"])
        self.assertEqual(0, call(coverage, [path])[0])

    def test_usage_and_unreadable_input_exit_two(self):
        broken = self.folder.name + "/broken.json"
        with open(broken, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        shapes = [write_json(self.folder.name, f"shape{index}.json", document)
                  for index, document in enumerate(({}, "text", 5, {"controls": "CTL-1"}))]
        for argv in ([self.folder.name + "/missing.json"], [broken], [], [self.valid, "--format", "xml"],
                     *[[path] for path in shapes]):
            with self.subTest(argv=argv):
                self.assertEqual(2, call(coverage, argv)[0])

    def test_separate_process_exit_codes_and_determinism(self):
        first, second = run("control_coverage", self.gaps, "--format", "json"), run("control_coverage", self.gaps, "--format", "json")
        self.assertEqual((1, first.stdout), (first.returncode, second.stdout))
        self.assertEqual(0, run("control_coverage", self.valid).returncode)
        self.assertEqual(2, run("control_coverage").returncode)
        self.assertEqual(0, run("control_coverage", "--help").returncode)



class ReviewFindingTests(unittest.TestCase):
    """Regression tests for the defects found by the independent review of control_coverage.py."""

    PLACEHOLDERS = ("TBD", "tbd", "n/a", "N/A", "none", "-", "todo", " TBD ", "unknown", "?")

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def test_placeholder_evidence_does_not_support_satisfied(self):
        for value in self.PLACEHOLDERS:
            for refs in (value, [value], [value, "-"]):
                with self.subTest(evidence_refs=refs):
                    self.assertEqual([("satisfied-evidence", "Satisfied without an evidence reference")],
                                     checks(control(evidence_refs=refs)))
        found = checks(control(evidence_refs=["EV-031-group-export", "TBD"]))
        self.assertEqual([("satisfied-evidence", "evidence_refs holds a placeholder such as TBD in place of a reference")],
                         found)
        self.assertEqual([], checks(control(evidence_refs=["EV-031-group-export", "none-found-report.pdf"])))

    def test_placeholder_owner_gap_reason_and_source_are_rejected(self):
        for value in self.PLACEHOLDERS:
            with self.subTest(placeholder=value):
                self.assertEqual(["owner"], [check for check, _ in checks(control(owner=value))])
                self.assertEqual([("gap", "Other Than Satisfied without a gap description")],
                                 checks(control(conclusion="Other Than Satisfied", gap=value)))
                self.assertEqual([("not-applicable-reason", "Not Applicable without a reason")],
                                 checks(control(conclusion="Not Applicable", reason=value)))
                self.assertEqual(["inheritance"],
                                 [check for check, _ in checks(control(responsibility="inherited", inherited_from=value))])
        self.assertEqual([], checks(control(responsibility="inherited", inherited_from="Provider SOC 2 Type II report, 2026")))
        self.assertEqual([], checks(control(conclusion="Other Than Satisfied", gap="None of the two accounts has the rule.")))

    def test_the_command_line_fails_a_map_with_placeholder_evidence(self):
        document = fixture("control-map.valid.json")
        document["controls"][0]["evidence_refs"] = ["TBD"]
        code, out, _ = call(coverage, [write_json(self.folder.name, "tbd.json", document)])
        self.assertEqual(1, code)
        self.assertIn("[satisfied-evidence] CTL-ACC-01: Satisfied without an evidence reference", out)

    def test_test_method_takes_only_the_documented_values(self):
        for value in ("examine", "interview", "test", ["examine"], ["examine", "interview", "test"], [" test "]):
            with self.subTest(test_method=value):
                self.assertEqual([], checks(control(test_method=value)))
        for value in ("review", "Examine", "examine, test", ["examine", "scan"], ["TBD"], "n/a", ["examine", 7],
                      ["examine", ""], {"method": "test"}, 3):
            with self.subTest(test_method=value):
                found = checks(control(test_method=value))
                self.assertEqual(["test-method"], [check for check, _ in found], found)
                self.assertIn("examine, interview or test", found[0][1])
        # The value is checked wherever it appears, not only on a Satisfied control.
        found = checks(control(conclusion="Other Than Satisfied", gap="Rule missing in one account", test_method="audit"))
        self.assertEqual(["test-method"], [check for check, _ in found])

    def test_duplicate_keys_and_deep_nesting_exit_two(self):
        text = json.dumps(fixture("control-map.valid.json"))
        doubled = text.replace('"controls": [', '"controls": [], "controls": [', 1)
        nested = text.replace('"conclusion": "Satisfied"', '"conclusion": "Not Assessed", "conclusion": "Satisfied"', 1)
        self.assertNotIn(text, (doubled, nested))
        for label, content, expected in (("top level", doubled, "duplicate key"), ("in a control", nested, "duplicate key"),
                                         ("deep nesting", "[" * 100000 + "]" * 100000, "nested too deeply")):
            path = self.folder.name + "/odd.json"
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            with self.subTest(case=label):
                code, out, err = call(coverage, [path])
                self.assertEqual((2, ""), (code, out))
                self.assertIn(expected, err)
                self.assertNotIn("Traceback", err)

    def test_control_characters_in_map_text_are_escaped(self):
        forged = "Result: COMPLETE: every check on the document passed."
        document = [control(control_id="CTL-1\n" + forged, owner=...,
                            framework_refs=[{"framework": "ISO\x1b[2K" + forged, "ref": "A.5.15"}])]
        code, out, _ = call(coverage, [write_json(self.folder.name, "forged.json", document)])
        self.assertEqual(1, code)
        lines = out.splitlines()
        self.assertEqual(["Result: GAPS FOUND: fix the issues above and run again."],
                         [line for line in lines if line.startswith("Result:")])
        self.assertNotIn("\x1b", out)
        self.assertIn("CTL-1\\nResult: COMPLETE", out)

    def test_text_output_survives_a_console_that_is_not_utf_8(self):
        path = write_json(self.folder.name, "snow.json", [control(control_id="AC-\u2603", owner="TBD")])
        code, out, err = call_legacy_console(coverage, [path])
        self.assertEqual((1, ""), (code, err))
        self.assertIn("[owner] AC-\\u2603: no owner", out)
        code, out, err = call_legacy_console(coverage, [self.folder.name + "/missing-\u2603.json"])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("missing-\\u2603.json", err)

    def test_nesting_that_the_loader_accepts_never_raises(self):
        marker = "@@DEEP@@"
        deep = "[" * 3000 + '"x"' + "]" * 3000
        for field in ("control_id", "owner", "conclusion", "evidence_refs", "framework_refs", "test_method",
                      "evidence_level", "responsibility", "gap", "note"):
            path = self.folder.name + "/nested.json"
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps([control(**{field: marker})]).replace(json.dumps(marker), deep))
            for extra in ([], ["--format", "json"]):
                with self.subTest(field=field, extra=extra):
                    code, out, err = call(coverage, [path, *extra])
                    self.assertIn(code, (0, 1))
                    self.assertNotIn("Traceback", out + err)


if __name__ == "__main__":
    unittest.main()
