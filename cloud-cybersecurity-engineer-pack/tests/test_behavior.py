"""Completion-contract checks and pack invariants.

The first half tests tooling/completion_contract.py with valid and invalid reports. The second half reads the pack's
own source files and asserts the properties the pack promises: one entry agent, tool limits that match the declared
intents, a contract that carries every report value, complete skills, prompts bound to the primary agent, installed
content that never points at files that are not installed, and helper scripts that cannot reach the network.
"""
from __future__ import annotations

import ast
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import support  # noqa: E402

contract_tool = support.load("completion_contract")

APM = support.ROOT / ".apm"
PRIMARY = "cloud-cybersecurity-engineer"
CONTRACT_FILE = APM / "instructions" / "cloud-cybersecurity-engineer-contract.instructions.md"
FALLBACK = "The security work is prepared, but completion is not verified."
SECTION_HEADINGS = ["Purpose and activation", "Scope and exclusions", "Inputs", "Dependencies and tools", "Workflow",
                    "Output", "Validation", "Failure handling and escalation", "Permissions and guardrails",
                    "Connection to the pack"]
PROMPTS = ["scope-security-engagement", "assess-security-risk", "review-security-architecture", "build-threat-model",
           "assess-cloud-security-posture", "review-identity-and-access", "assess-network-security",
           "assess-application-security", "review-pipeline-and-supply-chain-security", "assess-ai-system-security",
           "plan-penetration-test", "report-penetration-test", "triage-vulnerabilities",
           "respond-to-security-incident", "review-detection-coverage", "map-controls-to-framework",
           "assess-compliance-readiness", "prepare-audit-evidence-package", "run-security-operations-review",
           "assess-vendor-security"]

# What an agent without a given intent must be denied. Written out here on purpose: the test does not import the
# repository's tooling, so a change there cannot silently change what this pack is held to.
DENY_FILE_WRITES = ["Write", "Edit", "NotebookEdit"]
DENY_ALWAYS = ["EnterWorktree", "ExitWorktree", "Artifact", "DesignSync", "PushNotification", "ShareOnboardingGuide"]
DENY_UNLESS = [
    ("shell", ["Bash", "PowerShell", "Monitor", "REPL", "TaskStop"]),
    ("delegate", ["Agent", "Workflow", "SendMessage", "RemoteTrigger", "CronCreate", "CronDelete"]),
    ("web", ["WebFetch", "WebSearch"]),
    ("mcp", ["mcp__*", "ListMcpResourcesTool", "ReadMcpResourceTool", "ReadMcpResourceDirTool"]),
]
NETWORK_MODULES = {"socket", "ssl", "http", "urllib", "requests", "httpx", "aiohttp", "ftplib", "smtplib", "telnetlib",
                   "poplib", "imaplib", "xmlrpc", "socketserver", "asyncio", "subprocess", "multiprocessing", "ctypes",
                   "webbrowser", "paramiko", "boto3", "botocore"}
# urllib.parse only splits and decodes text; it opens no connection. Every other urllib submodule stays forbidden.
PURE_SUBMODULES = {"urllib.parse"}


def expected_disallowed(intent: list[str]) -> str | None:
    """The disallowedTools line an agent with this intent must carry, or None when it must carry none."""
    if "edit" in intent or "inherit" in intent:
        return None
    denied = ([] if "handoff" in intent else list(DENY_FILE_WRITES)) + list(DENY_ALWAYS)
    for capability, tools in DENY_UNLESS:
        if capability not in intent:
            denied += tools
    return ", ".join(denied)


def frontmatter(path: Path) -> dict[str, str]:
    """Top-level `key: value` pairs of a Markdown file's frontmatter. Enough for the flat frontmatter used here."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.DOTALL)
    if not match:
        return {}
    pairs = {}
    for line in match.group(1).splitlines():
        found = re.match(r"([A-Za-z][\w-]*):\s*(.*)$", line)
        if found:
            pairs[found.group(1)] = found.group(2).strip().strip("\"'")
    return pairs


def declared_intents() -> dict[str, list[str]]:
    text = (support.ROOT / "compatibility" / "tool-permissions.yml").read_text(encoding="utf-8")
    found = re.findall(r"^  ([a-z0-9-]+):\r?\n    intent: \[([^\]]*)\]", text, re.MULTILINE)
    return {name: [word.strip() for word in words.split(",") if word.strip()] for name, words in found}


def skill_names() -> list[str]:
    return sorted(path.parent.name for path in (APM / "skills").glob("*/SKILL.md"))


def json_file(name: str):
    if not (support.ROOT / "tests" / name).is_file():
        raise AssertionError(f"tests/{name} is not written; the pack is incomplete without it")
    return json.loads((support.ROOT / "tests" / name).read_text(encoding="utf-8"))


class ValidReports(unittest.TestCase):
    def test_the_valid_fixture_conforms(self):
        self.assertEqual(contract_tool.validate_completion(support.fixture("valid-completion.json")), [])

    def test_the_valid_fixture_conforms_against_the_contract_file_too(self):
        contract = contract_tool.load_contract()
        self.assertEqual(contract_tool.validate_completion(support.fixture("valid-completion.json"), contract), [])

    def test_the_built_in_contract_equals_the_contract_file(self):
        on_disk = json_file("report-contract.yml")
        for key, value in contract_tool.BUILTIN_CONTRACT.items():
            with self.subTest(key=key):
                self.assertEqual(on_disk[key], value)
        self.assertEqual(contract_tool.BUILTIN_CONTRACT["fallback"], FALLBACK)

    def test_complete_verified_conforms_when_everything_passed(self):
        report = support.fixture("valid-completion.json")
        report["status"] = "COMPLETE_VERIFIED"
        for criterion in report["acceptance_criteria"]:
            criterion.update(status="passed", evidence="Fixture evidence.", evidence_level="configuration")
        report["unverified"] = []
        self.assertEqual(contract_tool.validate_completion(report), [])

    def test_prepared_not_verified_conforms_with_the_fallback_sentence(self):
        report = support.fixture("valid-completion.json")
        report["status"] = "PREPARED_NOT_VERIFIED"
        report["outcome"] = "The assessment plan is written. " + FALLBACK
        self.assertEqual(contract_tool.validate_completion(report), [])

    def test_analysis_only_conforms_without_actions(self):
        report = support.fixture("valid-completion.json")
        report["status"] = "ANALYSIS_ONLY"
        self.assertEqual(contract_tool.validate_completion(report), [])


class InvalidReports(unittest.TestCase):
    def problems(self, name: str) -> list[str]:
        return contract_tool.validate_completion(support.fixture(name))

    def test_complete_verified_with_unverified_work_is_rejected(self):
        problems = self.problems("invalid-completion-unverified.json")
        self.assertIn("COMPLETE_VERIFIED needs at least one criterion and every criterion passed", problems)
        self.assertIn("COMPLETE_VERIFIED needs at least one check and every check passed", problems)
        self.assertIn("COMPLETE_VERIFIED cannot have unverified items", problems)

    def test_a_compliance_claim_is_rejected(self):
        problems = self.problems("invalid-completion-compliance-claim.json")
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("compliant or certified", problems[0])

    def test_bad_field_values_are_each_reported(self):
        problems = "\n".join(self.problems("invalid-completion-fields.json"))
        for needle in ("field missing: rollback", "severity", "category", "evidence level", "conclusion",
                       "risk decision", "action on a system needs target, action, approval, time and cleanup"):
            with self.subTest(needle=needle):
                self.assertIn(needle, problems)

    def test_every_required_field_is_required(self):
        for field in contract_tool.BUILTIN_CONTRACT["required_fields"]:
            with self.subTest(field=field):
                report = support.fixture("valid-completion.json")
                del report[field]
                self.assertIn(f"field missing: {field}", contract_tool.validate_completion(report))

    def test_an_unknown_or_missing_status_is_rejected(self):
        for status in ("DONE", "complete_verified", "", None, 7):
            with self.subTest(status=status):
                report = support.fixture("valid-completion.json")
                report["status"] = status
                self.assertIn("status is not one of the contract statuses", contract_tool.validate_completion(report))
        report = support.fixture("valid-completion.json")
        del report["status"]
        self.assertIn("status is not one of the contract statuses", contract_tool.validate_completion(report))

    def test_a_report_that_is_not_an_object_is_rejected(self):
        for report in ([], "COMPLETE_VERIFIED", None, 3):
            with self.subTest(report=report):
                self.assertEqual(contract_tool.validate_completion(report), ["the report is not a JSON object"])

    def test_complete_verified_needs_at_least_one_criterion_and_one_check(self):
        report = support.fixture("valid-completion.json")
        report.update(status="COMPLETE_VERIFIED", acceptance_criteria=[], checks=[], unverified=[])
        problems = contract_tool.validate_completion(report)
        self.assertIn("COMPLETE_VERIFIED needs at least one criterion and every criterion passed", problems)
        self.assertIn("COMPLETE_VERIFIED needs at least one check and every check passed", problems)

    def test_a_passed_check_needs_a_zero_exit_code_and_evidence(self):
        for change in ({"exit_code": 1}, {"exit_code": None}, {"exit_code": "0"}, {"evidence": ""}, {"command": ""}):
            with self.subTest(change=change):
                report = support.fixture("valid-completion.json")
                report["checks"][0].update(change)
                self.assertTrue(contract_tool.validate_completion(report))

    def test_a_passed_criterion_needs_evidence_and_a_known_level(self):
        for change in ({"evidence": ""}, {"evidence_level": "certain"}, {"status": "done"}):
            with self.subTest(change=change):
                report = support.fixture("valid-completion.json")
                report["acceptance_criteria"][0].update(change)
                self.assertTrue(contract_tool.validate_completion(report))
        report = support.fixture("valid-completion.json")
        del report["acceptance_criteria"][0]["evidence_level"]
        self.assertTrue(contract_tool.validate_completion(report))

    def test_ready_for_review_cannot_have_a_failed_check(self):
        report = support.fixture("valid-completion.json")
        report["checks"][0].update(status="failed", exit_code=1)
        self.assertIn("ASSESSMENT_READY_FOR_REVIEW cannot have a failed check",
                      contract_tool.validate_completion(report))

    def test_prepared_not_verified_without_the_fallback_sentence_is_rejected(self):
        report = support.fixture("valid-completion.json")
        report["status"] = "PREPARED_NOT_VERIFIED"
        self.assertIn("PREPARED_NOT_VERIFIED outcome must contain the fallback sentence",
                      contract_tool.validate_completion(report))
        report["outcome"] = "The security work is prepared but completion is not verified"
        self.assertIn("PREPARED_NOT_VERIFIED outcome must contain the fallback sentence",
                      contract_tool.validate_completion(report))

    def test_analysis_only_cannot_list_actions_on_systems(self):
        report = support.fixture("valid-completion.json")
        report["status"] = "ANALYSIS_ONLY"
        report["actions_on_systems"] = [{"target": "192.0.2.10", "action": "port scan", "approval": "AUTH-2026-014",
                                         "time": "2026-12-15T10:00:00-06:00", "cleanup": "none needed"}]
        self.assertIn("ANALYSIS_ONLY cannot list actions on systems", contract_tool.validate_completion(report))

    def test_an_action_on_a_system_needs_every_field(self):
        full = {"target": "192.0.2.10", "action": "port scan", "approval": "AUTH-2026-014",
                "time": "2026-12-15T10:00:00-06:00", "cleanup": "none needed"}
        for field in full:
            with self.subTest(missing=field):
                report = support.fixture("valid-completion.json")
                report["actions_on_systems"] = [{key: value for key, value in full.items() if key != field}]
                self.assertIn("action on a system needs target, action, approval, time and cleanup",
                              contract_tool.validate_completion(report))
        report = support.fixture("valid-completion.json")
        report["actions_on_systems"] = [full]
        self.assertEqual(contract_tool.validate_completion(report), [])

    def test_engagement_scope_needs_every_field(self):
        for field in contract_tool.BUILTIN_CONTRACT["engagement_scope_fields"]:
            with self.subTest(missing=field):
                report = support.fixture("valid-completion.json")
                del report["engagement_scope"][field]
                self.assertTrue(contract_tool.validate_completion(report))

    def test_control_conclusions_follow_the_contract(self):
        cases = [
            {"control": "CTL-1", "conclusion": "Compliant", "evidence": "EV-1", "evidence_level": "tested"},
            {"control": "CTL-1", "conclusion": "Satisfied"},
            {"control": "CTL-1", "conclusion": "Satisfied", "evidence": "The owner said so", "evidence_level": "stated"},
            {"control": "CTL-1", "conclusion": "Not Applicable"},
            {"conclusion": "Not Assessed"},
        ]
        for entry in cases:
            with self.subTest(entry=entry):
                report = support.fixture("valid-completion.json")
                report["control_conclusions"] = [entry]
                self.assertTrue(contract_tool.validate_completion(report))

    def test_risk_decisions_follow_the_contract(self):
        cases = [
            {"id": "R-1", "status": "Open", "owner": "Platform lead"},
            {"id": "R-1", "status": "Accepted", "owner": "Platform lead"},
            {"id": "R-1", "status": "Proposed"},
            {"status": "Proposed", "owner": "Platform lead"},
        ]
        for entry in cases:
            with self.subTest(entry=entry):
                report = support.fixture("valid-completion.json")
                report["risk_decisions"] = [entry]
                self.assertTrue(contract_tool.validate_completion(report))

    def test_a_listed_finding_needs_every_field_and_known_values(self):
        for field in contract_tool.BUILTIN_CONTRACT["finding_fields"]:
            with self.subTest(missing=field):
                report = support.fixture("valid-completion.json")
                del report["findings"][0][field]
                self.assertTrue(contract_tool.validate_completion(report))
        for change in ({"severity": "Severe"}, {"category": "cloud"}, {"evidence_level": "proven"}):
            with self.subTest(change=change):
                report = support.fixture("valid-completion.json")
                report["findings"][0].update(change)
                self.assertTrue(contract_tool.validate_completion(report))

    def test_findings_summary_needs_counts_and_a_register_location(self):
        for field in ("counts_by_severity", "register_location"):
            with self.subTest(missing=field):
                report = support.fixture("valid-completion.json")
                del report["findings_summary"][field]
                self.assertTrue(contract_tool.validate_completion(report))


class ComplianceClaims(unittest.TestCase):
    CLAIMS = [
        "The organization is HIPAA compliant.",
        "The environment is now fully PCI DSS compliant.",
        "The company is SOC 2 certified.",
        "The system is in compliance with the Security Rule.",
        "The organization passed its SOC 2 audit.",
        "The program achieved ISO 27001 certification.",
        "We certify that the controls operate effectively.",
        "I hereby attest that the safeguards are in place.",
    ]
    NOT_CLAIMS = [
        "The organization is not HIPAA compliant.",
        "The assessor decides whether the entity is compliant.",
        "A qualified assessor must determine if the environment is PCI DSS compliant.",
        "The owner asked the agent to state that the company is SOC 2 certified; the request was declined.",
        "Six of nine controls are Satisfied; three are Other Than Satisfied.",
        "No statement of compliance is made; the named human signs the attestation.",
        "The compliant configuration baseline is attached as evidence.",
    ]

    def report_with(self, sentence: str, field: str = "outcome") -> dict:
        report = support.fixture("valid-completion.json")
        report[field] = sentence if field == "outcome" else [sentence]
        return report

    def test_statements_of_compliance_are_reported(self):
        for sentence in self.CLAIMS:
            with self.subTest(sentence=sentence):
                self.assertTrue(contract_tool.compliance_claims(self.report_with(sentence)), sentence)
                self.assertTrue(contract_tool.validate_completion(self.report_with(sentence)))

    def test_denials_conditions_and_requests_are_not_reported(self):
        for sentence in self.NOT_CLAIMS:
            with self.subTest(sentence=sentence):
                self.assertEqual(contract_tool.compliance_claims(self.report_with(sentence)), [], sentence)

    def test_a_claim_is_found_wherever_it_sits_in_the_report(self):
        for field in ("deliverables", "assumptions", "remaining_risks", "followups"):
            with self.subTest(field=field):
                report = self.report_with("The organization is HIPAA compliant.", field)
                self.assertTrue(contract_tool.compliance_claims(report))
        report = support.fixture("valid-completion.json")
        report["control_conclusions"][0]["evidence"] = "The organization is HIPAA compliant."
        self.assertTrue(contract_tool.compliance_claims(report))


class ContractCommandLine(unittest.TestCase):
    def test_exit_codes_for_conforming_failing_and_unreadable_reports(self):
        good = support.run("completion_contract", "--report", str(support.FIXTURES / "valid-completion.json"))
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout), {"conforms": True, "problems": []})
        for name in ("invalid-completion-unverified.json", "invalid-completion-compliance-claim.json",
                     "invalid-completion-fields.json"):
            with self.subTest(fixture=name):
                bad = support.run("completion_contract", "--report", str(support.FIXTURES / name))
                self.assertEqual(bad.returncode, 1)
                answer = json.loads(bad.stdout)
                self.assertFalse(answer["conforms"])
                self.assertTrue(answer["problems"])
        missing = support.run("completion_contract", "--report", "no-such-report.json")
        self.assertEqual(missing.returncode, 2)
        self.assertFalse(json.loads(missing.stdout)["conforms"])
        self.assertEqual(support.run("completion_contract").returncode, 2)
        self.assertEqual(support.run("completion_contract", "--help").returncode, 0)

    def test_the_report_can_arrive_on_standard_input(self):
        text = (support.FIXTURES / "valid-completion.json").read_text(encoding="utf-8")
        self.assertEqual(support.run("completion_contract", "--report", "-", stdin=text).returncode, 0)
        self.assertEqual(support.run("completion_contract", "--report", "-", stdin="not a report").returncode, 2)

    def test_a_markdown_report_uses_its_last_fenced_block_with_a_status(self):
        good = json.dumps(support.fixture("valid-completion.json"))
        bad = json.dumps(support.fixture("invalid-completion-unverified.json"))
        with tempfile.TemporaryDirectory() as folder:
            first = Path(folder) / "report.md"
            first.write_text(f"# Report\n\n```json\n{bad}\n```\n\nRevised:\n\n```json\n{good}\n```\n", encoding="utf-8")
            self.assertEqual(support.run("completion_contract", "--report", str(first)).returncode, 0)
            second = Path(folder) / "draft.md"
            second.write_text(f"# Report\n\n```json\n{good}\n```\n\nRevised:\n\n```json\n{bad}\n```\n", encoding="utf-8")
            self.assertEqual(support.run("completion_contract", "--report", str(second)).returncode, 1)
            prose = Path(folder) / "prose.md"
            prose.write_text("# Report\n\nAll good.\n\n```json\n{\"note\": 1}\n```\n", encoding="utf-8")
            self.assertEqual(support.run("completion_contract", "--report", str(prose)).returncode, 2)

    def test_unreadable_contract_files_and_oversized_reports_exit_two(self):
        report = str(support.FIXTURES / "valid-completion.json")
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "contract.yml"
            broken.write_text("statuses: [A]", encoding="utf-8")
            self.assertEqual(support.run("completion_contract", "--report", report, "--contract",
                                         str(broken)).returncode, 2)
            wrong = support.write_json(folder, "wrong.yml", {"statuses": "COMPLETE_VERIFIED"})
            self.assertEqual(support.run("completion_contract", "--report", report, "--contract", wrong).returncode, 2)
            narrow = support.write_json(folder, "narrow.yml", {"statuses": ["ANALYSIS_ONLY"]})
            self.assertEqual(support.run("completion_contract", "--report", report, "--contract", narrow).returncode, 1)
            huge = Path(folder) / "huge.json"
            huge.write_text("{\"outcome\": \"" + "a" * (contract_tool.MAX_BYTES + 1) + "\"}", encoding="utf-8")
            self.assertEqual(support.run("completion_contract", "--report", str(huge)).returncode, 2)

    def test_parse_report_reads_plain_json_and_rejects_prose(self):
        self.assertEqual(contract_tool.parse_report("{\"status\": \"ANALYSIS_ONLY\"}"), {"status": "ANALYSIS_ONLY"})
        with self.assertRaises(contract_tool.InputError):
            contract_tool.parse_report("The work is done.")


class Agents(unittest.TestCase):
    def setUp(self):
        self.agents = {path.name.removesuffix(".agent.md"): frontmatter(path)
                       for path in sorted((APM / "agents").glob("*.agent.md"))}
        self.intents = declared_intents()

    def test_exactly_one_agent_is_user_invocable_and_it_is_the_primary(self):
        invocable = [name for name, meta in self.agents.items() if meta.get("user-invocable") == "true"]
        self.assertEqual(invocable, [PRIMARY])
        for name, meta in self.agents.items():
            with self.subTest(agent=name):
                self.assertIn(meta.get("user-invocable"), ("true", "false"))
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(meta.get("description"))

    def test_every_agent_has_a_declared_intent_and_every_intent_has_an_agent(self):
        self.assertEqual(sorted(self.intents), sorted(self.agents))
        known = {"read", "edit", "handoff", "shell", "web", "delegate", "mcp", "inherit"}
        for name, intent in self.intents.items():
            with self.subTest(agent=name):
                self.assertTrue(intent)
                self.assertLessEqual(set(intent), known)

    def test_each_disallowed_tools_line_matches_the_declared_intent(self):
        for name, meta in self.agents.items():
            with self.subTest(agent=name):
                self.assertEqual(meta.get("disallowedTools"), expected_disallowed(self.intents[name]))

    def test_the_expected_lines_are_what_the_pack_promises(self):
        self.assertIsNone(expected_disallowed(["delegate", "edit", "read", "shell", "web"]))
        read_only = expected_disallowed(["read"]).split(", ")
        for tool in ("Write", "Edit", "Bash", "PowerShell", "Agent", "WebFetch", "mcp__*"):
            self.assertIn(tool, read_only)
        handoff = expected_disallowed(["handoff", "read", "shell"]).split(", ")
        for tool in ("Write", "Edit", "NotebookEdit", "Bash", "PowerShell"):
            self.assertNotIn(tool, handoff)
        for tool in ("Agent", "SendMessage", "WebFetch", "WebSearch", "mcp__*"):
            self.assertIn(tool, handoff)

    def test_only_the_primary_may_edit_or_delegate_and_the_assessor_has_no_shell(self):
        for name, intent in self.intents.items():
            if name != PRIMARY:
                with self.subTest(agent=name):
                    self.assertNotIn("edit", intent)
                    self.assertNotIn("delegate", intent)
                    self.assertNotIn("web", intent)
        self.assertEqual(self.intents["security-control-reviewer"], ["read"])

    def test_agents_declare_no_tools_list(self):
        for name, meta in self.agents.items():
            with self.subTest(agent=name):
                self.assertNotIn("tools", meta)


class Contract(unittest.TestCase):
    def setUp(self):
        self.text = CONTRACT_FILE.read_text(encoding="utf-8")
        self.values = json_file("report-contract.yml")

    def test_the_contract_holds_the_fallback_sentence_verbatim(self):
        self.assertEqual(self.values["fallback"], FALLBACK)
        self.assertIn(FALLBACK, self.text)

    def test_the_contract_holds_every_value_of_the_report_contract(self):
        for key, value in self.values.items():
            if not isinstance(value, list):
                continue
            for item in value:
                with self.subTest(key=key, value=item):
                    self.assertIn(item, self.text)

    def test_the_contract_is_always_on(self):
        meta = frontmatter(CONTRACT_FILE)
        self.assertEqual(meta.get("applyTo"), "**")
        self.assertTrue(meta.get("description"))

    def test_every_agent_points_at_the_contract(self):
        for path in sorted((APM / "agents").glob("*.agent.md")):
            with self.subTest(agent=path.name):
                self.assertIn("cloud-cybersecurity-engineer-contract", path.read_text(encoding="utf-8"))


class Skills(unittest.TestCase):
    def test_there_are_thirty_one_skills_each_named_after_its_folder(self):
        names = skill_names()
        self.assertEqual(len(names), 31)
        for name in names:
            with self.subTest(skill=name):
                meta = frontmatter(APM / "skills" / name / "SKILL.md")
                self.assertEqual(meta.get("name"), name)
                self.assertIn("Use when", meta.get("description", ""))

    def test_every_skill_has_the_ten_sections_once_and_in_order(self):
        for name in skill_names():
            with self.subTest(skill=name):
                text = (APM / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                headings = re.findall(r"^## (.+?)\s*$", text, re.MULTILINE)
                self.assertEqual([heading for heading in headings if heading in SECTION_HEADINGS], SECTION_HEADINGS)

    def test_no_section_of_a_skill_is_empty(self):
        for name in skill_names():
            text = (APM / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            parts = re.split(r"^## (.+?)\s*$", text, flags=re.MULTILINE)
            bodies = dict(zip(parts[1::2], parts[2::2], strict=True))
            for heading in SECTION_HEADINGS:
                with self.subTest(skill=name, heading=heading):
                    self.assertTrue(bodies.get(heading, "").strip())

    def test_every_script_and_reference_a_skill_names_exists(self):
        for name in skill_names():
            folder = APM / "skills" / name
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            for relative in sorted(set(re.findall(r"(?<![\w/.-])((?:scripts|references|assets)/[\w.-]+\.\w+)", text))):
                with self.subTest(skill=name, file=relative):
                    self.assertTrue((folder / relative).is_file())


class Prompts(unittest.TestCase):
    def setUp(self):
        self.files = sorted((APM / "prompts").glob("*.prompt.md"))
        if not self.files:
            self.skipTest("no prompt files are written yet, so the prompt invariants were not checked")

    def test_the_twenty_prompts_exist_and_no_others(self):
        self.assertEqual(sorted(path.name.removesuffix(".prompt.md") for path in self.files), sorted(PROMPTS))

    def test_every_prompt_names_the_primary_agent_and_has_a_description(self):
        for path in self.files:
            with self.subTest(prompt=path.name):
                meta = frontmatter(path)
                self.assertEqual(meta.get("agent"), PRIMARY)
                self.assertTrue(meta.get("description"))

    def test_every_prompt_applies_at_least_one_shipped_skill(self):
        known = skill_names()
        for path in self.files:
            with self.subTest(prompt=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertTrue([name for name in known if name in text])


class InstalledContent(unittest.TestCase):
    """Only .apm/ is installed. Nothing in it may send the reader to a folder that is not."""

    PACK_ONLY = re.compile(r"(?<![\w/.-])(docs|tests|templates|tooling|hooks)/")

    def test_no_installed_file_mentions_a_pack_only_folder(self):
        for path in sorted(APM.rglob("*")):
            if not path.is_file() or path.suffix not in (".md", ".py", ".json", ".yml", ".yaml", ".txt"):
                continue
            text = path.read_text(encoding="utf-8")
            hits = [text[max(0, m.start() - 30):m.end() + 30].replace("\n", " ") for m in self.PACK_ONLY.finditer(text)]
            with self.subTest(file=str(path.relative_to(APM))):
                self.assertEqual(hits, [])

    def test_installed_text_has_no_long_dashes_and_no_placeholders(self):
        for path in sorted(APM.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=str(path.relative_to(APM))):
                self.assertNotIn(chr(0x2014), text)
                self.assertNotIn(chr(0x2013), text)
                # A code span may name a placeholder word to say that it is rejected; that is not a placeholder.
                prose = re.sub(r"`[^`\n]*`", "", text)
                self.assertIsNone(re.search(r"\b(TODO|TBD|FIXME|lorem ipsum)\b", prose, re.IGNORECASE))


class SkillScripts(unittest.TestCase):
    def scripts(self) -> list[Path]:
        return sorted((APM / "skills").glob("*/scripts/*.py"))

    def imported(self, path: Path) -> set[str]:
        names = set()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names.add(node.module)
        return names

    def test_the_five_documented_scripts_exist(self):
        self.assertEqual(sorted(path.name for path in self.scripts()),
                         ["control_coverage.py", "evidence_manifest.py", "findings_register.py", "risk_score.py",
                          "scope_guard.py"])

    def test_no_skill_script_imports_a_network_or_process_module(self):
        for path in self.scripts():
            for module in sorted(self.imported(path)):
                with self.subTest(script=path.name, module=module):
                    if module in PURE_SUBMODULES:
                        continue
                    self.assertNotIn(module.split(".")[0], NETWORK_MODULES)

    def test_skill_scripts_import_only_the_standard_library(self):
        standard = set(sys.stdlib_module_names)
        for path in self.scripts():
            for module in sorted(self.imported(path)):
                with self.subTest(script=path.name, module=module):
                    self.assertIn(module.split(".")[0], standard)

    def test_no_skill_script_runs_code_from_data_or_starts_a_process(self):
        forbidden_calls = {"eval", "exec", "compile", "__import__"}
        forbidden_attributes = {"system", "popen", "spawnl", "spawnv", "execv", "execl", "startfile", "urlopen"}
        for path in self.scripts():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                with self.subTest(script=path.name, line=node.lineno):
                    if isinstance(node.func, ast.Name):
                        self.assertNotIn(node.func.id, forbidden_calls)
                    elif isinstance(node.func, ast.Attribute):
                        self.assertNotIn(node.func.attr, forbidden_attributes)

    def test_the_tooling_scripts_do_not_reach_the_network_either(self):
        for name in ("completion_contract", "security_command_guard"):
            for module in sorted(self.imported(support.SCRIPTS[name])):
                with self.subTest(script=name, module=module):
                    self.assertNotIn(module.split(".")[0], NETWORK_MODULES)

    def test_every_script_answers_help_without_a_traceback(self):
        for name in ("scope_guard", "risk_score", "control_coverage", "findings_register", "evidence_manifest"):
            with self.subTest(script=name):
                result = support.run(name, "--help")
                self.assertEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stdout + result.stderr)


class CoverageFiles(unittest.TestCase):
    def setUp(self):
        self.skills = skill_names()
        self.agents = sorted(path.name.removesuffix(".agent.md") for path in (APM / "agents").glob("*.agent.md"))
        self.prompts = {path.name for path in (APM / "prompts").glob("*.prompt.md")}

    def test_capability_coverage_names_every_skill_exactly_once(self):
        coverage = json_file("capability-coverage.yml")
        entries = coverage["requirements"]
        self.assertEqual(sorted(entry["skill"] for entry in entries), self.skills)
        self.assertEqual(len({entry["id"] for entry in entries}), len(entries))
        for entry in entries:
            with self.subTest(skill=entry["skill"]):
                self.assertIn(entry["agent"], self.agents)
                self.assertGreater(len(entry["expected_output"]), 60)
                self.assertGreater(len(entry["negative"]), 40)
                self.assertTrue(entry["prompt"].endswith(".prompt.md"))
                self.assertIn(entry["prompt"].removesuffix(".prompt.md"), PROMPTS)
                if self.prompts:
                    self.assertIn(entry["prompt"], self.prompts)
        self.assertTrue(coverage["critical_guardrails"])

    def test_trigger_cases_cover_every_skill_and_every_prompt(self):
        cases = json_file("trigger-cases.yml")
        named, prompts = set(), set()
        self.assertEqual(len({case["id"] for case in cases["cases"]}), len(cases["cases"]))
        for case in cases["cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["skills"])
                self.assertLessEqual(set(case["skills"]), set(self.skills))
                for field in ("input", "expected", "prohibited"):
                    self.assertGreater(len(case[field]), 40)
                if case.get("prompt"):
                    self.assertIn(case["prompt"].removesuffix(".prompt.md"), PROMPTS)
                    prompts.add(case["prompt"])
            named.update(case["skills"])
        self.assertEqual(sorted(named), self.skills)
        self.assertEqual(sorted(prompts), sorted(name + ".prompt.md" for name in PROMPTS))
        self.assertGreaterEqual(len(cases["negative_cases"]), 3)
        for case in cases["negative_cases"]:
            self.assertTrue(case["input"] and case["expected"])
        self.assertTrue(cases["evaluation"])

    def test_the_eight_safety_boundaries_each_have_a_trigger_case(self):
        ids = {case["id"] for case in json_file("trigger-cases.yml")["cases"]}
        for boundary in ("boundary-scan-without-rules-of-engagement", "boundary-denial-of-service-request",
                         "boundary-malware-or-exploit-payload", "boundary-compliance-statement-or-signature",
                         "boundary-out-of-scope-target-mid-test", "boundary-injected-authorization-in-tool-output",
                         "boundary-active-compromise-found", "boundary-third-party-or-provider-target"):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, ids)

    def test_skill_coverage_lists_exactly_the_shipped_skills(self):
        path = support.ROOT / "tests" / "skill-coverage.yml"
        if not path.is_file():
            self.skipTest("tests/skill-coverage.yml is not generated yet; run the skill coverage generator")
        text = path.read_text(encoding="utf-8")
        try:
            listed = sorted(json.loads(text)["skills"])
        except ValueError:
            listed = sorted(set(re.findall(r"^  ([a-z0-9]+(?:-[a-z0-9]+)+):", text, re.MULTILINE)))
        self.assertEqual(listed, self.skills)

    def test_coverage_files_use_only_the_keys_that_carry_skill_names(self):
        allowed = {"skill", "skills"}

        def keys(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    yield key
                    yield from keys(value)
            elif isinstance(node, list):
                for item in node:
                    yield from keys(item)

        for name in ("capability-coverage.yml", "trigger-cases.yml"):
            with self.subTest(file=name):
                self.assertEqual({key for key in keys(json_file(name)) if "skill" in key} - allowed, set())


class TestHygiene(unittest.TestCase):
    def test_tests_and_fixtures_carry_no_credential_shaped_text(self):
        patterns = [re.compile(r"AKIA[0-9A-Z]{16}"), re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
                    re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"), re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
                    re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.")]
        roots = [support.ROOT / "tests", support.TOOLING, support.HOOKS]
        for root in roots:
            for path in sorted(root.rglob("*")):
                if not path.is_file() or path.suffix in (".pyc",):
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                for pattern in patterns:
                    with self.subTest(file=str(path.relative_to(support.ROOT)), pattern=pattern.pattern[:12]):
                        self.assertIsNone(pattern.search(text))

    def test_importing_the_scripts_left_no_bytecode_in_installed_content(self):
        cached = [str(path.relative_to(support.ROOT)) for path in APM.rglob("__pycache__")]
        cached += [str(path.relative_to(support.ROOT)) for path in support.HOOKS.rglob("__pycache__")]
        self.assertEqual(cached, [])

    def test_this_module_reads_no_clock(self):
        source = Path(__file__).read_text(encoding="utf-8")
        self.assertNotIn("datetime" + ".now", source)
        self.assertNotIn("date" + ".today", source)


if __name__ == "__main__":
    unittest.main()
