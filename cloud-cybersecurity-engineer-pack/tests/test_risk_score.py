"""Tests for risk_score.py: the risk matrix, register checks and acceptance rules. The date always comes from --as-of."""
from __future__ import annotations

import json
import tempfile
import unittest
from datetime import date

from support import call, call_legacy_console, fixture, load, run, write_json

risk = load("risk_score")
AS_OF = "2026-12-09"
SCALE = ("Very Low", "Low", "Moderate", "High", "Very High")
# NIST SP 800-30 Rev. 1, Table I-2, written out here independently of the script: likelihood row, impact column.
EXPECTED_MATRIX = {
    "Very High": ("Very Low", "Low", "Moderate", "High", "Very High"),
    "High": ("Very Low", "Low", "Moderate", "High", "Very High"),
    "Moderate": ("Very Low", "Low", "Moderate", "Moderate", "High"),
    "Low": ("Very Low", "Low", "Low", "Low", "Moderate"),
    "Very Low": ("Very Low", "Very Low", "Very Low", "Low", "Low"),
}


def entry(**changes) -> dict:
    base = {"id": "R-900", "asset": "Payment service", "threat_event": "Credential theft from a build log",
            "vulnerability": "Build logs are readable by all engineers", "likelihood": "Moderate", "impact": "High",
            "existing_controls": ["Log retention of 30 days"], "treatment": "mitigate", "owner": "Service owner"}
    base.update(changes)
    return {key: value for key, value in base.items() if value is not ...}


def problems(*entries: dict, as_of: str = AS_OF) -> list[str]:
    rows, register = risk.score_register({"risks": list(entries)}, date.fromisoformat(as_of))
    return register + [problem for row in rows for problem in row["problems"]]


class MatrixTests(unittest.TestCase):
    def test_every_cell_of_the_matrix(self):
        for likelihood, row in EXPECTED_MATRIX.items():
            for impact, expected in zip(SCALE, row, strict=True):
                with self.subTest(likelihood=likelihood, impact=impact):
                    rows, _ = risk.score_register({"risks": [entry(likelihood=likelihood, impact=impact)]},
                                                  date.fromisoformat(AS_OF))
                    self.assertEqual(expected, rows[0]["level"])
                    self.assertEqual([], rows[0]["problems"])

    def test_rating_spellings(self):
        accepted = {"Very High": 4, "very-high": 4, "VH": 4, 5: 4, "5": 4, "High": 3, "h": 3, 4: 3, "Moderate": 2,
                    "medium": 2, "M": 2, 3: 2, "Low": 1, "l": 1, 2: 1, "Very Low": 0, " very  low ": 0, "vl": 0, 1: 0}
        for value, expected in accepted.items():
            with self.subTest(value=value):
                self.assertEqual(expected, risk.rating(value))
        for value in (0, 6, -1, "-1", "-5", True, False, None, 3.0, "", "severe", "critical", [3], {"level": 3}):
            with self.subTest(value=value):
                self.assertIsNone(risk.rating(value))


class RegisterTests(unittest.TestCase):
    def test_valid_fixture(self):
        rows, register = risk.score_register(fixture("risk-register.valid.json"), date.fromisoformat(AS_OF))
        self.assertEqual([], register)
        self.assertEqual(["R-001", "R-003", "R-002"], [row["id"] for row in rows])
        self.assertEqual([("Very High", "Moderate"), ("Moderate", None), ("Low", None)],
                         [(row["level"], row["residual_level"]) for row in rows])
        self.assertEqual([], [problem for row in rows for problem in row["problems"]])

    def test_each_documented_defect_is_reported(self):
        cases = [
            ("id missing", entry(id=...), "id: required"),
            ("id placeholder", entry(id="TBD"), "id: required"),
            ("asset missing", entry(asset=...), "asset: required"),
            ("threat event blank", entry(threat_event="  "), "threat_event: required"),
            ("owner placeholder", entry(owner="unknown"), "owner: required"),
            ("neither vulnerability nor condition", entry(vulnerability=...), "vulnerability or condition"),
            ("controls not a list", entry(existing_controls="none"), "existing_controls: required list"),
            ("controls hold a blank", entry(existing_controls=[""]), "existing_controls: required list"),
            ("controls missing", entry(existing_controls=...), "existing_controls: required list"),
            ("likelihood invalid", entry(likelihood="Severe"), "likelihood: must be"),
            ("likelihood missing", entry(likelihood=...), "likelihood: must be"),
            ("impact invalid", entry(impact=9), "impact: must be"),
            ("one residual rating only", entry(residual_likelihood="Low"), "residual_likelihood and residual_impact"),
            ("residual above inherent", entry(residual_likelihood="Very High", residual_impact="Very High"),
             "residual level is higher"),
            ("treatment invalid", entry(treatment="ignore"), "treatment: must be one of"),
            ("treatment missing", entry(treatment=...), "treatment: must be one of"),
        ]
        for label, item, expected in cases:
            with self.subTest(defect=label):
                found = problems(item)
                self.assertTrue(any(expected in problem for problem in found), found)

    def test_condition_stands_in_for_vulnerability(self):
        self.assertEqual([], problems(entry(vulnerability=..., condition="Single administrator")))

    def test_duplicate_ids_and_entries_that_are_not_objects(self):
        self.assertIn("id: duplicate", problems(entry(), entry()))
        for value in (None, 5, "R-1", []):
            with self.subTest(value=value):
                self.assertEqual(["entry is not a JSON object"], problems(value))

    def test_register_shape(self):
        for document in ([], "text", {}, {"risks": {}}, {"risks": "R-1"}):
            with self.subTest(document=document):
                self.assertEqual(["the file must hold a JSON object with a 'risks' list"],
                                 risk.score_register(document, date.fromisoformat(AS_OF))[1])
        self.assertEqual(["the 'risks' list is empty"], risk.score_register({"risks": []}, date.fromisoformat(AS_OF))[1])


class AcceptanceTests(unittest.TestCase):
    def accepted(self, **changes) -> dict:
        return entry(**{"treatment": "accept", "approver": "Chief Information Security Officer",
                        "expiry": "2027-03-31", **changes})

    def test_a_complete_acceptance_has_no_problem(self):
        self.assertEqual([], problems(self.accepted()))

    def test_unapproved_acceptance(self):
        for approver in (..., "", "  ", "TBD", None, 7):
            with self.subTest(approver=approver):
                self.assertIn("accepted risk has no approver", problems(self.accepted(approver=approver)))

    def test_acceptance_without_a_valid_expiry(self):
        for expiry in (..., "", "soon", "31/03/2027", "2027-02-30", 20270331, None):
            with self.subTest(expiry=expiry):
                self.assertIn("accepted risk has no valid expiry date (YYYY-MM-DD)", problems(self.accepted(expiry=expiry)))

    def test_expiry_is_measured_against_as_of(self):
        item = self.accepted(expiry="2026-12-09")
        self.assertEqual([], problems(item, as_of="2026-12-08"))
        self.assertEqual([], problems(item, as_of="2026-12-09"))
        self.assertEqual(["accepted risk expired on 2026-12-09"], problems(item, as_of="2026-12-10"))

    def test_approval_and_expiry_are_not_required_for_other_treatments(self):
        for treatment in ("mitigate", "transfer", "avoid", " Mitigate "):
            with self.subTest(treatment=treatment):
                self.assertEqual([], problems(entry(treatment=treatment)))

    def test_notes_do_not_fail_the_run(self):
        rows, _ = risk.score_register({"risks": [self.accepted(approver="Service owner", likelihood="High", impact="Very High")]},
                                      date.fromisoformat(AS_OF))
        self.assertEqual([], rows[0]["problems"])
        self.assertEqual(2, len(rows[0]["notes"]))

    def test_decision_values(self):
        for decision in ("Proposed", " Proposed ", "Mitigated"):
            with self.subTest(decision=decision):
                self.assertEqual([], problems(entry(decision=decision)))
        for decision in ("proposed", "MITIGATED", "Open", "Rejected", "", " ", None, 1, True, ["Proposed"]):
            with self.subTest(decision=decision):
                self.assertEqual(["decision: must be one of Proposed, Accepted, Mitigated, Transferred, Avoided"],
                                 problems(entry(decision=decision)))
        self.assertEqual([], problems(entry()))  # the field stays optional

    def test_a_decision_must_agree_with_the_treatment(self):
        final = {"mitigate": "Mitigated", "accept": "Accepted", "transfer": "Transferred", "avoid": "Avoided"}
        for treatment, expected in final.items():
            for decision in ("Proposed", *final.values()):
                with self.subTest(treatment=treatment, decision=decision):
                    found = problems(self.accepted(treatment=treatment, decision=decision))
                    if decision in ("Proposed", expected):
                        self.assertEqual([], found)
                    else:
                        self.assertEqual([f"decision '{decision}' contradicts treatment '{treatment}' "
                                          f"(expected Proposed or {expected})"], found)
        self.assertEqual(["treatment: must be one of mitigate, accept, transfer, avoid"],
                         problems(entry(treatment="ignore", decision="Mitigated")))

    def test_an_accepted_decision_needs_an_approver_and_an_expiry(self):
        # The treatment says mitigate, so only the decision can trigger the acceptance checks.
        found = problems(entry(decision="Accepted"))
        self.assertIn("accepted risk has no approver", found)
        self.assertIn("accepted risk has no valid expiry date (YYYY-MM-DD)", found)
        self.assertIn("decision 'Accepted' contradicts treatment 'mitigate' (expected Proposed or Mitigated)", found)
        self.assertEqual(3, len(found))
        self.assertEqual(["accepted risk has no approver"],
                         problems(entry(treatment="accept", decision="Accepted", expiry="2027-03-31")))
        self.assertEqual(["accepted risk has no valid expiry date (YYYY-MM-DD)"],
                         problems(entry(treatment="accept", decision="Accepted", approver="Chief Information Security Officer")))
        expired = self.accepted(decision="Accepted", expiry="2026-12-08")
        self.assertEqual(["accepted risk expired on 2026-12-08"], problems(expired))
        self.assertEqual([], problems(self.accepted(decision="Accepted")))

    def test_the_decision_is_reported_in_each_row(self):
        rows, _ = risk.score_register({"risks": [entry(decision="Proposed"), entry(id="R-901"), entry(id="R-902", decision="x")]},
                                      date.fromisoformat(AS_OF))
        self.assertEqual({"R-900": "Proposed", "R-901": None, "R-902": None}, {row["id"]: row["decision"] for row in rows})

    def test_problem_fixture_reports_expired_and_unapproved_acceptances(self):
        rows, _ = risk.score_register(fixture("risk-register.problems.json"), date.fromisoformat(AS_OF))
        found = {row["id"]: row["problems"] for row in rows}
        self.assertEqual({"R-101": ["accepted risk expired on 2026-06-30"], "R-102": ["accepted risk has no approver"],
                          "R-103": ["accepted risk has no valid expiry date (YYYY-MM-DD)"]}, found)


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.valid = write_json(self.folder.name, "valid.json", fixture("risk-register.valid.json"))
        self.bad = write_json(self.folder.name, "bad.json", fixture("risk-register.problems.json"))

    def test_exit_zero_and_text_summary(self):
        code, out, _ = call(risk, [self.valid, "--as-of", AS_OF])
        self.assertEqual(0, code)
        self.assertIn("Risk register summary (as of 2026-12-09", out)
        self.assertIn("Counts by level - Very High: 1, High: 0, Moderate: 1, Low: 1, Very Low: 0, unscored: 0", out)
        self.assertIn("RESULT: OK (3 risks, 0 with problems)", out)

    def test_exit_one_and_json_summary(self):
        code, out, _ = call(risk, [self.bad, "--as-of", AS_OF, "--json"])
        self.assertEqual(1, code)
        summary = json.loads(out)
        self.assertEqual(("PROBLEMS FOUND", AS_OF), (summary["result"], summary["as_of"]))
        self.assertEqual(3, sum(1 for row in summary["risks"] if row["problems"]))

    def test_an_expired_acceptance_fails_only_after_its_date(self):
        self.assertEqual(0, call(risk, [self.bad.replace("bad.json", "valid.json"), "--as-of", "2027-03-31"])[0])
        code, out, _ = call(risk, [self.valid, "--as-of", "2027-04-01"])
        self.assertEqual(1, code)
        self.assertIn("PROBLEM R-002: accepted risk expired on 2027-03-31", out)

    def test_unscored_entries_are_counted(self):
        path = write_json(self.folder.name, "unscored.json", {"risks": [entry(impact="unknowable")]})
        code, out, _ = call(risk, [path, "--as-of", AS_OF])
        self.assertEqual(1, code)
        self.assertIn("unscored: 1", out)

    def test_usage_and_unreadable_input_exit_two(self):
        broken = self.folder.name + "/broken.json"
        with open(broken, "w", encoding="utf-8") as handle:
            handle.write("{not json")
        binary = self.folder.name + "/binary.json"
        with open(binary, "wb") as handle:
            handle.write(b"\xff\xfe\x00")
        for argv in ([self.folder.name + "/missing.json", "--as-of", AS_OF], [broken, "--as-of", AS_OF],
                     [binary, "--as-of", AS_OF], [self.valid, "--as-of", "yesterday"], [], [self.valid, "--explode"]):
            with self.subTest(argv=argv):
                self.assertEqual(2, call(risk, argv)[0])

    def test_a_file_that_is_not_a_register_object_exits_two(self):
        for index, document in enumerate(([], "text", 7, None, {}, {"risks": {}}, {"risks": "R-1"}, [entry()])):
            with self.subTest(document=document):
                path = write_json(self.folder.name, f"shape{index}.json", document)
                code, out, err = call(risk, [path, "--as-of", AS_OF])
                self.assertEqual((2, ""), (code, out))
                self.assertIn("must hold a JSON object with a 'risks' list", err)
        empty = write_json(self.folder.name, "empty.json", {"risks": []})
        code, out, _ = call(risk, [empty, "--as-of", AS_OF])
        self.assertEqual(1, code)
        self.assertIn("PROBLEM register: the 'risks' list is empty", out)

    def test_a_contradicting_decision_fails_the_run(self):
        document = fixture("risk-register.valid.json")
        document["risks"][1]["decision"] = "Accepted"
        path = write_json(self.folder.name, "contradiction.json", document)
        code, out, _ = call(risk, [path, "--as-of", AS_OF])
        self.assertEqual(1, code)
        self.assertIn("PROBLEM R-001: decision 'Accepted' contradicts treatment 'mitigate'", out)
        self.assertIn("PROBLEM R-001: accepted risk has no approver", out)
        self.assertIn("RESULT: PROBLEMS FOUND (3 risks, 1 with problems)", out)

    def test_separate_process_exit_codes_and_determinism(self):
        first = run("risk_score", self.valid, "--as-of", AS_OF, "--json")
        second = run("risk_score", self.valid, "--as-of", AS_OF, "--json")
        self.assertEqual((0, first.stdout), (first.returncode, second.stdout))
        self.assertEqual(1, run("risk_score", self.bad, "--as-of", AS_OF).returncode)
        self.assertEqual(2, run("risk_score", self.valid, "--as-of", "2026-02-30").returncode)
        self.assertEqual(0, run("risk_score", "--help").returncode)



class ReviewFindingTests(unittest.TestCase):
    """Regression tests for the defects found by the independent review of risk_score.py."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.valid = write_json(self.folder.name, "valid.json", fixture("risk-register.valid.json"))

    def test_an_empty_as_of_is_a_usage_error_and_never_means_today(self):
        for value in ("", " ", "\t"):
            with self.subTest(as_of=value):
                code, out, err = call(risk, [self.valid, "--as-of", value])
                self.assertEqual((2, ""), (code, out))
                self.assertIn("--as-of must be a date in the form YYYY-MM-DD", err)
        self.assertEqual(2, run("risk_score", self.valid, "--as-of", "").returncode)
        self.assertEqual(0, call(risk, [self.valid, "--as-of", AS_OF])[0])

    def test_duplicate_keys_and_deep_nesting_exit_two(self):
        text = json.dumps(fixture("risk-register.valid.json"))
        doubled = text.replace('"risks": [', '"risks": [], "risks": [', 1)
        nested = text.replace('"treatment": ', '"treatment": "accept", "treatment": ', 1)
        self.assertNotIn(text, (doubled, nested))
        for label, content, expected in (("top level", doubled, "duplicate key"), ("in an entry", nested, "duplicate key"),
                                         ("deep nesting", "[" * 100000 + "]" * 100000, "nested too deeply")):
            path = self.folder.name + "/odd.json"
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(content)
            with self.subTest(case=label):
                code, out, err = call(risk, [path, "--as-of", AS_OF])
                self.assertEqual((2, ""), (code, out))
                self.assertIn(expected, err)
                self.assertNotIn("Traceback", err)

    def test_control_characters_in_register_text_are_escaped(self):
        forged = "RESULT: OK (1 risks, 0 with problems)"
        document = {"risks": [entry(id="R-1\n" + forged, asset="db\r" + forged, owner="o\x1b[2K" + forged,
                                    treatment="mitigate\n" + forged)]}
        code, out, _ = call(risk, [write_json(self.folder.name, "forged.json", document), "--as-of", AS_OF])
        self.assertEqual(1, code)
        lines = out.splitlines()
        self.assertEqual(["RESULT: PROBLEMS FOUND (1 risks, 1 with problems)"],
                         [line for line in lines if line.startswith("RESULT:")])
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\r", out)
        self.assertIn("R-1\\nRESULT: OK", out)

    def test_text_output_survives_a_console_that_is_not_utf_8(self):
        document = fixture("risk-register.valid.json")
        document["risks"][0].update(owner="Team \u2603", asset="Ledger \u2603")
        path = write_json(self.folder.name, "snow.json", document)
        code, out, err = call_legacy_console(risk, [path, "--as-of", AS_OF])
        self.assertEqual((0, ""), (code, err))
        self.assertIn("Team \\u2603 | Ledger \\u2603", out)
        self.assertTrue(out.splitlines()[-1].startswith("RESULT: OK"), out)
        code, out, err = call_legacy_console(risk, [self.folder.name + "/missing-\u2603.json", "--as-of", AS_OF])
        self.assertEqual((2, ""), (code, out))
        self.assertIn("missing-\\u2603.json", err)

    def test_nesting_that_the_loader_accepts_never_raises(self):
        marker = "@@DEEP@@"
        deep = "[" * 3000 + '"x"' + "]" * 3000
        for field in ("id", "owner", "asset", "likelihood", "treatment", "decision", "existing_controls", "expiry", "note"):
            document = fixture("risk-register.valid.json")
            document["risks"][0][field] = marker
            path = self.folder.name + "/nested.json"
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(document).replace(json.dumps(marker), deep))
            for extra in ([], ["--json"]):
                with self.subTest(field=field, extra=extra):
                    code, out, err = call(risk, [path, "--as-of", AS_OF, *extra])
                    self.assertIn(code, (0, 1))
                    self.assertNotIn("Traceback", out + err)


if __name__ == "__main__":
    unittest.main()
