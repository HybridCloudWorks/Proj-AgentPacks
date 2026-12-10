#!/usr/bin/env python3
"""Validate and summarize a security findings register (findings.json).

The register is a JSON document: either a list of findings, or an object with
a "findings" list and optional "engagement", "as_of" (YYYY-MM-DD) and
"sla_days" (severity to days) keys.

Subcommands:
  validate  check required fields, allowed values, unique ids, dates, CVSS
            records and obvious secret patterns in text fields.
  summary   run the same checks, compute a due date per finding from a
            severity-to-days table, and print counts by severity, category
            and status plus the overdue items.

A register with no findings is a problem unless --allow-empty is given, so
that an empty file is never mistaken for a clean result.

This script reads one local file and prints text or JSON. It never contacts
a network, a scanner or a target system. The secret check is a heuristic: a
clean result does not prove the register is free of sensitive data. It reads
every string in the register, including register-level keys. A value that
matches a secret pattern is never printed: a redaction marker takes its
place. Long values are cut and control characters are escaped.

A risk-accepted finding whose acceptance has expired, or whose
'acceptance_expires' date is missing or malformed, is not settled: it counts
as a blocking finding when it is one, and it can be overdue.

A register larger than 20 MiB is refused as unreadable input.

Exit codes: 0 valid, 1 problems found, 2 usage error or unreadable input.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import sys
from typing import Any

REQUIRED_FIELDS = (
    "id",
    "severity",
    "title",
    "asset",
    "location",
    "category",
    "evidence",
    "evidence_level",
    "impact",
    "likelihood",
    "control_references",
    "recommendation",
    "owner",
    "blocking",
)

SEVERITIES = ("Critical", "High", "Medium", "Low", "Informational")

CATEGORIES = (
    "identity",
    "network",
    "infrastructure",
    "application",
    "data",
    "supply-chain",
    "detection",
    "response",
    "governance",
    "ai",
)

EVIDENCE_LEVELS = (
    "stated",
    "documented",
    "static",
    "configuration",
    "tested",
    "observed-over-time",
)

STATUSES = (
    "open",
    "in-remediation",
    "fixed-pending-retest",
    "closed",
    "risk-accepted",
    "false-positive",
)

# A finding in one of these states no longer counts as overdue. A risk acceptance
# settles a finding only until its 'acceptance_expires' date, and only when it has one.
SETTLED_STATUSES = ("closed", "risk-accepted", "false-positive")

# Printed in place of any value that matches a secret pattern.
REDACTED = "[REDACTED: looks like a secret]"
# Longest value echoed in a message or a text summary line.
MAX_ECHO = 80
# Largest number of days an SLA entry may hold; larger values are input mistakes.
MAX_SLA_DAYS = 3650
# Largest register read. A larger file is unreadable input (exit 2), the same limit control_coverage.py applies.
MAX_INPUT_BYTES = 20 * 1024 * 1024

# EXAMPLE DEFAULT ONLY. This table is not a policy and not a recommendation.
# It is used only when neither the register ("sla_days") nor --sla supplies
# one, and the output says so. Replace it with the organization's own SLA.
EXAMPLE_DEFAULT_SLA_DAYS = {
    "Critical": 7,
    "High": 30,
    "Medium": 90,
    "Low": 180,
}

SECRET_PATTERNS = (
    ("private key header", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("AWS access key id shape", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("Google API key shape", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    (
        "GitHub token shape",
        re.compile(r"\b(?:gh[pousr]_[0-9A-Za-z]{36,}|github_pat_[0-9A-Za-z_]{40,})"),
    ),
    ("Slack token shape", re.compile(r"\bxox[abprs]-[0-9A-Za-z\-]{10,}")),
    (
        "JSON Web Token shape",
        # The header and the payload are bounded: an unbounded run makes the search quadratic on a long value
        # that never reaches a dot. A header or payload longer than the bound is not matched by this pattern.
        re.compile(r"\beyJ[0-9A-Za-z_\-]{8,1024}\.eyJ[0-9A-Za-z_\-]{8,8192}\.[0-9A-Za-z_\-]{8,}"),
    ),
    (
        "storage account key assignment",
        re.compile(r"AccountKey=[0-9A-Za-z+/=]{40,}"),
    ),
    (
        "shared access signature",
        re.compile(r"[?&]sig=[0-9A-Za-z%+/=]{30,}"),
    ),
    (
        "password or secret assignment",
        # The name may sit inside a longer one (DB_PASSWORD, access_token, AWS_SECRET_ACCESS_KEY) and may
        # be closed by a quote before the "=" or ":" ({"password": "..."}).
        # A value is skipped only when the whole of it is a placeholder: xxxx, ****, "redacted",
        # or text closed in <...> or [...]. A value that merely starts like one is reported.
        # An unquoted value is also skipped when it reads as prose: a word of lower-case letters followed
        # by two more such words ("token: validation is missing"). Anything else is reported.
        re.compile(
            r"(?<![A-Za-z0-9])"
            r"(?i:password|passwd|pwd|secret(?:[_-]?access)?(?:[_-]?key)?|api[_-]?key|access[_-]?key|token)"
            r"[\"']?\s*[=:]\s*[\"']?"
            r"(?!(?i:[x*]{3,}|redacted)[.,;:)]*(?:[\s\"'<>\[\]]|$))"
            r"(?!(?<![\"'])[a-z]+\s+[a-z]+\s+[a-z]+(?![^\s.,;:!?)]))"
            r"(?:[<\[](?![^\s<>\[\]\"']*[>\]]))?[^\s\"'<>\[\]]{8,}"
        ),
    ),
    (
        "bearer credential",
        re.compile(r"(?i)\bbearer\s+[0-9A-Za-z_\-\.=]{20,}"),
    ),
)

TEXT_FIELDS = (
    "title",
    "asset",
    "location",
    "evidence",
    "impact",
    "likelihood",
    "recommendation",
    "owner",
)


class InputError(Exception):
    """The register could not be read or is not usable JSON."""


def _unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Build a JSON object, refusing a key that appears twice: the later value would silently replace the first."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key '{show(key)}' in a JSON object")
        result[key] = value
    return result


def parse_date(value: Any) -> _dt.date | None:
    if not isinstance(value, str):
        return None
    try:
        return _dt.date.fromisoformat(value)
    except ValueError:
        return None


def load_register(path: str) -> tuple[list[Any], dict[str, Any]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_INPUT_BYTES + 1)
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror or exc}") from exc
    if len(raw) > MAX_INPUT_BYTES:
        raise InputError(f"{path} is larger than {MAX_INPUT_BYTES} bytes")
    try:
        document = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    except RecursionError:
        raise InputError(f"{path} is not valid UTF-8 JSON: it is nested too deeply") from None
    except ValueError as exc:  # malformed JSON, bytes that are not UTF-8, or a duplicate key
        raise InputError(f"{path} is not valid UTF-8 JSON: {exc}") from exc
    if isinstance(document, list):
        return document, {}
    if isinstance(document, dict) and isinstance(document.get("findings"), list):
        meta = {key: value for key, value in document.items() if key != "findings"}
        return document["findings"], meta
    raise InputError(
        f"{path} must be a JSON list of findings or an object with a 'findings' list"
    )


def parse_sla_argument(text: str) -> dict[str, int]:
    table: dict[str, int] = {}
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        name, sep, days = part.partition("=")
        name = name.strip()
        if not sep or name not in SEVERITIES:
            raise ValueError(
                f"--sla entry '{show(part)}' must look like Severity=days with a severity in "
                + ", ".join(SEVERITIES)
            )
        try:
            number = int(days.strip())
        except ValueError as exc:
            raise ValueError(f"--sla entry '{show(part)}' needs a whole number of days") from exc
        if number < 0:
            raise ValueError(f"--sla entry '{show(part)}' cannot be negative")
        if number > MAX_SLA_DAYS:
            raise ValueError(f"--sla entry '{show(part)}' cannot be more than {MAX_SLA_DAYS} days")
        table[name] = number
    if not table:
        raise ValueError("--sla is empty")
    return table


def check_sla_table(raw: Any, problems: list[str]) -> dict[str, int] | None:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        problems.append("register: 'sla_days' must be an object of severity to days")
        return None
    table: dict[str, int] = {}
    for name in sorted(raw):
        days = raw[name]
        if name not in SEVERITIES:
            problems.append(f"register: 'sla_days' has unknown severity '{show(name)}'")
        elif isinstance(days, bool) or not isinstance(days, int) or not 0 <= days <= MAX_SLA_DAYS:
            problems.append(
                f"register: 'sla_days.{name}' must be a whole number of days from 0 to {MAX_SLA_DAYS}"
            )
        else:
            table[name] = days
    return table


def is_blank(value: Any) -> bool:
    return not isinstance(value, str) or not value.strip()


def iter_strings(value: Any):
    """Yield every string in the value, each key before its value. It keeps its own stack, so nesting that the
    JSON loader accepts cannot exhaust the call stack here."""
    stack = [value]
    while stack:
        item = stack.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, list):
            stack.extend(reversed(item))
        elif isinstance(item, dict):
            for key in sorted(item, reverse=True):
                stack.append(item[key])
                stack.append(key)


def looks_secret(value: Any) -> bool:
    """True when any string inside the value, a key included, matches a secret pattern."""
    return any(pattern.search(text) for text in iter_strings(value) for _name, pattern in SECRET_PATTERNS)


def redact(value: Any) -> Any:
    """Return the value unchanged, or the redaction marker when it looks like a secret."""
    return REDACTED if looks_secret(value) else value


def show(value: Any) -> str:
    """Return a value in a form that is safe to print on one line: never a value that matches a secret
    pattern, control characters escaped, and no more than MAX_ECHO characters."""
    if looks_secret(value):
        return REDACTED
    text = "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in str(value))
    return text if len(text) <= MAX_ECHO else text[:MAX_ECHO] + "..."


def scan_for_secrets(label: str, finding: dict[str, Any], problems: list[str]) -> None:
    for field in sorted(finding):
        hits: list[str] = []
        for text in iter_strings({field: finding[field]}):
            for name, pattern in SECRET_PATTERNS:
                if pattern.search(text) and name not in hits:
                    hits.append(name)
        for name in hits:
            problems.append(
                f"{label}: field '{show(field)}' looks like it contains a secret ({name}); "
                "give the location and type instead of the value"
            )


def check_cvss(label: str, cvss: Any, problems: list[str]) -> None:
    if not isinstance(cvss, dict):
        problems.append(f"{label}: 'cvss' must be an object with 'version' and 'vector'")
        return
    version = cvss.get("version")
    vector = cvss.get("vector")
    if is_blank(version):
        problems.append(f"{label}: 'cvss.version' is required when a CVSS record is present")
    if is_blank(vector):
        problems.append(f"{label}: 'cvss.vector' is required when a CVSS record is present")
    elif not is_blank(version) and not str(version).startswith("2"):
        if not vector.startswith(f"CVSS:{version}/"):
            problems.append(
                f"{label}: 'cvss.vector' should start with 'CVSS:{show(version)}/' to match its version"
            )
    score = cvss.get("score")
    if score is not None:
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 10:
            problems.append(f"{label}: 'cvss.score' must be a number from 0 to 10")


def _has_id(raw_id: Any) -> bool:
    return isinstance(raw_id, str) and bool(raw_id.strip())


def _check_presence(label: str, finding: dict[str, Any], problems: list[str]) -> None:
    for field in REQUIRED_FIELDS:
        if field not in finding:
            problems.append(f"{label}: missing required field '{field}'")
    for field in TEXT_FIELDS + ("id",):
        if field in finding and is_blank(finding[field]):
            problems.append(f"{label}: field '{field}' must be a non-empty string")


def _check_allowed_values(label: str, finding: dict[str, Any], problems: list[str]) -> None:
    for field, allowed in (
        ("severity", SEVERITIES),
        ("category", CATEGORIES),
        ("evidence_level", EVIDENCE_LEVELS),
        ("status", STATUSES),
    ):
        if field in finding and finding[field] not in allowed:
            problems.append(
                f"{label}: {field} '{show(finding[field])}' is not one of " + ", ".join(allowed)
            )


def _check_shapes(label: str, finding: dict[str, Any], problems: list[str]) -> None:
    if "control_references" in finding:
        refs = finding["control_references"]
        if not isinstance(refs, list) or any(is_blank(item) for item in refs):
            problems.append(f"{label}: 'control_references' must be a list of non-empty strings")
    if "blocking" in finding and not isinstance(finding["blocking"], bool):
        problems.append(f"{label}: 'blocking' must be true or false")
    for field in ("identified", "due", "closed_on", "acceptance_expires"):
        if field in finding and parse_date(finding[field]) is None:
            problems.append(f"{label}: '{field}' must be a date in YYYY-MM-DD form")


def _check_finding(index: int, finding: dict[str, Any], seen: dict[str, int], problems: list[str]) -> None:
    """Record every problem of one finding, in the order the checks are documented."""
    raw_id = finding.get("id")
    label = f"finding #{index} ({show(raw_id)})" if _has_id(raw_id) else f"finding #{index}"
    _check_presence(label, finding, problems)
    if _has_id(raw_id):
        if raw_id in seen:
            problems.append(f"{label}: duplicate id, first used by finding #{seen[raw_id]}")
        else:
            seen[raw_id] = index
    _check_allowed_values(label, finding, problems)
    _check_shapes(label, finding, problems)
    if "cvss" in finding:
        check_cvss(label, finding["cvss"], problems)
    if finding.get("status") == "risk-accepted" and "acceptance_expires" not in finding:
        problems.append(f"{label}: a risk-accepted finding needs 'acceptance_expires'")
    scan_for_secrets(label, finding, problems)


def validate_findings(findings: list[Any], meta: dict[str, Any], allow_empty: bool = False) -> list[str]:
    problems: list[str] = []
    seen: dict[str, int] = {}
    if "as_of" in meta and parse_date(meta["as_of"]) is None:
        problems.append("register: 'as_of' must be a date in YYYY-MM-DD form")
    check_sla_table(meta.get("sla_days"), problems)
    scan_for_secrets("register", meta, problems)
    if not findings:
        if not allow_empty:
            problems.append(
                "register: it holds no findings; pass --allow-empty when an empty register is the intended result"
            )
        return problems
    for index, finding in enumerate(findings, start=1):
        if not isinstance(finding, dict):
            problems.append(f"finding #{index}: must be a JSON object")
            continue
        _check_finding(index, finding, seen, problems)
    return problems


def resolve_sla(meta: dict[str, Any], sla_argument: dict[str, int] | None) -> tuple[dict[str, int], str]:
    if sla_argument is not None:
        return sla_argument, "--sla argument"
    table = check_sla_table(meta.get("sla_days"), [])
    if table:
        return table, "register 'sla_days'"
    return dict(EXAMPLE_DEFAULT_SLA_DAYS), "EXAMPLE DEFAULT (not a policy, replace it)"


def _tally(counts: dict[str, int], key: str | None) -> None:
    if key in counts:
        counts[key] += 1


def _acceptance_state(finding: dict[str, Any], status: str, as_of: _dt.date) -> tuple[_dt.date | None, bool, bool]:
    """Return (acceptance expiry, expired, settled) for one finding."""
    expires = parse_date(finding.get("acceptance_expires"))
    expired = status == "risk-accepted" and expires is not None and expires < as_of
    # An expired risk acceptance settles nothing: the finding is open again until a human renews it.
    # Neither does one with no valid expiry date: an acceptance without an end is not an acceptance.
    undated = status == "risk-accepted" and expires is None
    settled = status in SETTLED_STATUSES and not expired and not undated
    return expires, expired, settled


def _due_date(finding: dict[str, Any], severity: str | None, sla: dict[str, int]) -> tuple[_dt.date | None, str]:
    """Return (due date, where it came from): the register's own date, or the identified date plus the SLA."""
    due = parse_date(finding.get("due"))
    due_source = "register 'due'" if due else ""
    identified = parse_date(finding.get("identified"))
    if due is None and identified is not None and severity in sla:
        try:
            due = identified + _dt.timedelta(days=sla[severity])
            due_source = f"identified + {sla[severity]} days"
        except OverflowError:  # past the last date the calendar holds: no due date
            due = None
    return due, due_source


def _summary_row(identifier: Any, severity: str | None, status: str, finding: dict[str, Any],
                 due: _dt.date | None, due_source: str) -> dict[str, Any]:
    return {
        "id": identifier,
        "severity": redact(severity),
        "status": redact(status),
        "owner": redact(finding.get("owner")),
        "due": due.isoformat() if due else None,
        "due_source": due_source or None,
    }


def _record_deadline(row: dict[str, Any], due: _dt.date | None, settled: bool, as_of: _dt.date,
                     no_due: list[str], overdue: list[dict[str, Any]]) -> None:
    if settled:
        return
    if due is None:
        no_due.append(row["id"])
    elif due < as_of:
        overdue.append({**row, "days_overdue": (as_of - due).days})


def build_summary(
    findings: list[Any],
    meta: dict[str, Any],
    sla: dict[str, int],
    sla_source: str,
    as_of: _dt.date,
    as_of_source: str,
) -> dict[str, Any]:
    by_severity = {name: 0 for name in SEVERITIES}
    by_category = {name: 0 for name in CATEGORIES}
    by_status = {name: 0 for name in STATUSES}
    rows: list[dict[str, Any]] = []
    overdue: list[dict[str, Any]] = []
    no_due: list[str] = []
    expired_acceptances: list[dict[str, Any]] = []
    blocking_open = 0
    for index, finding in enumerate(findings, start=1):
        if not isinstance(finding, dict):
            continue
        identifier = redact(finding.get("id")) if isinstance(finding.get("id"), str) else f"#{index}"
        severity = finding.get("severity")
        category = finding.get("category")
        status = finding.get("status", "open")
        # Wrongly typed values are reported by validation; keep them out of lookups.
        severity = severity if isinstance(severity, str) else None
        category = category if isinstance(category, str) else None
        status = status if isinstance(status, str) else "open"
        _tally(by_severity, severity)
        _tally(by_category, category)
        _tally(by_status, status)
        expires, expired, settled = _acceptance_state(finding, status, as_of)
        if finding.get("blocking") is True and not settled:
            blocking_open += 1
        due, due_source = _due_date(finding, severity, sla)
        row = _summary_row(identifier, severity, status, finding, due, due_source)
        rows.append(row)
        _record_deadline(row, due, settled, as_of, no_due, overdue)
        if expired:
            expired_acceptances.append(
                {"id": identifier, "severity": redact(severity), "expired": expires.isoformat()}
            )
    severity_rank = {name: position for position, name in enumerate(SEVERITIES)}
    overdue.sort(key=lambda item: (severity_rank.get(item["severity"], 99), -item["days_overdue"], item["id"]))
    return {
        "engagement": redact(meta.get("engagement")),
        "as_of": as_of.isoformat(),
        "as_of_source": as_of_source,
        "sla_days": {name: sla[name] for name in SEVERITIES if name in sla},
        "sla_source": sla_source,
        "total": len(rows),
        "by_severity": by_severity,
        "by_category": by_category,
        "by_status": by_status,
        "blocking_unsettled": blocking_open,
        "overdue": overdue,
        "without_due_date": no_due,
        "expired_risk_acceptances": expired_acceptances,
        "findings": rows,
    }


def _one_line(text: str) -> str:
    """Escape control characters, so text taken from the register cannot start an output line of its own."""
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in text)


def print_problems(problems: list[str]) -> None:
    for line in problems:
        print(f"PROBLEM: {_one_line(line)}")


def print_summary_text(summary: dict[str, Any]) -> None:
    if summary["engagement"]:
        print(f"Engagement: {show(summary['engagement'])}")
    print(f"As of: {summary['as_of']} ({summary['as_of_source']})")
    table = ", ".join(f"{name}={days}" for name, days in summary["sla_days"].items())
    print(f"SLA days: {table or 'none'} [source: {summary['sla_source']}]")
    print(f"Total findings: {summary['total']}")
    for title, key in (("By severity", "by_severity"), ("By category", "by_category"), ("By status", "by_status")):
        print(f"{title}:")
        for name, count in summary[key].items():
            print(f"  {name}: {count}")
    print(f"Blocking findings not settled: {summary['blocking_unsettled']}")
    print(f"Overdue: {len(summary['overdue'])}")
    for item in summary["overdue"]:
        print(
            f"  {show(item['id'])} | {show(item['severity'])} | {show(item['status'])} | owner {show(item['owner'])} | "
            f"due {item['due']} ({item['due_source']}) | {item['days_overdue']} days overdue"
        )
    if summary["without_due_date"]:
        print("No due date (no 'due', and no 'identified' date or SLA entry for the severity):")
        for identifier in summary["without_due_date"]:
            print(f"  {show(identifier)}")
    if summary["expired_risk_acceptances"]:
        print("Risk acceptances past expiry:")
        for item in summary["expired_risk_acceptances"]:
            print(f"  {show(item['id'])} | {show(item['severity'])} | expired {item['expired']}")


def command_validate(args: argparse.Namespace) -> int:
    findings, meta = load_register(args.register)
    problems = validate_findings(findings, meta, allow_empty=args.allow_empty)
    if args.format == "json":
        print(json.dumps({"valid": not problems, "findings": len(findings), "problems": problems}, indent=2))
    else:
        print_problems(problems)
        verdict = "VALID" if not problems else "INVALID"
        print(f"{verdict}: {len(findings)} findings checked, {len(problems)} problems")
    return 1 if problems else 0


def command_summary(args: argparse.Namespace) -> int:
    findings, meta = load_register(args.register)
    problems = validate_findings(findings, meta, allow_empty=args.allow_empty)
    sla, sla_source = resolve_sla(meta, args.sla)
    if args.as_of is not None:
        as_of, as_of_source = args.as_of, "--as-of argument"
    elif parse_date(meta.get("as_of")) is not None:
        as_of, as_of_source = parse_date(meta.get("as_of")), "register 'as_of'"
    else:
        as_of, as_of_source = _dt.date.today(), "system clock, pass --as-of for a repeatable run"
    summary = build_summary(findings, meta, sla, sla_source, as_of, as_of_source)
    if args.format == "json":
        summary["valid"] = not problems
        summary["problems"] = problems
        print(json.dumps(summary, indent=2))
    else:
        print_problems(problems)
        print_summary_text(summary)
        verdict = "VALID" if not problems else "INVALID"
        print(f"{verdict}: {len(problems)} problems")
    if problems:
        return 1
    if args.fail_on_overdue and (summary["overdue"] or summary["expired_risk_acceptances"]):
        return 1
    return 0


def date_argument(text: str) -> _dt.date:
    value = parse_date(text)
    if value is None:
        raise argparse.ArgumentTypeError("expected a date in YYYY-MM-DD form")
    return value


def sla_argument(text: str) -> dict[str, int]:
    try:
        return parse_sla_argument(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="findings_register.py",
        description=(
            "Validate and summarize a security findings register (findings.json). "
            "Checks required fields, allowed severity, category and evidence-level values, "
            "unique ids and obvious secret patterns; computes due dates from a "
            "severity-to-days SLA table. A value that matches a secret pattern is never printed. "
            "Reads one local file; touches no system."
        ),
        epilog="Exit codes: 0 valid, 1 problems found, 2 usage error or unreadable input.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    allow_empty_help = "accept a register with no findings; without it an empty register is a problem"

    validate = sub.add_parser("validate", help="check the register and list every problem")
    validate.add_argument("register", help="path to findings.json")
    validate.add_argument("--format", choices=("text", "json"), default="text")
    validate.add_argument("--allow-empty", action="store_true", help=allow_empty_help)
    validate.set_defaults(handler=command_validate)

    summary = sub.add_parser(
        "summary", help="validate, compute due dates, print counts and overdue items"
    )
    summary.add_argument("register", help="path to findings.json")
    summary.add_argument(
        "--sla",
        type=sla_argument,
        metavar="Severity=days,...",
        help=(
            "severity-to-days table, for example Critical=7,High=30,Medium=90; overrides "
            "'sla_days' in the register. With neither, a clearly labelled example default "
            "(Critical=7, High=30, Medium=90, Low=180) is used; it is not a policy. "
            f"Each entry is from 0 to {MAX_SLA_DAYS} days."
        ),
    )
    summary.add_argument(
        "--as-of",
        type=date_argument,
        metavar="YYYY-MM-DD",
        help="date to measure overdue against; overrides 'as_of' in the register",
    )
    summary.add_argument(
        "--fail-on-overdue",
        action="store_true",
        help="also exit 1 when a finding is overdue or a risk acceptance has expired "
        "(a finding with an expired acceptance is not settled and can itself be overdue)",
    )
    summary.add_argument("--format", choices=("text", "json"), default="text")
    summary.add_argument("--allow-empty", action="store_true", help=allow_empty_help)
    summary.set_defaults(handler=command_summary)
    return parser


def _safe_output() -> None:
    """Keep a character the console or pipe cannot encode from raising: it is written as a backslash escape."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _safe_output()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except InputError as exc:
        print(f"ERROR: {_one_line(str(exc))}", file=sys.stderr)
        return 2
    except RecursionError:  # a value nested more deeply than this interpreter can print or serialize
        print(f"ERROR: {_one_line(args.register)} is nested too deeply", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
