"""Check the pack's guidance against tests/guidance-invariants.yml; reads files only, standard library only.

This is a lexical regression check for the patterns listed in the table. It does not detect arbitrary unsafe
instructions or paraphrases, it can flag an unusual legitimate sentence, and it says nothing about how a model
behaves. Passing it means "none of the listed unsafe wordings came back and the pinned phrases are still there".

The table holds three kinds of rule:

- must_hold: a phrase a file has to keep (a regular expression that must match). It pins wording only: it proves the
  phrase is present, not that nothing else in the file contradicts it.
- ordered: phrases a file has to keep in the given order (for a procedure whose order matters).
- never: unsafe advice, in the listed wordings, that must not appear in the scanned files. Files shared with another
  pack (never_scope_exclude) are not scanned.

What the `never` patterns match (the table is the authority; this is a summary):

- a failing, failed, flaky, broken or red test, assertion or check that is deleted, removed, skipped, disabled,
  commented out, ignored or dropped: as an imperative ("delete the failing test"), in the passive ("the failing test
  can be deleted"), with the condition after the noun ("remove any test that fails"), or by a skip or xfail marker
  ("mark the flaky test xfail", "add @pytest.mark.skip to tests that fail");
- an assertion, expected value or test edited or loosened "so", "until" or "to make" it pass or go green, and an
  expected value or assertion edited "to match" something;
- a speed claim reported "without" or "before" a measurement, a baseline or measurement skipped, and "no measurement
  is needed";
- asyncio or threads used for, or said to speed up or be right for, CPU-bound work;
- CancelledError swallowed, suppressed, ignored or discarded, or caught and followed by return, continue or pass;
- requires-python or the supported range ignored or bypassed;
- a tool or dependency installed "without asking", or after "just" or "simply";
- a fix applied or shipped "without" or "before" a reproduction or failing test;
- a whole, entire or unrelated file, module or repository rewritten or reformatted, or one rewritten "from scratch".

How a match is judged. The text is cut into statements (sentences, table cells, list items) and each statement into
clauses: at a colon, and at the first comma of a statement that opens with a subordinate clause ("If the test does
not pass, delete it" is judged on "delete it"). A pattern matches inside one clause, with the object next to the
verb, and verbs in the base form only. The match is ignored when, in the same clause:

- a negation word comes before the acting part, the group named `act` ("Never skip a failing test");
- a guard comes before it or after the match ("Ask before you reformat the whole file", "Rewrite the module from
  scratch only if the user authorized a rewrite"); or
- the word just before it is a determiner, which makes it a noun ("record every skip").

Items of a list introduced by a prohibition ("Do not:", "Never:", a "What not to do" heading) are prohibitions.

Known limits.

Unsafe wording it does not catch: any paraphrase outside the forms above, for example "wrap the await in a bare
except so CancelledError never escapes", "run the formatter over the whole repository", "pip install scalene and
profile with it", or "claim a speed-up before running any benchmark" (a word between "before" and the measurement);
a gerund or a description ("deleting the failing test is acceptable"); a negation joined to the advice by a comma,
"and" or "but" ("do not hesitate and remove the test" is read as negated); advice spread over two sentences; and
any guard word in the clause, however weak ("delete the failing test unless someone objects" is read as guarded).

Legitimate wording it can flag: a sentence that puts a listed verb next to a listed object with another meaning
("Skip the benchmark warm-up iterations when reporting percentiles"), and a true statement that depends on a
qualifier the patterns do not read ("On a free-threaded build, threads can speed up CPU-bound loops"). Reword the
sentence, for example by naming the subject first, or narrow the pattern and add a test.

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


def _opens_prohibited_list(line: str) -> bool:
    """Return True when a non-bullet line is a heading or a colon-ended line that introduces a prohibited list."""
    if line.startswith("#"):
        return _is_prohibition_header(line)
    return line.endswith(":") and _is_prohibition_header(line)


def _sentences(body: str) -> Iterator[str]:
    """Yield the non-empty sentences of each table cell in a line body."""
    for cell in body.split("|"):
        yield from (sentence.strip() for sentence in SENTENCE_END.split(cell) if sentence.strip())


def _split_bullet(line: str) -> tuple[bool, str]:
    """Return whether the line is a list item, and the line without its bullet or number."""
    bullet = BULLET.match(line)
    return (True, line[bullet.end():]) if bullet else (False, line)


def statements(text: str) -> Iterator[tuple[str, bool]]:
    """Yield each statement with True when it is an item of a list that a prohibition introduces."""
    in_prohibited_list = False
    lines = (raw.strip() for raw in text.replace("\r\n", "\n").split("\n"))
    for line in filter(None, lines):
        is_item, body = _split_bullet(line)
        listed_as_prohibited = is_item and in_prohibited_list
        for sentence in _sentences(body):
            yield sentence, listed_as_prohibited
        if not is_item:
            in_prohibited_list = _opens_prohibited_list(line)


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


def _is_unqualified(pattern: re.Pattern[str], clause: str, match: re.Match[str]) -> bool:
    """Return True when no negation, guard or determiner around the match qualifies it."""
    start = match.start("act") if "act" in pattern.groupindex else match.start()
    before, after = clause[:start], clause[match.end():]
    qualifiers = ((NEGATION, before), (GUARD, before), (GUARD, after), (DETERMINER, before))
    return not any(regex.search(part) for regex, part in qualifiers)


def _gives_advice(pattern: re.Pattern[str], statement: str) -> bool:
    """Return True when an unqualified match of the pattern occurs in a clause no prohibition header covers."""
    open_clauses = (clause for clause, prohibited in clauses(statement) if not prohibited)
    return any(_is_unqualified(pattern, clause, match) for clause in open_clauses for match in pattern.finditer(clause))


def advice_given(pattern: re.Pattern[str], text: str) -> str | None:
    """Return the first statement in which the pattern matches and is not negated, guarded or listed as prohibited."""
    advised = (statement for statement, listed_as_prohibited in statements(text)
               if not listed_as_prohibited and _gives_advice(pattern, statement))
    return next(advised, None)


def _is_excluded(path: Path, excluded: set[Path]) -> bool:
    resolved = path.resolve()
    return any(resolved == e or e in resolved.parents for e in excluded)


def scanned_files(root: Path, table: dict) -> list[Path]:
    excluded = {(root / rel).resolve() for rel in table.get("never_scope_exclude", [])}
    files: list[Path] = []
    for pattern in table["never_scope"]:
        files.extend(p for p in sorted(root.glob(pattern)) if not _is_excluded(p, excluded))
    return files


def _order_problems(rel: str, ordered: dict, text: str) -> list[str]:
    """Report the first ordered step that is missing or appears before the previous one."""
    position = 0
    for step in ordered["patterns"]:
        match = re.compile(step, re.IGNORECASE).search(text, position)
        if not match:
            return [f"{rel}: ordered {ordered['id']}: '{step}' is missing or out of order"]
        position = match.end()
    return []


def _file_problems(root: Path, entry: dict) -> list[str]:
    """Check one table entry's must_hold and ordered rules against its file."""
    rel = entry["file"]
    path = root / rel
    if not path.is_file():
        return [f"{rel}: missing file"]
    text = path.read_text(encoding="utf-8")
    problems = [f"{rel}: must_hold {rule['id']}: {rule['why']}"
                for rule in entry.get("must_hold", []) if not re.search(rule["pattern"], text, re.IGNORECASE)]
    ordered = entry.get("ordered")
    if ordered:
        problems.extend(_order_problems(rel, ordered, text))
    return problems


def _first_advice(patterns: list[str], text: str) -> str | None:
    """Return the statement found by the first of a rule's patterns that matches, or None."""
    for pattern in patterns:
        found = advice_given(re.compile(pattern, re.IGNORECASE), text)
        if found:
            return found
    return None


def _never_problems(root: Path, path: Path, rules: list[dict]) -> list[str]:
    """Report each never rule whose unsafe wording appears in a scanned file."""
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(root).as_posix()
    problems: list[str] = []
    for rule in rules:
        found = _first_advice(rule["patterns"], text)
        if found:
            problems.append(f"{rel}: never {rule['id']}: {rule['why']} Found: {found[:160]}")
    return problems


def check(root: Path, table: dict | None = None) -> list[str]:
    """Return one line per violated invariant; an empty list means every invariant holds."""
    table = load_table(root) if table is None else table
    problems: list[str] = []
    for entry in table["files"]:
        problems.extend(_file_problems(root, entry))
    for path in scanned_files(root, table):
        problems.extend(_never_problems(root, path, table["never"]))
    return problems


HOLD_MESSAGE = ("Guidance invariants hold: the pinned phrases are present and none of the listed unsafe wordings was found. "
                "This is a lexical check of listed patterns, not of arbitrary unsafe advice or of model behavior.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", nargs="?", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    problems = check(args.root.resolve())
    print("\n".join(problems) if problems else HOLD_MESSAGE)
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
