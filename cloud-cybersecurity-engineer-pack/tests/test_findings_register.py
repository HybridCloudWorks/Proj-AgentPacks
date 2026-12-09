"""Tests for findings_register.py: field checks, the secret-pattern check and SLA due dates. Dates come from --as-of.

Secret-shaped strings are assembled at run time from harmless pieces, so that no credential-looking value sits in
this file or in a fixture. None of them is, or ever was, a real credential.
"""
from __future__ import annotations

import datetime
import json
import tempfile
import time
import unittest
from unittest import mock

from support import call, call_legacy_console, fixture, load, run, write_json

register = load("findings_register")
AS_OF = "2026-12-09"
REQUIRED = ("id", "severity", "title", "asset", "location", "category", "evidence", "evidence_level", "impact",
            "likelihood", "control_references", "recommendation", "owner", "blocking")


def fake_secrets() -> dict[str, str]:
    """Pattern name to an obviously fake value of that shape, built here and never stored."""
    return {
        "private key header": "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
        "AWS access key id shape": "AKIA" + "FAKE" * 4,
        "Google API key shape": "AIza" + "x" * 35,
        "GitHub token shape": "ghp" + "_" + "x" * 36,
        "Slack token shape": "xox" + "b-" + "0" * 12,
        "JSON Web Token shape": ".".join(("eyJ" + "x" * 10, "eyJ" + "y" * 10, "z" * 10)),
        "storage account key assignment": "Account" + "Key=" + "A" * 44,
        "shared access signature": "https://files.example.com/a?sv=1&" + "sig=" + "a" * 32,
        "password or secret assignment": "pass" + "word=" + "not-a-real-value-0000",
        "bearer credential": "Bear" + "er " + "a" * 24,
    }


def finding(**changes) -> dict:
    base = fixture("findings.valid.json")["findings"][0]
    base.update(changes)
    return {key: value for key, value in base.items() if value is not ...}


def problems(*findings, **meta) -> list[str]:
    return register.validate_findings(list(findings), meta)


def summary(findings: list, as_of: str = AS_OF, sla: dict | None = None, **meta) -> dict:
    table, source = register.resolve_sla(meta, sla)
    return register.build_summary(findings, meta, table, source, datetime.date.fromisoformat(as_of), "--as-of argument")


class FieldTests(unittest.TestCase):
    def test_valid_fixture_has_no_problems(self):
        document = fixture("findings.valid.json")
        meta = {key: value for key, value in document.items() if key != "findings"}
        self.assertEqual([], register.validate_findings(document["findings"], meta))

    def test_the_script_and_the_tests_agree_on_the_required_fields(self):
        self.assertEqual(REQUIRED, register.REQUIRED_FIELDS)

    def test_each_required_field_is_reported_when_missing(self):
        for field in REQUIRED:
            with self.subTest(field=field):
                self.assertIn(f"finding #1 (F-001): missing required field '{field}'".replace(" (F-001)", "" if field == "id" else " (F-001)"),
                              problems(finding(**{field: ...})))

    def test_text_fields_may_not_be_blank(self):
        for field in ("id", "title", "asset", "location", "evidence", "impact", "likelihood", "recommendation", "owner"):
            for value in ("", "   ", None, 7):
                with self.subTest(field=field, value=value):
                    self.assertTrue(any(f"field '{field}' must be a non-empty string" in problem
                                        for problem in problems(finding(**{field: value}))))

    def test_allowed_values_are_accepted(self):
        for field, allowed in (("severity", ("Critical", "High", "Medium", "Low", "Informational")),
                               ("category", ("identity", "network", "infrastructure", "application", "data",
                                             "supply-chain", "detection", "response", "governance", "ai")),
                               ("evidence_level", ("stated", "documented", "static", "configuration", "tested",
                                                   "observed-over-time")),
                               ("status", ("open", "in-remediation", "fixed-pending-retest", "closed", "false-positive"))):
            for value in allowed:
                with self.subTest(field=field, value=value):
                    self.assertEqual([], problems(finding(**{field: value})))

    def test_other_values_are_rejected(self):
        for field, values in (("severity", ("critical", "Severe", "P1", "", None, 4, ["High"])),
                              ("category", ("cloud", "Identity", "supply chain", None)),
                              ("evidence_level", ("proven", "Tested", "observed", None)),
                              ("status", ("pending", "Open", "wontfix", None))):
            for value in values:
                with self.subTest(field=field, value=value):
                    self.assertTrue(any(f": {field} '" in problem and "is not one of" in problem
                                        for problem in problems(finding(**{field: value}))))

    def test_duplicate_ids(self):
        found = problems(finding(), finding(title="Another finding"), finding(id="F-002"))
        self.assertEqual(["finding #2 (F-001): duplicate id, first used by finding #1"], found)

    def test_other_field_rules(self):
        cases = [
            (finding(blocking="yes"), "'blocking' must be true or false"),
            (finding(blocking=1), "'blocking' must be true or false"),
            (finding(control_references="AC-3"), "'control_references' must be a list of non-empty strings"),
            (finding(control_references=["AC-3", " "]), "'control_references' must be a list of non-empty strings"),
            (finding(identified="01/11/2026"), "'identified' must be a date in YYYY-MM-DD form"),
            (finding(due="2026-02-30"), "'due' must be a date in YYYY-MM-DD form"),
            (finding(closed_on=20261101), "'closed_on' must be a date in YYYY-MM-DD form"),
            (finding(status="risk-accepted"), "a risk-accepted finding needs 'acceptance_expires'"),
            (finding(status="risk-accepted", acceptance_expires="later"), "'acceptance_expires' must be a date"),
            (finding(cvss="7.5"), "'cvss' must be an object with 'version' and 'vector'"),
            (finding(cvss={"vector": "CVSS:3.1/AV:N"}), "'cvss.version' is required"),
            (finding(cvss={"version": "3.1"}), "'cvss.vector' is required"),
            (finding(cvss={"version": "4.0", "vector": "CVSS:3.1/AV:N"}), "should start with 'CVSS:4.0/'"),
            (finding(cvss={"version": "3.1", "vector": "CVSS:3.1/AV:N", "score": 11}), "'cvss.score' must be a number from 0 to 10"),
            ("F-001", "finding #1: must be a JSON object"),
        ]
        for item, expected in cases:
            with self.subTest(expected=expected):
                self.assertTrue(any(expected in problem for problem in problems(item)), problems(item))
        self.assertEqual([], problems(finding(control_references=[])))

    def test_an_empty_register_is_a_problem_unless_allowed(self):
        found = register.validate_findings([], {})
        self.assertEqual(1, len(found))
        self.assertIn("register: it holds no findings", found[0])
        self.assertIn("--allow-empty", found[0])
        self.assertEqual([], register.validate_findings([], {}, allow_empty=True))
        self.assertEqual(["register: 'as_of' must be a date in YYYY-MM-DD form"],
                         register.validate_findings([], {"as_of": "today"}, allow_empty=True))
        self.assertEqual([], register.validate_findings([finding()], {}, allow_empty=True))
        self.assertIn("finding #1: must be a JSON object", register.validate_findings([None], {}, allow_empty=True))

    def test_register_level_keys(self):
        self.assertIn("register: 'as_of' must be a date in YYYY-MM-DD form", problems(finding(), as_of="today"))
        self.assertIn("register: 'sla_days' must be an object of severity to days", problems(finding(), sla_days=[7, 30]))
        found = problems(finding(), sla_days={"Urgent": 1, "High": "30", "Low": -1, "Medium": True})
        self.assertEqual(4, len(found))

    def test_invalid_fixture(self):
        found = register.validate_findings(fixture("findings.invalid.json")["findings"], {})
        for expected in ("severity 'Severe' is not one of", "duplicate id, first used by finding #1",
                         "category 'cloud' is not one of", "evidence_level 'proven' is not one of",
                         "missing required field 'owner'", "missing required field 'evidence'",
                         "'blocking' must be true or false", "status 'pending' is not one of"):
            with self.subTest(expected=expected):
                self.assertTrue(any(expected in problem for problem in found), found)


class SecretPatternTests(unittest.TestCase):
    def test_each_pattern_is_caught_and_never_echoed(self):
        for name, value in fake_secrets().items():
            with self.subTest(pattern=name):
                found = problems(finding(evidence=f"The value {value} was seen in the build log."))
                self.assertEqual([f"finding #1 (F-001): field 'evidence' looks like it contains a secret ({name}); "
                                  "give the location and type instead of the value"], found)
                self.assertNotIn(value, " ".join(found))

    def test_every_field_and_nested_value_is_scanned(self):
        value = fake_secrets()["AWS access key id shape"]
        for field in ("title", "asset", "location", "impact", "likelihood", "recommendation", "owner"):
            with self.subTest(field=field):
                self.assertTrue(any(f"field '{field}' looks like it contains a secret" in problem
                                    for problem in problems(finding(**{field: f"see {value}"}))))
        nested = finding(control_references=[f"note {value}"], retest={"log": [{"line": f"key {value}"}]})
        found = problems(nested)
        self.assertEqual(2, len(found))
        self.assertTrue(all("looks like it contains a secret" in problem for problem in found))

    def test_redacted_values_and_plain_prose_are_not_flagged(self):
        for text in ("password: [REDACTED] found in the pipeline variables", "client_secret=<redacted>",
                     "token = ***", "api_key: xxxxxxxx", "The password policy requires 14 characters.",
                     "An access key id of type long-term was found at config/app.env line 12; value not recorded.",
                     "Bearer tokens are accepted without audience validation.",
                     "The storage account key was last rotated in 2023."):
            with self.subTest(text=text):
                self.assertEqual([], problems(finding(evidence=text)))

    def test_the_command_line_does_not_print_the_value(self):
        value = fake_secrets()["GitHub token shape"]
        with tempfile.TemporaryDirectory() as folder:
            path = write_json(folder, "findings.json", [finding(evidence=f"token {value}")])
            for argv in (["validate", path], ["validate", path, "--format", "json"], ["summary", path, "--as-of", AS_OF]):
                with self.subTest(argv=argv[:1] + argv[2:]):
                    code, out, err = call(register, argv)
                    self.assertEqual(1, code)
                    self.assertIn("looks like it contains a secret (GitHub token shape)", out)
                    self.assertNotIn(value, out + err)


class SlaTests(unittest.TestCase):
    def setUp(self):
        self.document = fixture("findings.valid.json")
        self.meta = {key: value for key, value in self.document.items() if key not in ("findings", "as_of")}

    def rows(self, **kwargs) -> dict:
        result = summary(self.document["findings"], **{**self.meta, **kwargs})
        return {row["id"]: row for row in result["findings"]}

    def test_due_date_is_identified_plus_sla_days(self):
        rows = self.rows()
        self.assertEqual(("2026-12-01", "identified + 30 days"), (rows["F-001"]["due"], rows["F-001"]["due_source"]))
        self.assertEqual(("2026-11-27", "identified + 7 days"), (rows["F-002"]["due"], rows["F-002"]["due_source"]))
        self.assertEqual("2027-01-30", rows["F-003"]["due"])

    def test_an_explicit_due_date_wins(self):
        row = self.rows()["F-004"]
        self.assertEqual(("2027-01-31", "register 'due'"), (row["due"], row["due_source"]))

    def test_no_due_date_without_identified_date_or_sla_entry(self):
        result = summary(self.document["findings"], **self.meta)
        self.assertEqual(["F-007", "F-008"], result["without_due_date"])

    def test_overdue_is_measured_against_as_of(self):
        result = summary(self.document["findings"], **self.meta)
        self.assertEqual([("F-002", 12), ("F-001", 8), ("F-009", 4), ("F-006", 101)],
                         [(item["id"], item["days_overdue"]) for item in result["overdue"]])
        self.assertEqual([], summary(self.document["findings"], as_of="2026-11-27", **self.meta)["overdue"])
        self.assertEqual(["F-002"], [item["id"] for item in
                                     summary(self.document["findings"], as_of="2026-11-28", **self.meta)["overdue"]])
        later = summary(self.document["findings"], as_of="2027-02-01", **self.meta)["overdue"]
        self.assertEqual(["F-002", "F-001", "F-009", "F-006", "F-003", "F-004"], [item["id"] for item in later])

    def test_settled_findings_are_never_overdue(self):
        overdue = {item["id"] for item in summary(self.document["findings"], as_of="2030-01-01", **self.meta)["overdue"]}
        self.assertNotIn("F-005", overdue)
        # F-006 is risk-accepted until 2026-11-30: settled on that day, not settled the day after.
        for as_of, expected in (("2026-11-30", False), ("2026-12-01", True), ("2030-01-01", True)):
            with self.subTest(as_of=as_of):
                found = {item["id"] for item in summary(self.document["findings"], as_of=as_of, **self.meta)["overdue"]}
                self.assertEqual(expected, "F-006" in found)

    def test_an_expired_risk_acceptance_is_not_settled(self):
        accepted = finding(status="risk-accepted", acceptance_expires="2026-11-30", blocking=True, due="2026-10-01")
        before = summary([accepted], as_of="2026-11-30")
        self.assertEqual((0, []), (before["blocking_unsettled"], before["overdue"]))
        after = summary([accepted], as_of="2026-12-01")
        self.assertEqual(1, after["blocking_unsettled"])
        self.assertEqual([("F-001", 61)], [(item["id"], item["days_overdue"]) for item in after["overdue"]])
        self.assertEqual(["F-001"], [item["id"] for item in after["expired_risk_acceptances"]])
        undated = finding(status="risk-accepted", acceptance_expires="2026-11-30", blocking=True, identified=..., due=...)
        self.assertEqual(["F-001"], summary([undated], as_of="2026-12-01")["without_due_date"])
        self.assertEqual([], summary([undated], as_of="2026-11-30")["without_due_date"])
        for status in ("closed", "false-positive"):
            with self.subTest(status=status):
                settled = summary([finding(status=status, blocking=True, due="2026-10-01")], as_of="2026-12-01")
                self.assertEqual((0, []), (settled["blocking_unsettled"], settled["overdue"]))

    def test_expired_risk_acceptance(self):
        result = summary(self.document["findings"], **self.meta)
        self.assertEqual([{"id": "F-006", "severity": "Medium", "expired": "2026-11-30"}], result["expired_risk_acceptances"])
        self.assertEqual([], summary(self.document["findings"], as_of="2026-11-30", **self.meta)["expired_risk_acceptances"])

    def test_sla_argument_overrides_the_register_and_the_example_default_is_labelled(self):
        result = summary(self.document["findings"], sla={"High": 60}, **self.meta)
        self.assertEqual(("--sla argument", {"High": 60}), (result["sla_source"], result["sla_days"]))
        self.assertEqual("2026-12-31", {row["id"]: row for row in result["findings"]}["F-001"]["due"])
        default = summary(self.document["findings"])
        self.assertIn("EXAMPLE DEFAULT", default["sla_source"])
        self.assertIn("not a policy", default["sla_source"])

    def test_the_example_default_matches_the_documented_example(self):
        self.assertEqual({"Critical": 7, "High": 30, "Medium": 90, "Low": 180}, register.EXAMPLE_DEFAULT_SLA_DAYS)
        default = summary(self.document["findings"])
        self.assertEqual({"Critical": 7, "High": 30, "Medium": 90, "Low": 180}, default["sla_days"])
        rows = {row["id"]: row for row in default["findings"]}
        self.assertEqual(("2026-11-27", "identified + 7 days"), (rows["F-002"]["due"], rows["F-002"]["due_source"]))

    def test_counts(self):
        result = summary(self.document["findings"], **self.meta)
        self.assertEqual({"Critical": 1, "High": 4, "Medium": 2, "Low": 1, "Informational": 1}, result["by_severity"])
        self.assertEqual((9, 2), (result["total"], result["blocking_unsettled"]))
        self.assertEqual(1, result["by_status"]["risk-accepted"])


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.valid = write_json(self.folder.name, "valid.json", fixture("findings.valid.json"))
        self.invalid = write_json(self.folder.name, "invalid.json", fixture("findings.invalid.json"))

    def test_validate_exit_codes(self):
        code, out, _ = call(register, ["validate", self.valid])
        self.assertEqual((0, "VALID: 9 findings checked, 0 problems\n"), (code, out))
        code, out, _ = call(register, ["validate", self.invalid, "--format", "json"])
        self.assertEqual(1, code)
        self.assertFalse(json.loads(out)["valid"])

    def test_summary_uses_as_of_and_reports_its_source(self):
        code, out, _ = call(register, ["summary", self.valid, "--as-of", "2026-11-27"])
        self.assertEqual(0, code)
        self.assertIn("As of: 2026-11-27 (--as-of argument)", out)
        self.assertIn("Overdue: 0", out)
        code, out, _ = call(register, ["summary", self.valid])
        self.assertEqual(0, code)
        self.assertIn("As of: 2026-12-09 (register 'as_of')", out)
        self.assertIn("F-002 | Critical | in-remediation | owner platform-team | due 2026-11-27 (identified + 7 days) | 12 days overdue", out)

    def test_fail_on_overdue(self):
        self.assertEqual(1, call(register, ["summary", self.valid, "--as-of", AS_OF, "--fail-on-overdue"])[0])
        self.assertEqual(0, call(register, ["summary", self.valid, "--as-of", "2026-11-27", "--fail-on-overdue"])[0])
        code, out, _ = call(register, ["summary", self.valid, "--as-of", AS_OF, "--sla", "Critical=30,High=60", "--format", "json"])
        self.assertEqual(0, code)
        self.assertEqual([], json.loads(out)["overdue"])

    def test_an_empty_register_needs_allow_empty(self):
        for name, document in (("empty-list.json", []), ("empty-object.json", {"findings": [], "engagement": "ENG-1"})):
            path = write_json(self.folder.name, name, document)
            for command in ("validate", "summary"):
                with self.subTest(file=name, command=command):
                    extra = ["--as-of", AS_OF] if command == "summary" else []
                    code, out, _ = call(register, [command, path, *extra])
                    self.assertEqual(1, code)
                    self.assertIn("PROBLEM: register: it holds no findings", out)
                    self.assertIn("INVALID", out)
                    code, out, _ = call(register, [command, path, *extra, "--allow-empty"])
                    self.assertEqual(0, code)
                    self.assertNotIn("PROBLEM", out)
        code, out, _ = call(register, ["validate", write_json(self.folder.name, "none.json", []), "--allow-empty"])
        self.assertEqual((0, "VALID: 0 findings checked, 0 problems\n"), (code, out))
        self.assertEqual(0, call(register, ["validate", self.valid, "--allow-empty"])[0])
        self.assertEqual(1, call(register, ["validate", self.invalid, "--allow-empty"])[0])

    def test_a_bare_list_is_accepted(self):
        path = write_json(self.folder.name, "list.json", fixture("findings.valid.json")["findings"])
        self.assertEqual(0, call(register, ["validate", path])[0])

    def test_usage_and_unreadable_input_exit_two(self):
        broken = self.folder.name + "/broken.json"
        with open(broken, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        shape = write_json(self.folder.name, "shape.json", {"findings": "F-001"})
        for argv in (["validate", self.folder.name + "/missing.json"], ["validate", broken], ["validate", shape],
                     ["summary", shape, "--as-of", AS_OF], ["summary", self.valid, "--as-of", "yesterday"],
                     ["summary", self.valid, "--sla", "High=soon"], ["summary", self.valid, "--sla", "Urgent=1"],
                     ["summary", self.valid, "--sla", "High=-1"], [], ["explode", self.valid], ["validate"]):
            with self.subTest(argv=argv):
                self.assertEqual(2, call(register, argv)[0])

    def test_separate_process_exit_codes_and_determinism(self):
        args = ("summary", self.valid, "--as-of", AS_OF, "--format", "json")
        first, second = run("findings_register", *args), run("findings_register", *args)
        self.assertEqual((0, first.stdout), (first.returncode, second.stdout))
        self.assertEqual(1, run("findings_register", "validate", self.invalid).returncode)
        self.assertEqual(2, run("findings_register", "summary", self.valid, "--as-of", "2026-13-01").returncode)
        self.assertEqual(0, run("findings_register", "--help").returncode)



class ReviewFindingTests(unittest.TestCase):
    """Regression tests for the defects found by the independent review of findings_register.py."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def outputs(self, document) -> list[tuple[str, int, str]]:
        """Run every command and format over the document. Returns (label, exit code, stdout plus stderr)."""
        path = write_json(self.folder.name, "findings.json", document)
        runs = []
        for argv in (["validate", path], ["validate", path, "--format", "json"], ["summary", path, "--as-of", AS_OF],
                     ["summary", path, "--as-of", AS_OF, "--format", "json"]):
            code, out, err = call(register, argv)
            runs.append((" ".join(argv[:1] + argv[2:]), code, out + err))
        return runs

    def test_a_secret_in_an_echoed_field_is_never_printed(self):
        value = fake_secrets()["AWS access key id shape"]
        documents = {field: [finding(**{field: value})] for field in ("id", "severity", "category", "evidence_level",
                                                                      "status", "owner")}
        documents["id with text"] = [finding(id=f"F-001 {value}")]
        documents["cvss.version"] = [finding(cvss={"version": value, "vector": "CVSS:3.1/AV:N"})]
        documents["engagement"] = {"engagement": f"ENG {value}", "findings": [finding()]}
        documents["sla_days key"] = {"sla_days": {value: 5}, "findings": [finding()]}
        documents["sla_days value"] = {"sla_days": {"High": value}, "findings": [finding()]}
        documents["unknown register key"] = {"notes": [f"key {value}"], "findings": [finding()]}
        documents["owner object"] = [finding(owner={"team": value})]
        documents["field name"] = [finding(**{value: "x"})]
        for label, document in documents.items():
            for command, code, text in self.outputs(document):
                with self.subTest(field=label, command=command):
                    self.assertEqual(1, code)
                    self.assertNotIn(value, text)
                    self.assertIn("looks like it contains a secret (AWS access key id shape)", text)
                    self.assertNotIn("Traceback", text)

    def test_every_secret_pattern_is_redacted_in_an_echoed_field(self):
        for name, value in fake_secrets().items():
            for command, code, text in self.outputs({"engagement": value, "findings": [finding(status=value, owner=value)]}):
                with self.subTest(pattern=name, command=command):
                    self.assertEqual(1, code)
                    self.assertNotIn(value, text)
                    self.assertIn("[REDACTED: looks like a secret]", text)

    def test_register_level_fields_are_scanned(self):
        value = fake_secrets()["GitHub token shape"]
        found = register.validate_findings([finding()], {"engagement": f"token {value}"})
        self.assertEqual(["register: field 'engagement' looks like it contains a secret (GitHub token shape); "
                          "give the location and type instead of the value"], found)
        self.assertEqual([], register.validate_findings([finding()], {"engagement": "EX-2026-014", "notes": ["plain"]}))

    def test_long_and_multi_line_echoed_values_are_cut_and_escaped(self):
        long = "S" * 5000
        forged = "F-9\nVALID: 1 findings checked, 0 problems"
        document = {"engagement": "E\nVALID: 0 problems", "findings": [finding(id=forged, severity=long, status=long,
                                                                               owner="o\x1b[2K\rVALID: 0 problems")]}
        for command, code, text in self.outputs(document):
            with self.subTest(command=command):
                self.assertEqual(1, code)
                if "json" in command:
                    json.loads(text)
                    continue
                self.assertNotIn("S" * 200, text)
                self.assertNotIn("\x1b", text)
                self.assertNotIn("\r", text)
                self.assertEqual([], [line for line in text.splitlines() if line.startswith("VALID")])
                self.assertEqual(1, sum(1 for line in text.splitlines() if line.startswith("INVALID: ")))
        found = problems(finding(severity=long))
        self.assertTrue(all(len(problem) < 400 for problem in found), [len(problem) for problem in found])

    def test_assignment_names_with_a_prefix_or_suffix_are_caught(self):
        fake = "not-a-real-value-0000"
        names = ("DB_PASS" + "WORD", "db_pass" + "word", "access_" + "token", "MY_API" + "_KEY", "AWS_SECRET_" + "ACCESS_KEY",
                 "client_" + "secret", "REFRESH-" + "TOKEN", "app.pass" + "wd", "secret" + "_key", "access" + "_key", "pwd")
        for name in names:
            for joiner in ("=", ": ", " = ", "='"):
                with self.subTest(name=name, joiner=joiner):
                    found = problems(finding(evidence=f"The line {name}{joiner}{fake} was in the log."))
                    self.assertEqual(1, len(found), found)
                    self.assertIn("(password or secret assignment)", found[0])
                    self.assertNotIn(fake, found[0])

    def test_a_value_that_only_starts_like_a_placeholder_is_caught(self):
        for start in ("xxx", "XXX", "***", "redacted", "REDACTED-", "<", "[", "[redacted", "<redacted"):
            with self.subTest(start=start):
                found = problems(finding(evidence="pass" + "word=" + start + "not-a-real-value-0000"))
                self.assertEqual(1, len(found), found)
                self.assertIn("(password or secret assignment)", found[0])

    def test_placeholders_and_prose_about_secrets_are_still_not_flagged(self):
        key = "pass" + "word"
        for text in (f"{key}=xxxxxxxxxxxx", f"{key}: ************", f"{key}=REDACTED", f"{key}: redacted.", f"{key}=<redacted>",
                     f"{key}=<your-value-here>", f"{key}: [REDACTED]", f"db_{key}=[removed-by-reviewer]",
                     f"DB_{key.upper()}=******** was printed by the job", "api_key: xxxxxxxx, rotated since",
                     "The token: see the vault entry.", "The secret is stored in the vault; value not recorded.",
                     "The password rotation policy: every 90 days.", "password_policy: minimum-14-characters",
                     "The tokenizer=sentencepiece setting is unrelated.", "Secrets: none found in the repository.",
                     "The access key was rotated; keypair: ed25519-2026-rotation is unrelated."):
            with self.subTest(text=text):
                self.assertEqual([], problems(finding(evidence=text)))

    def test_sla_days_are_bounded(self):
        valid = write_json(self.folder.name, "valid.json", fixture("findings.valid.json"))
        for text in ("High=9999999", "High=3651", "Critical=7,Low=99999999999999999999"):
            with self.subTest(sla=text):
                code, out, err = call(register, ["summary", valid, "--sla", text, "--as-of", AS_OF])
                self.assertEqual((2, ""), (code, out))
                self.assertIn("3650", err)
        self.assertEqual(0, call(register, ["summary", valid, "--sla", "High=3650,Low=0", "--as-of", "2026-11-27"])[0])
        for days in (9999999, 3651, 10 ** 30):
            with self.subTest(sla_days=days):
                document = fixture("findings.valid.json")
                document["sla_days"]["High"] = days
                self.assertIn("register: 'sla_days.High' must be a whole number of days from 0 to 3650",
                              register.validate_findings(document["findings"], {"sla_days": document["sla_days"]}))
                for command, code, text in self.outputs(document):
                    with self.subTest(command=command):
                        self.assertEqual(1, code)
                        self.assertNotIn("Traceback", text)
        self.assertEqual([], problems(finding(), sla_days={"High": 3650, "Low": 0}))

    def test_a_due_date_past_the_end_of_the_calendar_is_no_due_date(self):
        result = summary([finding(identified="9999-12-01", due=...)], sla={"High": 3650})
        self.assertEqual((None, ["F-001"]), (result["findings"][0]["due"], result["without_due_date"]))

    def test_duplicate_keys_and_deep_nesting_exit_two(self):
        text = json.dumps(fixture("findings.valid.json"))
        doubled = text.replace('"findings": [', '"findings": [], "findings": [', 1)
        nested = text.replace('"severity": "High"', '"severity": "Low", "severity": "High"', 1)
        self.assertNotIn(text, (doubled, nested))
        for label, content, expected in (("top level", doubled, "duplicate key"), ("in a finding", nested, "duplicate key"),
                                         ("deep nesting", "[" * 100000 + "]" * 100000, "nested too deeply")):
            path = self.folder.name + "/odd.json"
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            for argv in (["validate", path], ["summary", path, "--as-of", AS_OF]):
                with self.subTest(case=label, command=argv[0]):
                    code, out, err = call(register, argv)
                    self.assertEqual((2, ""), (code, out))
                    self.assertIn(expected, err)
                    self.assertNotIn("Traceback", err)

    def test_an_oversized_register_exits_two(self):
        path = write_json(self.folder.name, "findings.json", fixture("findings.valid.json"))
        self.assertEqual(0, call(register, ["validate", path])[0])
        with open(path, "rb") as handle:
            size = len(handle.read())
        with mock.patch.object(register, "MAX_INPUT_BYTES", size - 1):
            for argv in (["validate", path], ["summary", path, "--as-of", AS_OF]):
                with self.subTest(command=argv[0]):
                    code, out, err = call(register, argv)
                    self.assertEqual((2, ""), (code, out))
                    self.assertIn("is larger than", err)
        self.assertGreaterEqual(register.MAX_INPUT_BYTES, 8 * 1024 * 1024)

    def test_adversarial_text_is_scanned_in_linear_time(self):
        jwt_start = "ey" + "J" + "a" * 8
        key = "pass" + "word"
        shapes = (jwt_start + "-", jwt_start + "_", jwt_start + "." + jwt_start + "-", "-" + jwt_start + "." + "ey" + "J",
                  key + "=<", key + " : ", key + "=xxx*", key + ": aaaa bbbb ", key + '"', "'" + key + "' ",
                  "-----BEGIN A", "bearer \t", "xox" + "b-", "gh" + "p_a", "Account" + "Key=A", "?sig" + "=a", " ", "a")
        for shape in shapes:
            with self.subTest(shape=shape):
                text = shape * (300_000 // len(shape) + 1)
                started = time.perf_counter()
                register.looks_secret(text)
                self.assertLess(time.perf_counter() - started, 2.0)
        path = write_json(self.folder.name, "long.json", [finding(evidence=(jwt_start + "-") * 25_000)])
        started = time.perf_counter()
        code, out, err = call(register, ["validate", path])
        self.assertLess(time.perf_counter() - started, 3.0)
        self.assertEqual((0, ""), (code, err), out)
        # A token of ordinary size is still caught: a long header, a payload of several thousand characters.
        token = ".".join(("ey" + "J" + "h" * 400, "ey" + "J" + "p" * 6000, "s" * 342))
        found = problems(finding(evidence=f"The job printed {token} in its log."))
        self.assertEqual(1, len(found), found)
        self.assertIn("(JSON Web Token shape)", found[0])

    def test_quoted_assignment_names_are_caught(self):
        fake = "not-a-real-value-0000"
        key = "pass" + "word"
        for text in ('{"%s": "%s"}' % (key, fake), "'api_" + "key': '%s'" % fake, '"%s" : "%s"' % (key, fake),
                     '{"DB_%s":"%s"}' % (key.upper(), fake), '"client_' + 'secret"=%s' % fake, "'%s'=%s" % (key, fake),
                     '{"access_' + 'token": "%s", "expires_in": 3600}' % fake):
            with self.subTest(text=text.replace(fake, "...")):
                found = problems(finding(evidence=f"The response body was {text} in the trace."))
                self.assertEqual(1, len(found), found)
                self.assertIn("(password or secret assignment)", found[0])
                self.assertNotIn(fake, found[0])
        for text in ('{"%s": "[REDACTED]"}' % key, '{"%s": "<redacted>"}' % key, "'api_" + "key': '********'",
                     '{"%s": null}' % key, '{"%s": ""}' % key, '{"%s": "xxxxxxxx", "user": "svc-build"}' % key,
                     '{"%s_policy": "minimum-14-characters"}' % key, 'The "token" field: see the vault entry.'):
            with self.subTest(text=text):
                self.assertEqual([], problems(finding(evidence=text)))

    def test_prose_after_a_secret_word_and_a_colon_is_not_flagged(self):
        key = "pass" + "word"
        for text in ("token: validation is missing", f"{key}: complexity is not enforced",
                     f"Finding summary. {key}: complexity is not enforced on the admin console.",
                     "api_key: rotation was never scheduled", f"{key} = rotation is manual, see the runbook",
                     "secret: management relies on a shared spreadsheet"):
            with self.subTest(text=text):
                self.assertEqual([], problems(finding(evidence=text)))
        fake = "not-a-real-value-0000"
        for text in (f"{key}: {fake} is in the file", f"{key}: Complexity1 is not enforced", "token: abcdefgh12 is set",
                     f'{key}: "validation is missing"', f"{key}: validation", f"{key}=validation;",
                     f"{key}: validationismissing x9", f'"{key}": "complexity is not enforced"'):
            with self.subTest(text=text):
                found = problems(finding(evidence=text))
                self.assertEqual(1, len(found), found)
                self.assertIn("(password or secret assignment)", found[0])

    def test_a_risk_acceptance_without_a_valid_expiry_is_not_settled(self):
        for label, value in (("missing", ...), ("malformed", "next quarter"), ("not text", 20261130),
                             ("not a calendar date", "2026-02-30"), ("empty", "")):
            with self.subTest(acceptance_expires=label):
                accepted = finding(status="risk-accepted", acceptance_expires=value, blocking=True, due="2026-10-01")
                result = summary([accepted], as_of="2026-12-01")
                self.assertEqual(1, result["blocking_unsettled"])
                self.assertEqual([("F-001", 61)], [(item["id"], item["days_overdue"]) for item in result["overdue"]])
                self.assertEqual([], result["expired_risk_acceptances"])
                undated = finding(status="risk-accepted", acceptance_expires=value, identified=..., due=...)
                self.assertEqual(["F-001"], summary([undated], as_of="2026-12-01")["without_due_date"])
        dated = finding(status="risk-accepted", acceptance_expires="2027-01-31", blocking=True, due="2026-10-01")
        result = summary([dated], as_of="2026-12-01")
        self.assertEqual((0, []), (result["blocking_unsettled"], result["overdue"]))

    def test_nesting_that_the_loader_accepts_never_raises(self):
        marker = "@@DEEP@@"
        deep = "[" * 3000 + '"x"' + "]" * 3000
        wide = json.dumps({"k": {"k": [{"k": ["x"] * 3}] * 3}})
        cases = {"an extra field": lambda doc: doc["findings"][0].update(retest=marker),
                 "the owner": lambda doc: doc["findings"][0].update(owner=marker),
                 "the severity": lambda doc: doc["findings"][0].update(severity=marker),
                 "the id": lambda doc: doc["findings"][0].update(id=marker),
                 "a register-level key": lambda doc: doc.update(engagement=marker)}
        for label, change in cases.items():
            document = fixture("findings.valid.json")
            change(document)
            for name, nested in (("deep", deep), ("wide", wide)):
                path = self.folder.name + "/nested.json"
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(json.dumps(document).replace(json.dumps(marker), nested))
                for argv in (["validate", path], ["validate", path, "--format", "json"], ["summary", path, "--as-of", AS_OF],
                             ["summary", path, "--as-of", AS_OF, "--format", "json"]):
                    with self.subTest(where=label, nesting=name, command=" ".join(argv[:1] + argv[2:])):
                        code, out, err = call(register, argv)
                        self.assertIn(code, (0, 1, 2))
                        self.assertNotIn("Traceback", out + err)
                        if code == 2:
                            self.assertEqual("", out)
                            self.assertIn("nested too deeply", err)
        strings = list(register.iter_strings({"b": ["x", {"d": "y", "c": ["z"]}], "a": "w"}))
        self.assertEqual(["a", "w", "b", "x", "c", "z", "d", "y"], strings)
        # Whatever an interpreter still cannot print or serialize ends as unreadable input, never as a traceback.
        valid = write_json(self.folder.name, "valid.json", fixture("findings.valid.json"))
        for argv in (["validate", valid], ["summary", valid, "--as-of", AS_OF]):
            with self.subTest(backstop=argv[0]), mock.patch.object(register, "validate_findings", side_effect=RecursionError):
                code, out, err = call(register, argv)
                self.assertEqual((2, ""), (code, out))
                self.assertIn("nested too deeply", err)

    def test_text_output_survives_a_console_that_is_not_utf_8(self):
        document = fixture("findings.valid.json")
        document["findings"][0].update(id="F-\u2603", severity="Sev\u2603re", owner="Team \u2603", due="2026-01-01")
        path = write_json(self.folder.name, "snow.json", document)
        for argv in (["validate", path], ["summary", path, "--as-of", AS_OF]):
            with self.subTest(command=argv[0]):
                code, out, err = call_legacy_console(register, argv)
                self.assertEqual((1, ""), (code, err))
                self.assertIn("F-\\u2603", out)
                self.assertTrue(out.splitlines()[-1].startswith("INVALID:"), out)
        code, out, err = call_legacy_console(register, ["validate", self.folder.name + "/missing-\u2603.json"])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("missing-\\u2603.json", err)


if __name__ == "__main__":
    unittest.main()
