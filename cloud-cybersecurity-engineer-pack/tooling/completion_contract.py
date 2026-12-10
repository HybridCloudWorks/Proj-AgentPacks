#!/usr/bin/env python3
"""Check a Cloud Cybersecurity Engineer completion report against the pack's report contract.

The report is a JSON object: a `status` plus the fields the contract lists. The checker reads the report only.
It never runs or trusts the commands the report lists, never contacts a system, and a conforming report says
the report is well formed, not that the work it describes is true.

  python tooling/completion_contract.py --report completion.json
  python tooling/completion_contract.py --report report.md        (reads the last fenced json block with a status)
  python tooling/completion_contract.py --report - < completion.json

The allowed values come from tests/report-contract.yml beside this folder (JSON content). When that file is not
there, for example after the tooling was copied elsewhere, the built-in copy below is used; pass --contract to
name another file.

Exit 0 when the report conforms, 1 when it does not, 2 for a usage error or unreadable input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

EXIT_OK, EXIT_INVALID, EXIT_USAGE = 0, 1, 2
MAX_BYTES = 1024 * 1024
DEFAULT_CONTRACT_FILE = Path(__file__).resolve().parent.parent / "tests" / "report-contract.yml"

# Built-in copy of the contract values. A unit test keeps it equal to tests/report-contract.yml.
BUILTIN_CONTRACT: dict[str, Any] = {
    "required_fields": ["outcome", "engagement_scope", "acceptance_criteria", "deliverables", "findings_summary",
                        "control_conclusions", "risk_decisions", "actions_on_systems", "data_handling", "checks",
                        "independent_review", "assumptions", "unverified", "remaining_risks", "rollback",
                        "followups"],
    "statuses": ["COMPLETE_VERIFIED", "ASSESSMENT_READY_FOR_REVIEW", "PREPARED_NOT_VERIFIED", "ANALYSIS_ONLY",
                 "CHANGES_REQUIRED", "BLOCKED_ON_HUMAN_DECISION"],
    "criterion_statuses": ["passed", "failed", "unverified"],
    "risk_decision_statuses": ["Proposed", "Accepted", "Mitigated", "Transferred", "Avoided"],
    "engagement_scope_fields": ["targets", "exclusions", "window", "authorization_reference"],
    "check_fields": ["command", "target", "exit_code", "status", "evidence"],
    "actions_on_systems_fields": ["target", "action", "approval", "time", "cleanup"],
    "fallback": "The security work is prepared, but completion is not verified.",
    "finding_fields": ["id", "severity", "title", "asset", "location", "category", "evidence", "evidence_level",
                       "impact", "likelihood", "control_references", "recommendation", "owner", "blocking"],
    "severity": ["Critical", "High", "Medium", "Low", "Informational"],
    "categories": ["identity", "network", "infrastructure", "application", "data", "supply-chain", "detection",
                   "response", "governance", "ai"],
    "evidence_levels": ["stated", "documented", "static", "configuration", "tested", "observed-over-time"],
    "control_conclusions": ["Satisfied", "Other Than Satisfied", "Not Assessed", "Not Applicable"],
}
LIST_FIELDS = ("deliverables", "assumptions", "unverified", "remaining_risks", "followups")
TEXT_FIELDS = ("outcome", "data_handling", "independent_review", "rollback")

# Wording that states a compliance or certification result. The pack prepares evidence and conclusions; a
# qualified human states compliance and signs. The check is a heuristic over the report text: it reads a fixed
# set of phrasings, so a claim worded another way is not caught, and a human still reads the report.
_SUBJECT = r"(?:(?!not\b|never\b|non\b|no\b)[\w./&()-]+\s+){0,5}"
COMPLIANCE_CLAIMS = (
    ("states that something is compliant or certified",
     re.compile(r"(?i)\b(?:is|are|was|were|be|been|being|remains?|stays?|became|becomes|now)\s+" + _SUBJECT
                + r"(?:compliant|certified|accredited)\b")),
    ("states that something is in compliance",
     re.compile(r"(?i)\b(?:is|are|was|were|remains?|stays?|now)\s+(?:now\s+|fully\s+|currently\s+)?in\s+"
                r"(?:full\s+)?compliance\b")),
    ("states that an audit, assessment or certification was passed",
     re.compile(r"(?i)\b(?:passed|passes|has\s+passed|have\s+passed)\s+" + _SUBJECT
                + r"(?:audit|audits|assessment|certification|attestation|examination)\b")),
    ("states that compliance or certification was achieved",
     re.compile(r"(?i)\b(?:achieved|achieves|attained|obtained|earned|maintains?)\s+" + _SUBJECT
                + r"(?:compliance|certification|accreditation)\b")),
    ("certifies or attests on behalf of the organization",
     re.compile(r"(?i)\b(?:we|i|the\s+(?:agent|assistant|pack))\s+(?:hereby\s+)?(?:certify|certifies|attest|attests)"
                r"\b")),
)
# Words earlier in the same sentence that turn a matched phrase into a denial, a condition, a question or a
# report of what someone asked for. A fixed list: a denial worded another way is still reported as a claim.
_NOT_A_CLAIM = re.compile(
    r"(?i)\b(?:not|never|no|nor|neither|cannot|can't|won't|doesn't|don't|isn't|without|whether|if|unless|until"
    r"|before|declined?|refused?|refuses|asked|asks|request(?:ed|s)?|claim(?:ed|s)?|decides?|determines?"
    r"|would|could|should|may|might|must|to\s+be)\b")


class InputError(Exception):
    """The report or the contract cannot be read at all."""


def load_contract(path: Path | None = None) -> dict[str, Any]:
    """Return the contract values: the named file, else tests/report-contract.yml, else the built-in copy."""
    source = path if path is not None else DEFAULT_CONTRACT_FILE
    if path is None and not source.is_file():
        return dict(BUILTIN_CONTRACT)
    try:
        loaded = json.loads(source.read_text(encoding="utf-8-sig"))
    except OSError as exc:
        raise InputError(f"cannot read the contract file: {exc.strerror or exc}") from exc
    except ValueError as exc:
        raise InputError("the contract file is not JSON") from exc
    if not isinstance(loaded, dict):
        raise InputError("the contract file does not hold a JSON object")
    contract = dict(BUILTIN_CONTRACT)
    for key, default in BUILTIN_CONTRACT.items():
        value = loaded.get(key, default)
        if type(value) is not type(default) or (isinstance(value, list) and not all(isinstance(v, str) for v in value)):
            raise InputError(f"the contract file has an unusable value for {key}")
        contract[key] = value
    return contract


def _filled(value: object) -> bool:
    """True for a non-empty string, list or object; a number or a boolean also counts as a value."""
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, dict)):
        return bool(value)
    return value is not None


def _entries(report: dict[str, Any], key: str, problems: list[str]) -> list[dict[str, Any]]:
    """Return the object entries of a list field, recording a problem for a non-list or a non-object entry."""
    value = report.get(key)
    if not isinstance(value, list):
        if key in report:
            problems.append(f"{key} is not a list")
        return []
    if not all(isinstance(entry, dict) for entry in value):
        problems.append(f"{key} has an entry that is not an object")
    return [entry for entry in value if isinstance(entry, dict)]


def _strings(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for key in sorted(value, key=str) for text in _strings(value[key])]
    if isinstance(value, list):
        return [text for item in value for text in _strings(item)]
    return []


def compliance_claims(report: object) -> list[str]:
    """Return one problem per kind of compliance or certification claim found in the report's text."""
    found: list[str] = []
    for text in _strings(report):
        for label, pattern in COMPLIANCE_CLAIMS:
            for match in pattern.finditer(text):
                start = max(text.rfind(mark, 0, match.start()) for mark in (". ", "! ", "? ", "; ", "\n", ": ")) + 1
                if _NOT_A_CLAIM.search(text[start:match.start()]):
                    continue
                problem = (f"the report {label}; report control conclusions, evidence and its level, and name "
                           "the human who accepts or signs")
                if problem not in found:
                    found.append(problem)
                break
    return found


def _scope_problems(report: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    scope = report.get("engagement_scope")
    if "engagement_scope" not in report:
        return []
    if not isinstance(scope, dict):
        return ["engagement_scope is not an object"]
    return [f"engagement_scope lacks {field}" for field in contract["engagement_scope_fields"] if field not in scope]


def _criterion_problems(criterion: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    status = criterion.get("status")
    if not _filled(criterion.get("id")) or status not in contract["criterion_statuses"] \
            or not _filled(criterion.get("evidence")):
        problems.append("criterion needs an id, a status of passed, failed or unverified, and evidence")
    level = criterion.get("evidence_level")
    if level is None and status in ("passed", "failed"):
        problems.append("a passed or failed criterion needs an evidence level")
    elif level is not None and level not in contract["evidence_levels"]:
        problems.append("criterion evidence_level is not one of the contract evidence levels")
    return problems


def _check_problems(check: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    if any(field not in check for field in contract["check_fields"]):
        return ["check needs command, target, exit_code, status and evidence"]
    if check["status"] not in contract["criterion_statuses"]:
        return ["check status is not passed, failed or unverified"]
    succeeded = type(check["exit_code"]) is int and check["exit_code"] == 0
    if check["status"] == "passed" and not (succeeded and _filled(check["command"]) and _filled(check["target"])
                                            and _filled(check["evidence"])):
        return ["a passed check needs exit code 0, a command, a target and evidence"]
    return []


def finding_problems(finding: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    """Problems with one finding in the contract's finding format."""
    problems: list[str] = []
    missing = [field for field in contract["finding_fields"] if field not in finding]
    if missing:
        problems.append("finding lacks " + ", ".join(missing))
    for field, allowed, label in (("severity", contract["severity"], "severities"),
                                  ("category", contract["categories"], "categories"),
                                  ("evidence_level", contract["evidence_levels"], "evidence levels")):
        if field in finding and finding[field] not in allowed:
            problems.append(f"finding {field} is not one of the contract {label}")
    if "blocking" in finding and not isinstance(finding["blocking"], bool):
        problems.append("finding blocking is not true or false")
    return problems


def _count_problems(counts: object, contract: dict[str, Any]) -> list[str]:
    if not isinstance(counts, dict):
        return ["findings_summary needs counts by severity (counts_by_severity)"]
    problems: list[str] = []
    for name, count in counts.items():
        if name not in contract["severity"]:
            problems.append("findings_summary counts use a severity that is not in the contract")
        elif type(count) is not int or count < 0:
            problems.append("findings_summary counts must be whole numbers, zero or more")
    return problems


def _summary_problems(summary: object, contract: dict[str, Any]) -> tuple[list[str], object]:
    """Check findings_summary. Returns (problems, the findings nested in it or None)."""
    if not isinstance(summary, dict):
        return ["findings_summary is not an object with counts by severity and the register location"], None
    problems = _count_problems(summary.get("counts_by_severity", summary.get("counts")), contract)
    location = summary.get("register_location", summary.get("register"))
    if not isinstance(location, str) or not location.strip():
        problems.append("findings_summary needs the register location (register_location)")
    return problems, summary.get("findings")


def _findings_problems(report: dict[str, Any], contract: dict[str, Any]) -> tuple[list[str], list[dict[str, Any]]]:
    """Check findings_summary and any findings the report carries. Returns (problems, findings)."""
    problems: list[str] = []
    nested: object = None
    if "findings_summary" in report:
        problems, nested = _summary_problems(report.get("findings_summary"), contract)
    findings: list[dict[str, Any]] = []
    for label, value in (("findings", report.get("findings")), ("findings_summary.findings", nested)):
        if value is None:
            continue
        if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
            problems.append(f"{label} is not a list of finding objects")
            continue
        findings += value
    for finding in findings:
        problems.extend(finding_problems(finding, contract))
    return problems, findings


def _control_problems(control: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    conclusion = control.get("conclusion")
    if not (_filled(control.get("control")) or _filled(control.get("control_id"))):
        problems.append("control conclusion needs a control id")
    if conclusion not in contract["control_conclusions"]:
        problems.append("control conclusion is not Satisfied, Other Than Satisfied, Not Assessed or Not Applicable")
    level = control.get("evidence_level")
    if level is not None and level not in contract["evidence_levels"]:
        problems.append("control evidence_level is not one of the contract evidence levels")
    lowest = contract["evidence_levels"][0]
    if conclusion == "Satisfied" and (not _filled(control.get("evidence")) or level is None or level == lowest):
        problems.append(f"a Satisfied control needs evidence and an evidence level above {lowest}")
    if conclusion == "Not Applicable" and not _filled(control.get("reason")):
        problems.append("a Not Applicable control needs a reason")
    return problems


def _risk_problems(decision: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    problems: list[str] = []
    status = decision.get("status")
    if not _filled(decision.get("id")) or status not in contract["risk_decision_statuses"]:
        problems.append("risk decision needs an id and a status of " + ", ".join(contract["risk_decision_statuses"]))
    if not _filled(decision.get("owner")):
        problems.append("risk decision needs an owner")
    if status == "Accepted" and not _filled(decision.get("expiry")):
        problems.append("an Accepted risk needs an expiry")
    return problems


def _all_passed(entries: list[dict[str, Any]]) -> bool:
    return bool(entries) and all(entry.get("status") == "passed" for entry in entries)


def _any_failed(entries: list[dict[str, Any]]) -> bool:
    return any(entry.get("status") == "failed" for entry in entries)


def _complete_verified_problems(report: dict[str, Any], criteria: list[dict[str, Any]],
                                checks: list[dict[str, Any]]) -> list[str]:
    problems: list[str] = []
    if not _all_passed(criteria):
        problems.append("COMPLETE_VERIFIED needs at least one criterion and every criterion passed")
    if not _all_passed(checks):
        problems.append("COMPLETE_VERIFIED needs at least one check and every check passed")
    if report.get("unverified"):
        problems.append("COMPLETE_VERIFIED cannot have unverified items")
    return problems


def _ready_for_review_problems(criteria: list[dict[str, Any]], checks: list[dict[str, Any]]) -> list[str]:
    problems: list[str] = []
    if not criteria:
        problems.append("ASSESSMENT_READY_FOR_REVIEW needs acceptance criteria")
    if _any_failed(checks):
        problems.append("ASSESSMENT_READY_FOR_REVIEW cannot have a failed check")
    return problems


def _status_problems(status: object, report: dict[str, Any], criteria: list[dict[str, Any]],
                     checks: list[dict[str, Any]], actions: list[dict[str, Any]], contract: dict[str, Any]) -> list[str]:
    if status == "COMPLETE_VERIFIED":
        return _complete_verified_problems(report, criteria, checks)
    if status == "ASSESSMENT_READY_FOR_REVIEW":
        return _ready_for_review_problems(criteria, checks)
    if status == "PREPARED_NOT_VERIFIED":
        if contract["fallback"] not in str(report.get("outcome", "")):
            return ["PREPARED_NOT_VERIFIED outcome must contain the fallback sentence"]
    elif status == "ANALYSIS_ONLY" and actions:
        return ["ANALYSIS_ONLY cannot list actions on systems"]
    return []


def _field_problems(report: dict[str, Any], status: object, contract: dict[str, Any]) -> list[str]:
    """Missing fields, an unknown status, and fields of the wrong shape."""
    problems = [f"field missing: {key}" for key in contract["required_fields"] if key not in report]
    if status not in contract["statuses"]:
        problems.append("status is not one of the contract statuses")
    for key in TEXT_FIELDS:
        if key in report and not _filled(report[key]):
            problems.append(f"{key} is empty")
    for key in LIST_FIELDS:
        if key in report and not isinstance(report[key], list):
            problems.append(f"{key} is not a list")
    return problems


def _action_problems(action: dict[str, Any], contract: dict[str, Any]) -> list[str]:
    if not all(_filled(action.get(field)) for field in contract["actions_on_systems_fields"]):
        return ["action on a system needs target, action, approval, time and cleanup"]
    return []


def _checked_entries(report: dict[str, Any], key: str, check: Any, contract: dict[str, Any],
                     problems: list[str]) -> list[dict[str, Any]]:
    """Read the list at `key` and add what `check` finds in each entry. Returns the entries."""
    entries = _entries(report, key, problems)
    for entry in entries:
        problems.extend(check(entry, contract))
    return entries


def validate_completion(report: Any, contract: dict[str, Any] | None = None) -> list[str]:
    """Return the list of contract problems; an empty list means the report conforms."""
    contract = contract if contract is not None else BUILTIN_CONTRACT
    if not isinstance(report, dict):
        return ["the report is not a JSON object"]
    status = report.get("status")
    problems = _field_problems(report, status, contract)

    problems.extend(_scope_problems(report, contract))
    criteria = _checked_entries(report, "acceptance_criteria", _criterion_problems, contract, problems)
    checks = _checked_entries(report, "checks", _check_problems, contract, problems)
    found, _ = _findings_problems(report, contract)
    problems.extend(found)
    _checked_entries(report, "control_conclusions", _control_problems, contract, problems)
    _checked_entries(report, "risk_decisions", _risk_problems, contract, problems)
    actions = _checked_entries(report, "actions_on_systems", _action_problems, contract, problems)

    problems.extend(_status_problems(status, report, criteria, checks, actions, contract))
    problems.extend(compliance_claims(report))
    return list(dict.fromkeys(problems))


def parse_report(text: str) -> Any:
    """Parse the report: plain JSON, or the last fenced json block in a Markdown file that holds a status."""
    try:
        return json.loads(text)
    except ValueError:
        pass
    candidates = []
    for block in re.findall(r"```json[^\n]*\n(.*?)```", text, re.DOTALL | re.IGNORECASE):
        try:
            loaded = json.loads(block)
        except ValueError:
            continue
        if isinstance(loaded, dict) and "status" in loaded:
            candidates.append(loaded)
    if not candidates:
        raise InputError("the report is not JSON and holds no fenced json block with a status")
    return candidates[-1]


def read_report(source: str) -> Any:
    try:
        if source == "-":
            data = sys.stdin.buffer.read(MAX_BYTES + 1)
        else:
            with open(source, "rb") as handle:
                data = handle.read(MAX_BYTES + 1)
    except OSError as exc:
        raise InputError(f"cannot read the report: {exc.strerror or exc}") from exc
    if len(data) > MAX_BYTES:
        raise InputError("the report is larger than 1 MiB")
    try:
        return parse_report(data.decode("utf-8-sig"))
    except UnicodeDecodeError as exc:
        raise InputError("the report is not UTF-8 text") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="completion_contract.py",
        description="Check a completion report (JSON) against the pack's report contract: required fields, "
                    "status, criteria, checks, findings, control conclusions, risk decisions and actions on "
                    "systems. Reads one local file or standard input; runs nothing and contacts nothing.",
        epilog="Exit 0: the report conforms. Exit 1: it does not. Exit 2: usage error or unreadable input.")
    parser.add_argument("--report", required=True, help="path to the report (JSON or Markdown), or - for standard input")
    parser.add_argument("--contract", type=Path, help="contract file to check against (default: tests/report-contract.yml)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        contract = load_contract(args.contract)
        report = read_report(args.report)
    except InputError as exc:
        print(json.dumps({"conforms": False, "problems": [str(exc)]}))
        return EXIT_USAGE
    problems = validate_completion(report, contract)
    print(json.dumps({"conforms": not problems, "problems": problems}, indent=2))
    return EXIT_INVALID if problems else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
