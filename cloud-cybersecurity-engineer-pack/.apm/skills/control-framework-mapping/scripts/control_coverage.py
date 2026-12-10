#!/usr/bin/env python3
"""Check a CONTROL-MAP document (control-map.json) and print coverage by framework and by conclusion.

The script reads one JSON file and checks the document only. It never contacts a system, a provider or a network,
and a clean result says the map is internally complete, not that any control operates or that any framework is met.

  python control_coverage.py control-map.json
  python control_coverage.py control-map.json --format json
  python control_coverage.py control-map.json --allow-not-assessed --require-framework "ISO/IEC 27001"

Input: a JSON object with a "controls" array (or a bare array). Each control is an object with:
  control_id       unique id of the organization's control (required)
  obligation       the law, contract clause or policy that makes the control necessary (required)
  framework_refs   non-empty array of {"framework": "...", "ref": "..."} (required)
  implementation   how the control is implemented, in the organization's own words (required)
  conclusion       Satisfied | Other Than Satisfied | Not Assessed | Not Applicable (required)
  owner            accountable person or role (missing owner is reported)
  evidence_refs    array of evidence ids or paths (required when conclusion is Satisfied)
  evidence_level   stated | documented | static | configuration | tested | observed-over-time
                   (required, and above "stated", when conclusion is Satisfied)
  test_method      examine | interview | test, or an array of them (reported when absent on Satisfied; any
                   other value is reported wherever it appears)
  gap              what is missing (required when conclusion is Other Than Satisfied)
  reason           why the control does not apply (required when conclusion is Not Applicable)
  responsibility   customer | shared | inherited (optional; "inherited" needs inherited_from)
  inherited_from   the provider attestation or report relied on (required when responsibility is inherited)

Framework names are counted without regard to letter case or repeated spaces: "ISO/IEC 27001" and
"iso/iec 27001" are one framework, shown under the spelling that appears first in the file.

A placeholder such as "TBD", "todo", "n/a", "none", "unknown", "?" or "-" does not count as an evidence reference,
an owner, a gap, a reason or an inherited_from value.

Exit 0: the map is complete. Exit 1: gaps found (a failed check, or a control still Not Assessed unless
--allow-not-assessed is given). Exit 2: usage error or unreadable input.
"""
from __future__ import annotations

import argparse
import json
import sys

CONCLUSIONS = ("Satisfied", "Other Than Satisfied", "Not Assessed", "Not Applicable")
EVIDENCE_LEVELS = ("stated", "documented", "static", "configuration", "tested", "observed-over-time")
RESPONSIBILITIES = ("customer", "shared", "inherited")
TEST_METHODS = ("examine", "interview", "test")
# Text that stands in for a value that is not known yet. It never counts as the value.
PLACEHOLDERS = {"tbd", "todo", "n/a", "na", "none", "unknown", "?", "-"}
REQUIRED_TEXT_FIELDS = ("control_id", "obligation", "implementation", "conclusion")
MAX_INPUT_BYTES = 20 * 1024 * 1024


class InputError(Exception):
    """The input file cannot be used at all."""


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _filled(value: object) -> str:
    """Return the text, or "" when it is missing, blank or a placeholder such as "TBD"."""
    text = _text(value)
    return "" if text.lower() in PLACEHOLDERS else text


def _printable(value: object) -> str:
    """Escape control and other non-printing characters, so map text cannot start an output line of its own."""
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in str(value))


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """Build a JSON object, refusing a key that appears twice: the later value would silently replace the first."""
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key[:80]!r} in a JSON object")
        result[key] = value
    return result


def _string_list(value: object) -> list[str]:
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    if isinstance(value, list):
        return [item.strip() for item in value if isinstance(item, str) and item.strip()]
    return []


def load_map(path: str) -> list[object]:
    """Read the file and return the list of control entries."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_INPUT_BYTES + 1)
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc.strerror or exc}") from exc
    if len(raw) > MAX_INPUT_BYTES:
        raise InputError(f"{path} is larger than {MAX_INPUT_BYTES} bytes")
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    except RecursionError:
        raise InputError(f"{path} is not valid UTF-8 JSON: it is nested too deeply") from None
    except ValueError as exc:  # malformed JSON, bytes that are not UTF-8, or a duplicate key
        raise InputError(f"{path} is not valid UTF-8 JSON: {exc}") from exc
    controls = data.get("controls") if isinstance(data, dict) else data
    if not isinstance(controls, list):
        raise InputError('expected a JSON object with a "controls" array, or a bare array of controls')
    return controls


def _framework_refs(control: dict) -> tuple[list[tuple[str, str]], bool]:
    """Return the well-formed (framework, ref) pairs and whether any entry was malformed."""
    refs = control.get("framework_refs")
    if not isinstance(refs, list):
        return [], refs is not None
    pairs: list[tuple[str, str]] = []
    malformed = False
    for entry in refs:
        framework = _text(entry.get("framework")) if isinstance(entry, dict) else ""
        ref = _text(entry.get("ref")) if isinstance(entry, dict) else ""
        if framework and ref:
            pairs.append((framework, ref))
        else:
            malformed = True
    return pairs, malformed


def _framework_key(name: str) -> str:
    """Framework names compare without regard to letter case or repeated spaces."""
    return " ".join(name.split()).casefold()


def _required_issues(control: dict) -> list[tuple[str, str]]:
    found = [("required-field", f"missing or empty required field: {field}")
             for field in REQUIRED_TEXT_FIELDS if not _text(control.get(field))]
    pairs, malformed = _framework_refs(control)
    if not pairs:
        found.append(("required-field", "framework_refs must name at least one framework and reference"))
    if malformed:
        found.append(("framework-ref", 'every framework_refs entry needs a non-empty "framework" and "ref"'))
    if not _filled(control.get("owner")):
        found.append(("owner", "no owner: a control without an accountable owner cannot be relied on"))
    return found


def _vocabulary_issues(control: dict, conclusion: str, level: str) -> list[tuple[str, str]]:
    responsibility = _text(control.get("responsibility"))
    found = [(check, f"{field} {value!r} is not one of: {', '.join(allowed)}")
             for check, field, value, allowed in (("conclusion", "conclusion", conclusion, CONCLUSIONS),
                                                  ("evidence-level", "evidence_level", level, EVIDENCE_LEVELS),
                                                  ("responsibility", "responsibility", responsibility, RESPONSIBILITIES))
             if value and value not in allowed]
    if responsibility == "inherited" and not _filled(control.get("inherited_from")):
        found.append(("inheritance", "inherited control does not name the provider attestation in inherited_from"))
    return found


def _no_test_method(methods: object) -> bool:
    return methods is None or methods == [] or (isinstance(methods, str) and not methods.strip())


def _valid_test_method(methods: object) -> bool:
    if not isinstance(methods, (str, list)):
        return False
    return all(isinstance(item, str) and item.strip() in TEST_METHODS
               for item in ([methods] if isinstance(methods, str) else methods))


def _satisfied_issues(control: dict, level: str, no_method: bool) -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    refs = _string_list(control.get("evidence_refs"))
    real = [ref for ref in refs if ref.lower() not in PLACEHOLDERS]
    if not real:
        found.append(("satisfied-evidence", "Satisfied without an evidence reference"))
    elif len(real) < len(refs):
        found.append(("satisfied-evidence", "evidence_refs holds a placeholder such as TBD in place of a reference"))
    if not level:
        found.append(("satisfied-evidence", "Satisfied without an evidence level"))
    elif level == "stated":
        found.append(("satisfied-evidence", 'Satisfied on evidence level "stated": a statement alone does not support it'))
    if no_method:
        found.append(("test-method", "Satisfied without a test method (examine, interview or test)"))
    return found


# A conclusion other than Satisfied needs one supporting field: conclusion -> (field, check, message).
CONCLUSION_NEEDS = {
    "Other Than Satisfied": ("gap", "gap", "Other Than Satisfied without a gap description"),
    "Not Applicable": ("reason", "not-applicable-reason", "Not Applicable without a reason"),
}


def _conclusion_issues(control: dict, conclusion: str, level: str, no_method: bool) -> list[tuple[str, str]]:
    if conclusion == "Satisfied":
        return _satisfied_issues(control, level, no_method)
    if conclusion in CONCLUSION_NEEDS:
        field, check, message = CONCLUSION_NEEDS[conclusion]
        if not _filled(control.get(field)):
            return [(check, message)]
    return []


def check_control(control: dict, label: str) -> list[dict]:
    """Return the issues for one control. Each issue is {"control", "check", "message"}."""
    conclusion = _text(control.get("conclusion"))
    level = _text(control.get("evidence_level"))
    methods = control.get("test_method")
    no_method = _no_test_method(methods)
    found = _required_issues(control) + _vocabulary_issues(control, conclusion, level)
    if not no_method and not _valid_test_method(methods):
        found.append(("test-method", "test_method must be examine, interview or test, or an array of them"))
    found += _conclusion_issues(control, conclusion, level, no_method)
    return [{"control": label, "check": check, "message": message} for check, message in found]


def _used_twice(seen: dict[str, int], control_id: str) -> bool:
    """Count the id and report True on its second use only, so a duplicate is reported once."""
    seen[control_id] = seen.get(control_id, 0) + 1
    return seen[control_id] == 2


def _count_frameworks(control: dict, bucket: str, by_framework: dict[str, dict[str, int]],
                      spelling: dict[str, str], buckets: dict[str, int]) -> None:
    pairs, _ = _framework_refs(control)
    for framework, _ref in pairs:
        spelling.setdefault(_framework_key(framework), " ".join(framework.split()))
    for key in sorted({_framework_key(framework) for framework, _ref in pairs}):
        counts = by_framework.setdefault(spelling[key], {name: 0 for name in buckets})
        counts[bucket] += 1


def _map_issues(controls: list[object], require_frameworks: tuple[str, ...], spelling: dict[str, str],
                not_assessed: list[str], allow_not_assessed: bool) -> list[dict]:
    """Issues that belong to the map as a whole, in the order they are reported."""
    issues: list[dict] = []
    if not controls:
        issues.append({"control": "(map)", "check": "structure", "message": "the control map has no controls"})
    for framework in require_frameworks:
        if _framework_key(framework) not in spelling:
            issues.append({"control": "(map)", "check": "framework-coverage",
                           "message": f"no control is mapped to required framework {framework!r}"})
    if not_assessed and not allow_not_assessed:
        for label in not_assessed:
            issues.append({"control": label, "check": "not-assessed",
                           "message": "control is still Not Assessed (use --allow-not-assessed for work in progress)"})
    return issues


def check_control_map(controls: list[object], allow_not_assessed: bool = False,
                      require_frameworks: tuple[str, ...] = ()) -> dict:
    """Check every control and build the coverage summary. Pure function: no I/O."""
    issues: list[dict] = []
    by_conclusion = {name: 0 for name in CONCLUSIONS}
    by_conclusion["(invalid or missing)"] = 0
    by_framework: dict[str, dict[str, int]] = {}
    spelling: dict[str, str] = {}
    seen: dict[str, int] = {}
    not_assessed: list[str] = []

    for index, control in enumerate(controls, start=1):
        if not isinstance(control, dict):
            issues.append({"control": f"#{index}", "check": "structure", "message": "control is not a JSON object"})
            by_conclusion["(invalid or missing)"] += 1
            continue
        control_id = _text(control.get("control_id"))
        label = control_id or f"#{index}"
        if control_id and _used_twice(seen, control_id):
            issues.append({"control": label, "check": "duplicate", "message": "control_id is used more than once"})
        issues.extend(check_control(control, label))

        conclusion = _text(control.get("conclusion"))
        bucket = conclusion if conclusion in CONCLUSIONS else "(invalid or missing)"
        by_conclusion[bucket] += 1
        if conclusion == "Not Assessed":
            not_assessed.append(label)
        _count_frameworks(control, bucket, by_framework, spelling, by_conclusion)

    issues.extend(_map_issues(controls, require_frameworks, spelling, not_assessed, allow_not_assessed))
    issues.sort(key=lambda item: (item["control"], item["check"], item["message"]))
    return {
        "controls": len(controls),
        "by_conclusion": by_conclusion,
        "by_framework": {name: by_framework[name] for name in sorted(by_framework)},
        "not_assessed": sorted(not_assessed),
        "issues": issues,
        "complete": not issues,
    }


def render_text(result: dict) -> str:
    lines = [f"Controls: {result['controls']}", "", "Coverage by conclusion:"]
    for name, count in result["by_conclusion"].items():
        if count or name in CONCLUSIONS:
            lines.append(f"  {name}: {count}")
    lines += ["", "Coverage by framework (controls mapped, then by conclusion):"]
    if not result["by_framework"]:
        lines.append("  (no framework references)")
    for framework, counts in result["by_framework"].items():
        detail = ", ".join(f"{name}: {count}" for name, count in counts.items() if count)
        lines.append(f"  {framework}: {sum(counts.values())} ({detail})")
    lines += ["", f"Issues: {len(result['issues'])}"]
    for issue in result["issues"]:
        lines.append(f"  [{issue['check']}] {issue['control']}: {issue['message']}")
    lines += ["", "Result: " + ("COMPLETE: every check on the document passed." if result["complete"]
                                else "GAPS FOUND: fix the issues above and run again.")]
    lines.append("This checks the map as a document. It does not show that a control operates or that a framework is met.")
    return "\n".join(_printable(line) for line in lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="control_coverage.py",
        description="Check a CONTROL-MAP JSON document for required fields, evidence behind every Satisfied "
                    "conclusion, reasons for Not Applicable, gaps for Other Than Satisfied and missing owners "
                    "(a placeholder such as TBD or n/a counts as missing), the test method values, "
                    "then print coverage by framework and by conclusion. Reads one local file; touches no system.",
        epilog="Exit codes: 0 map complete, 1 gaps found, 2 usage error or unreadable input.")
    parser.add_argument("control_map", help="path to control-map.json")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="output format (default: text)")
    parser.add_argument("--allow-not-assessed", action="store_true",
                        help="do not count controls that are still Not Assessed as gaps (work in progress)")
    parser.add_argument("--require-framework", action="append", default=[], metavar="NAME",
                        help="fail when no control is mapped to this framework name (letter case is ignored); "
                             "repeatable")
    return parser


def _safe_output() -> None:
    """Keep a character the console or pipe cannot encode from raising: it is written as a backslash escape."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _safe_output()
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    try:
        controls = load_map(args.control_map)
    except InputError as exc:
        print(f"error: {_printable(exc)}", file=sys.stderr)
        return 2
    result = check_control_map(controls, allow_not_assessed=args.allow_not_assessed,
                               require_frameworks=tuple(args.require_framework))
    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(render_text(result))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
