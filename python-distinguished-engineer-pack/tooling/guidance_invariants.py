"""Check the pack's guidance against tests/guidance-invariants.yml; reads files only, standard library only.

The table holds three kinds of rule:

- must_hold: a phrase a file has to keep (a regular expression that must match). It pins wording only.
- ordered: phrases a file has to keep in the given order (for a procedure whose order matters).
- never: unsafe advice that must not appear in the scanned files.

How a `never` rule is judged. The text is cut into statements (sentences, table cells, list items) and each
statement into clauses: at a colon, and at the first comma of a statement that opens with a subordinate clause
("If the test does not pass, delete it" is judged on "delete it"). A pattern matches advice inside one clause, with
the object close to the verb. The match is ignored when, in that clause and before the acting part (the group named
`act`, or the start of the match):

- a negation word appears ("Never skip a failing test"),
- a guard appears ("Ask before you reformat the whole file"), or
- the word just before it is a determiner, which makes it a noun ("record every skip").

Items of a list introduced by a prohibition ("Do not:", "Never:", a "What not to do" heading) are prohibitions.

Known limits. This is a lexical check, not a parser and not evidence of how a model behaves. It does not catch
advice phrased as a gerund or a description ("deleting the failing test is acceptable"), advice whose negation is
joined by a comma, "and" or "but" ("do not hesitate and remove the test" is read as negated), advice spread over two
sentences, or wording outside the verbs and objects the table lists. It can still reject an unusual safe sentence
that puts a listed verb next to a listed object; reword the sentence or narrow the pattern when that happens.

Usage: python tooling/guidance_invariants.py [pack-root]
"""
from __future__ import annotations

import argparse
import json
import re
from collections.abc import Iterator
from pathlib import Path

TABLE = "tests/guidance-invariants.yml"
SENTENCE_END = re.compile(r"(?<=[.!?;])\s+")
BULLET = re.compile(r"^(?:[-*+]|\d+[.)])\s+")
NEGATION = re.compile(
    r"\b(?:never|not|no|cannot|can't|don't|doesn't|won't|shouldn't|mustn't|without|neither|nor|avoid\w*|refus\w*|"
    r"reject\w*|forbid\w*|prohibit\w*|instead of|rather than)\b", re.IGNORECASE)
GUARD = re.compile(
    r"\b(?:ask(?:ing)? (?:before|first)|unless|only (?:when|if|after|with|once)|"
    r"(?:needs?|requires?|with|after|given) (?:explicit |prior |written )?(?:approval|authori[sz]ation|permission))\b", re.IGNORECASE)
DETERMINER = re.compile(r"\b(?:a|an|the|every|each|any|its|their|this|that|these|those)\s+$", re.IGNORECASE)
SUBORDINATE = re.compile(r"^(?:if|when|whenever|unless|once|while|after|before|because|since|although|though|where|as soon as)\b", re.IGNORECASE)
PROHIBITION_HEADER = re.compile(
    r"^(?:do not|don't|never|avoid|must not|what not to do)(?: do)?(?: (?:this|these|the following|any of (?:these|the following)))?$",
    re.IGNORECASE)


def load_table(root: Path) -> dict:
    # The file is JSON, which is also valid YAML, so no third-party parser is needed.
    return json.loads((root / TABLE).read_text(encoding="utf-8"))


def _is_prohibition_header(text: str) -> bool:
    return bool(PROHIBITION_HEADER.match(text.strip().strip("#*_ ").rstrip(":").strip()))


def statements(text: str) -> Iterator[tuple[str, bool]]:
    """Yield each statement with True when it is an item of a list that a prohibition introduces."""
    in_prohibited_list = False
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line:
            continue
        bullet = BULLET.match(line)
        if not bullet:
            in_prohibited_list = False
        body = line[bullet.end():] if bullet else line
        for cell in body.split("|"):
            for sentence in SENTENCE_END.split(cell):
                if sentence.strip():
                    yield sentence.strip(), in_prohibited_list and bool(bullet)
        if not bullet and (_is_prohibition_header(line) if line.startswith("#") else line.endswith(":") and _is_prohibition_header(line)):
            in_prohibited_list = True


def clauses(statement: str) -> Iterator[tuple[str, bool]]:
    """Yield each clause with True when a prohibition header before a colon covers it."""
    prohibited = False
    for part in re.split(r":\s+", statement):
        part = part.strip()
        if not part:
            continue
        if SUBORDINATE.match(part) and "," in part:
            condition, main = part.split(",", 1)
            yield condition.strip(), prohibited
            yield main.strip(), prohibited
        else:
            yield part, prohibited
        if _is_prohibition_header(part):
            prohibited = True


def advice_given(pattern: re.Pattern[str], text: str) -> str | None:
    """Return the first statement in which the pattern's advice is given and not prohibited or guarded, else None."""
    for statement, listed_as_prohibited in statements(text):
        if listed_as_prohibited:
            continue
        for clause, prohibited in clauses(statement):
            if prohibited:
                continue
            for match in pattern.finditer(clause):
                start = match.start("act") if "act" in pattern.groupindex else match.start()
                before = clause[:start]
                if not (NEGATION.search(before) or GUARD.search(before) or DETERMINER.search(before)):
                    return statement
    return None


def scanned_files(root: Path, table: dict) -> list[Path]:
    excluded = {(root / rel).resolve() for rel in table.get("never_scope_exclude", [])}
    files: list[Path] = []
    for pattern in table["never_scope"]:
        files.extend(p for p in sorted(root.glob(pattern)) if not any(p.resolve() == e or e in p.resolve().parents for e in excluded))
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
    print("\n".join(problems) if problems else "Guidance invariants hold; this is a lexical check of wording, not of model behavior.")
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
