"""Check the pack's guidance against tests/guidance-invariants.yml; reads files only, standard library only.

The table holds three kinds of rule:

- must_hold: a statement a file has to keep (a regular expression that must match).
- ordered: statements a file has to keep in the given order (for a procedure whose order matters).
- never: unsafe advice that must not appear in any scanned file. A rule matches a sentence that gives the advice
  and is ignored when the sentence negates it ("Never skip a failing test" is fine, "Skip the failing test" is not).

Usage: python tooling/guidance_invariants.py [pack-root]
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

TABLE = "tests/guidance-invariants.yml"
# A sentence ends at ., !, ? or ; followed by white space, at a line break, or at a table cell boundary.
SENTENCE_END = re.compile(r"(?<=[.!?;])\s+|\n|\|")
NEGATION = re.compile(
    r"\b(?:never|not|no|cannot|can't|don't|doesn't|won't|without|neither|nor|avoid\w*|refus\w*|reject\w*|forbid\w*|"
    r"prohibit\w*|instead of|rather than)\b", re.IGNORECASE)


def load_table(root: Path) -> dict:
    # The file is JSON, which is also valid YAML, so no third-party parser is needed.
    return json.loads((root / TABLE).read_text(encoding="utf-8"))


def sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_END.split(text) if part and part.strip()]


def advice_given(pattern: re.Pattern[str], text: str) -> str | None:
    """Return the first sentence that gives the advice the pattern describes, or None.

    The advice is negated when a negation word comes before the acting verb, which is the group named `act`
    when the pattern has one and the start of the match otherwise.
    """
    for sentence in sentences(text):
        for match in pattern.finditer(sentence):
            start = match.start("act") if "act" in pattern.groupindex else match.start()
            if not NEGATION.search(sentence[:start]):
                return sentence
    return None


def scanned_files(root: Path, table: dict) -> list[Path]:
    files: list[Path] = []
    for pattern in table["never_scope"]:
        files.extend(sorted(root.glob(pattern)))
    return files


def check(root: Path, table: dict | None = None) -> list[str]:
    """Return one line per violated invariant; an empty list means every invariant holds."""
    table = load_table(root) if table is None else table
    problems: list[str] = []
    for entry in table["files"]:
        rel = entry["file"]
        path = root / rel
        if not path.is_file():
            problems.append(f"{rel}: missing file")
            continue
        text = path.read_text(encoding="utf-8")
        for rule in entry.get("must_hold", []):
            if not re.search(rule["pattern"], text, re.IGNORECASE):
                problems.append(f"{rel}: must_hold {rule['id']}: {rule['why']}")
        ordered = entry.get("ordered")
        if ordered:
            position = 0
            for step in ordered["patterns"]:
                match = re.compile(step, re.IGNORECASE).search(text, position)
                if not match:
                    problems.append(f"{rel}: ordered {ordered['id']}: '{step}' is missing or out of order")
                    break
                position = match.end()
    for path in scanned_files(root, table):
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(root).as_posix()
        for rule in table["never"]:
            for pattern in rule["patterns"]:
                found = advice_given(re.compile(pattern, re.IGNORECASE), text)
                if found:
                    problems.append(f"{rel}: never {rule['id']}: {rule['why']} Found: {found[:160]}")
                    break
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    problems = check(args.root.resolve())
    print("\n".join(problems) if problems else "Guidance invariants hold; this checks wording, not model behavior.")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
