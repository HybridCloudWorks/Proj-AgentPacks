#!/usr/bin/env python3
"""Check a risk register JSON file, compute a qualitative risk level per entry and print a sorted summary.

The level comes from a fixed five-by-five likelihood and impact matrix that follows the exemplary scale in
NIST SP 800-30 Rev. 1, Table I-2. The script checks a document: it does not judge whether a likelihood or impact
rating is right, and it never touches a system.

  python risk_score.py risk-register.json
  python risk_score.py risk-register.json --as-of 2026-12-09 --json

A `decision`, when an entry has one, must be Proposed, Accepted, Mitigated, Transferred or Avoided, must agree with
the entry's `treatment`, and needs an approver and an expiry date when it is Accepted.

Exit 0 when every entry is complete and no accepted risk is expired or unapproved, 1 when any entry has a problem,
2 for a usage error or unreadable input, including a file that is not a JSON object with a `risks` list.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date

EXIT_OK, EXIT_FAIL, EXIT_USAGE = 0, 1, 2
MAX_BYTES = 8 * 1024 * 1024
LEVELS = ("Very Low", "Low", "Moderate", "High", "Very High")
VL, LO, MO, HI, VH = LEVELS
# MATRIX[likelihood][impact]; rows and columns run from Very Low to Very High.
MATRIX = (
    (VL, VL, VL, LO, LO),  # likelihood Very Low
    (VL, LO, LO, LO, MO),  # likelihood Low
    (VL, LO, MO, MO, HI),  # likelihood Moderate
    (VL, LO, MO, HI, VH),  # likelihood High
    (VL, LO, MO, HI, VH),  # likelihood Very High
)
ALIASES = {"very low": 0, "vl": 0, "1": 0, "low": 1, "l": 1, "2": 1, "moderate": 2, "medium": 2, "m": 2, "3": 2,
           "high": 3, "h": 3, "4": 3, "very high": 4, "vh": 4, "5": 4}
TREATMENTS = ("mitigate", "accept", "transfer", "avoid")
DECISIONS = ("Proposed", "Accepted", "Mitigated", "Transferred", "Avoided")
# The decision each treatment ends in once the named human has acted. Until then the decision is Proposed.
DECISION_FOR = {"mitigate": "Mitigated", "accept": "Accepted", "transfer": "Transferred", "avoid": "Avoided"}
TEXT_FIELDS = ("asset", "threat_event", "owner")
PLACEHOLDERS = {"tbd", "todo", "n/a", "na", "none", "unknown", "?", "-"}


def _printable(value: object) -> str:
    """Escape control and other non-printing characters, so register text cannot start an output line of its own."""
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in str(value))


def _unique_keys(pairs: list[tuple[str, object]]) -> dict:
    """Build a JSON object, refusing a key that appears twice: the later value would silently replace the first."""
    result: dict = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key[:80]!r} in a JSON object")
        result[key] = value
    return result


def _filled(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in PLACEHOLDERS


def rating(value: object) -> int | None:
    """Map a rating (a scale name, its abbreviation, or 1 to 5) to an index from 0 to 4."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        value = str(value)
    if isinstance(value, str) and value.strip().startswith("-"):
        return None  # a negative number is not a rating; the hyphen is only a word separator ("very-high")
    return ALIASES.get(" ".join(value.strip().lower().replace("-", " ").split())) if isinstance(value, str) else None


def risk_level(likelihood: int, impact: int) -> str:
    return MATRIX[likelihood][impact]


def _identity(entry: dict, seen: set[str], problems: list[str]) -> str:
    ident = entry["id"].strip() if _filled(entry.get("id")) else ""
    if not ident:
        problems.append("id: required")
    elif ident in seen:
        problems.append("id: duplicate")
    seen.add(ident)
    return ident


def _required_content(entry: dict, problems: list[str]) -> None:
    for field in TEXT_FIELDS:
        if not _filled(entry.get(field)):
            problems.append(f"{field}: required")
    if not (_filled(entry.get("vulnerability")) or _filled(entry.get("condition"))):
        problems.append("vulnerability or condition: one of them is required")
    controls = entry.get("existing_controls")
    if not isinstance(controls, list) or not all(_filled(item) for item in controls):
        problems.append("existing_controls: required list of control descriptions (use [] when there are none)")


def _inherent_level(entry: dict, problems: list[str]) -> str | None:
    likelihood, impact = rating(entry.get("likelihood")), rating(entry.get("impact"))
    if likelihood is None:
        problems.append("likelihood: must be Very Low, Low, Moderate, High or Very High (or 1 to 5)")
    if impact is None:
        problems.append("impact: must be Very Low, Low, Moderate, High or Very High (or 1 to 5)")
    return risk_level(likelihood, impact) if likelihood is not None and impact is not None else None


def _residual_level(entry: dict, level: str | None, problems: list[str]) -> str | None:
    if not ("residual_likelihood" in entry or "residual_impact" in entry):
        return None
    res_l, res_i = rating(entry.get("residual_likelihood")), rating(entry.get("residual_impact"))
    if res_l is None or res_i is None:
        problems.append("residual_likelihood and residual_impact: give both, on the same scale")
        return None
    residual = risk_level(res_l, res_i)
    if level is not None and LEVELS.index(residual) > LEVELS.index(level):
        problems.append("residual level is higher than the level before treatment")
    return residual


def _treatment(entry: dict, problems: list[str]) -> str:
    treatment = entry.get("treatment").strip().lower() if isinstance(entry.get("treatment"), str) else ""
    if treatment not in TREATMENTS:
        problems.append(f"treatment: must be one of {', '.join(TREATMENTS)}")
    return treatment


def _decision(entry: dict, treatment: str, problems: list[str]) -> str | None:
    if "decision" not in entry:
        return None
    decision = entry["decision"].strip() if isinstance(entry["decision"], str) else None
    if decision not in DECISIONS:
        problems.append(f"decision: must be one of {', '.join(DECISIONS)}")
        return None
    if decision != "Proposed" and treatment in TREATMENTS and decision != DECISION_FOR[treatment]:
        problems.append(f"decision '{decision}' contradicts treatment '{treatment}' "
                        f"(expected Proposed or {DECISION_FOR[treatment]})")
    return decision


def _acceptance_expiry(entry: dict, as_of: date, problems: list[str]) -> None:
    expiry = entry.get("expiry")
    try:
        expires = date.fromisoformat(expiry.strip()) if isinstance(expiry, str) else None
    except ValueError:
        expires = None
    if expires is None:
        problems.append("accepted risk has no valid expiry date (YYYY-MM-DD)")
    elif expires < as_of:
        problems.append(f"accepted risk expired on {expires.isoformat()}")


def _acceptance(entry: dict, as_of: date, effective: str | None, problems: list[str], notes: list[str]) -> None:
    """Check what an accepted risk needs: an approver, a valid expiry date that has not passed."""
    if not _filled(entry.get("approver")):
        problems.append("accepted risk has no approver")
    elif _filled(entry.get("owner")) and entry["approver"].strip().lower() == entry["owner"].strip().lower():
        notes.append("approver is the same person as the owner")
    _acceptance_expiry(entry, as_of, problems)
    if effective in (HI, VH):
        notes.append(f"{effective} risk is accepted; confirm the approver holds authority at that level")


def _stripped(entry: dict, field: str) -> str:
    return entry.get(field).strip() if _filled(entry.get(field)) else ""


def assess(entry: object, index: int, as_of: date, seen: set[str]) -> dict:
    """Return one summary row: id, level, treatment, owner and the list of problems found."""
    problems: list[str] = []
    notes: list[str] = []
    if not isinstance(entry, dict):
        return {"id": f"(entry {index})", "level": None, "residual_level": None, "treatment": "", "decision": None,
                "owner": "", "asset": "", "problems": ["entry is not a JSON object"], "notes": notes}
    ident = _identity(entry, seen, problems)
    _required_content(entry, problems)
    level = _inherent_level(entry, problems)
    residual = _residual_level(entry, level, problems)
    treatment = _treatment(entry, problems)
    decision = _decision(entry, treatment, problems)
    if treatment == "accept" or decision == "Accepted":
        _acceptance(entry, as_of, residual or level, problems, notes)
    return {"id": ident or f"(entry {index})", "level": level, "residual_level": residual, "treatment": treatment,
            "decision": decision, "owner": _stripped(entry, "owner"), "asset": _stripped(entry, "asset"),
            "problems": problems, "notes": notes}


def score_register(document: object, as_of: date) -> tuple[list[dict], list[str]]:
    """Return (rows sorted from highest level to lowest, register-level problems)."""
    if not isinstance(document, dict) or not isinstance(document.get("risks"), list):
        return [], ["the file must hold a JSON object with a 'risks' list"]
    if not document["risks"]:
        return [], ["the 'risks' list is empty"]
    seen: set[str] = set()
    rows = [assess(entry, index, as_of, seen) for index, entry in enumerate(document["risks"], start=1)]
    rows.sort(key=lambda row: (-(LEVELS.index(row["level"]) if row["level"] else -1), row["id"]))
    return rows, []


def render(rows: list[dict], register_problems: list[str], as_of: date) -> str:
    lines = [f"Risk register summary (as of {as_of.isoformat()}; matrix: NIST SP 800-30 Rev. 1 Table I-2 pattern)"]
    lines += [f"PROBLEM register: {problem}" for problem in register_problems]
    if rows:
        width = max(len(row["id"]) for row in rows)
        lines.append(f"{'ID'.ljust(width)}  {'LEVEL':<10} {'RESIDUAL':<10} {'TREATMENT':<9}  OWNER | ASSET")
        for row in rows:
            lines.append(f"{row['id'].ljust(width)}  {(row['level'] or 'unscored'):<10} "
                         f"{(row['residual_level'] or '-'):<10} {(row['treatment'] or '-'):<9}  "
                         f"{row['owner'] or '-'} | {row['asset'] or '-'}")
        for row in rows:
            lines += [f"PROBLEM {row['id']}: {problem}" for problem in row["problems"]]
            lines += [f"NOTE {row['id']}: {note}" for note in row["notes"]]
        counts = ", ".join(f"{name}: {sum(1 for row in rows if row['level'] == name)}" for name in reversed(LEVELS))
        lines.append(f"Counts by level - {counts}, unscored: {sum(1 for row in rows if row['level'] is None)}")
    failing = sum(1 for row in rows if row["problems"])
    verdict = "PROBLEMS FOUND" if failing or register_problems else "OK"
    lines.append(f"RESULT: {verdict} ({len(rows)} risks, {failing} with problems)")
    return "\n".join(_printable(line) for line in lines)


def read_document(path: str) -> object:
    with open(path, "rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("file is larger than 8 MiB")
    try:
        return json.loads(data.decode("utf-8-sig"), object_pairs_hook=_unique_keys)
    except RecursionError:
        raise ValueError("JSON is nested too deeply") from None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="risk_score.py",
        description="Check a risk register JSON file for required fields, compute each risk level from a fixed 5x5 "
                    "likelihood and impact matrix, flag accepted risks that are expired or lack an approver, check "
                    "each decision against its treatment, and print a summary sorted from highest level to lowest. "
                    "Reads one local file only.",
        epilog="Exit 0: no problems. Exit 1: at least one problem. Exit 2: usage error or unreadable input.")
    parser.add_argument("register", help="path to the risk register JSON file")
    parser.add_argument("--as-of", help="date used to test expiry, YYYY-MM-DD (default: today; an empty value is "
                                        "a usage error)")
    parser.add_argument("--json", action="store_true", help="print the summary as JSON instead of text")
    return parser


def _safe_output() -> None:
    """Keep a character the console or pipe cannot encode from raising: it is written as a backslash escape."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")


def main(argv: list[str] | None = None) -> int:
    _safe_output()
    args = build_parser().parse_args(argv)
    try:
        as_of = date.fromisoformat(args.as_of) if args.as_of is not None else date.today()
    except ValueError:
        print("ERROR: --as-of must be a date in the form YYYY-MM-DD", file=sys.stderr)
        return EXIT_USAGE
    try:
        document = read_document(args.register)
    except (OSError, ValueError) as error:
        print(f"ERROR: cannot read {_printable(args.register)}: {_printable(error)}", file=sys.stderr)
        return EXIT_USAGE
    if not isinstance(document, dict) or not isinstance(document.get("risks"), list):
        print(f"ERROR: {_printable(args.register)} must hold a JSON object with a 'risks' list", file=sys.stderr)
        return EXIT_USAGE
    rows, register_problems = score_register(document, as_of)
    failed = bool(register_problems) or any(row["problems"] for row in rows)
    if args.json:
        print(json.dumps({"as_of": as_of.isoformat(), "register_problems": register_problems, "risks": rows,
                          "result": "PROBLEMS FOUND" if failed else "OK"}, indent=2, sort_keys=True))
    else:
        print(render(rows, register_problems, as_of))
    return EXIT_FAIL if failed else EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
