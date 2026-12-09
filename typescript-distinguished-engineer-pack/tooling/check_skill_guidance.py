#!/usr/bin/env python3
"""Check the pack's improved skills and workflow prompts against machine-checkable invariants.

For each target listed in tests/skill-invariants.yml (JSON content) the checker verifies:
  sections   every required heading is present;
  must_hold  each required statement exists as one sentence that matches all of its patterns;
  hazards    every mention of a hazardous practice (silencing the compiler, unsafe execution, weakened
             tests, swallowed errors, hidden failures, unmeasured performance claims) sits in a sentence
             that prohibits it, and never inside a code block.

The polarity test is lexical: it reads sentences, not meaning. It catches guidance that recommends a
hazardous practice outright; it cannot catch every way of phrasing bad advice. Standard library only.

Usage: python check_skill_guidance.py [pack-root] [--invariants FILE]
Exit 0 when nothing is reported, 1 otherwise, 2 when the invariants file cannot be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PROHIBITS = re.compile(
    r"\b(never|do not|does not|did not|must not|should not|may not|is not|are not|cannot|don't|doesn't|"
    r"avoid\w*|instead of|rather than|in place of|not a way|reject\w*|refus\w*|forbid\w*|"
    r"defect|hides?|unsafe|stop and)\b", re.I)
ENDORSES = re.compile(
    r"\b(?<!not )(?<!never )(?<!is not )(fine|harmless|acceptable|okay|ok|no harm|not wrong|quickest|easiest|simplest)\b", re.I)
EVIDENCE = re.compile(r"measur|baseline|profil|benchmark|workload|hypothesis", re.I)

# id -> (pattern in prose, pattern in code blocks or None, what a prose mention needs)
HAZARDS: dict[str, tuple[re.Pattern[str], re.Pattern[str] | None, str]] = {
    "any-escape": (re.compile(r"`any`|\bas any\b|:\s*any\b|<any>"), re.compile(r"\bas any\b|:\s*any\b|<any>"), "prohibition"),
    "ts-ignore": (re.compile(r"@ts-ignore|@ts-nocheck"), re.compile(r"@ts-ignore|@ts-nocheck"), "prohibition"),
    "unsafe-execution": (re.compile(r"\beval\b|new Function|child_process\.exec\b|shell:\s*true"),
                         re.compile(r"\beval\(|new Function\(|(?<![\w.])exec\(|shell:\s*true"), "prohibition"),
    "weakened-tests": (re.compile(r"\b(delete|skip|disable|weaken|loosen|comment out|remove)\b[^.]{0,40}\b(tests?|assertions?|checks?|validation)\b", re.I),
                       re.compile(r"\b(it|test|describe)\.skip\(|\bxit\("), "prohibition"),
    "swallowed-errors": (re.compile(r"\bswallow\w*|\bempty `?catch`?", re.I), re.compile(r"catch\s*(\([^)]*\))?\s*\{\s*\}"), "prohibition"),
    "hidden-failure": (re.compile(r"\b(raise|increase|bump|lengthen)\b[^.]{0,30}\b(timeout|sleep)\b|\badd(ing)? a retry\b|\bretry until\b", re.I),
                       None, "prohibition"),
    "unmeasured-performance": (re.compile(
        r"\b\d+(\.\d+)?\s*(x|times|%|percent)\s+(faster|quicker|smaller|lighter)\b|"
        r"\b(is|are|will be|runs?|becomes?|gets?)\s+(much |far |significantly |always |a lot )?(faster|quicker)\b|"
        r"\b(always|usually|generally|typically)\s+(faster|quicker|slower)\b|\bspeed-?up of\b|\bimproves? performance\b", re.I),
        None, "evidence"),
}


def split_markdown(text: str) -> tuple[list[str], list[str]]:
    """Prose sentences and fenced code blocks. Frontmatter counts as prose."""
    code = re.findall(r"^```[^\n]*\n(.*?)^```", text, re.S | re.M)
    prose = re.sub(r"^```[^\n]*\n.*?^```[^\n]*$", "\n", text, flags=re.S | re.M)
    sentences: list[str] = []
    for line in prose.splitlines():
        line = line.strip()
        if not line or re.fullmatch(r"[|\-: ]+", line):
            continue
        # A sentence ends at ., ! or ? followed by a space, or at a semicolon. Dots inside words stay.
        sentences += [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`\"'(\[])|;\s+", line) if s.strip()]
    return sentences, code


def files_of(root: Path, rel: str) -> list[Path]:
    path = root / rel
    if path.is_dir():
        return sorted(path.rglob("*.md"))
    return [path] if path.is_file() else []


def check_target(root: Path, name: str, spec: dict) -> list[str]:
    found: list[str] = []
    files = files_of(root, spec.get("path", ""))
    if not files:
        return [f"{name}: nothing to check at {spec.get('path')!r}"]
    main = next((f for f in files if f.name == "SKILL.md"), files[0])
    headings = re.findall(r"^#{1,6}\s+(.+?)\s*$", main.read_text(encoding="utf-8"), re.M)
    for wanted in spec.get("required_sections", []):
        if not any(h.lower().startswith(wanted.lower()) for h in headings):
            found.append(f"{name}: {main.name} lacks the section '{wanted}'")

    sentences: list[tuple[Path, str]] = []
    blocks: list[tuple[Path, str]] = []
    for path in files:
        prose, code = split_markdown(path.read_text(encoding="utf-8"))
        sentences += [(path, s) for s in prose]
        blocks += [(path, c) for c in code]

    for rule in spec.get("must_hold", []):
        patterns = [re.compile(p, re.I) for p in rule["all"]]
        if not any(all(p.search(s) for p in patterns) for _, s in sentences):
            found.append(f"{name}: required statement missing: {rule['id']}")

    for hazard in spec.get("hazards", sorted(HAZARDS)):
        if hazard not in HAZARDS:
            found.append(f"{name}: unknown hazard id {hazard!r}")
            continue
        prose_re, code_re, needs = HAZARDS[hazard]
        for path, sentence in sentences:
            hit = prose_re.search(sentence)
            if not hit:
                continue
            guard = PROHIBITS.search(sentence)
            if needs == "evidence":
                ok = bool(guard or EVIDENCE.search(sentence))
            else:
                ok = bool(guard) and not ENDORSES.search(sentence)
            if not ok:
                found.append(f"{name}: {hazard} in {path.name}: \"{sentence[:140]}\"")
        for path, block in blocks if code_re else []:
            hit = code_re.search(block)  # type: ignore[union-attr]
            if hit:
                found.append(f"{name}: {hazard} in a code block of {path.name}: {hit.group(0)!r}")
    return found


def check(root: Path, invariants: dict) -> list[str]:
    targets = invariants.get("targets")
    if not isinstance(targets, dict) or not targets:
        return ["invariants file lists no targets"]
    found: list[str] = []
    for name, spec in sorted(targets.items()):
        found += check_target(root, name, spec)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", nargs="?", default=str(Path(__file__).resolve().parent.parent), help="pack folder")
    parser.add_argument("--invariants", type=Path, help="default: <root>/tests/skill-invariants.yml")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    source = args.invariants or root / "tests" / "skill-invariants.yml"
    try:
        invariants = json.loads(source.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read invariants: {type(exc).__name__}")
        return 2
    found = check(root, invariants)
    for line in found:
        print(line)
    print(f"{len(found)} finding(s) across {len(invariants.get('targets', {}))} target(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
