#!/usr/bin/env python3
"""Check the pack's improved skills and workflow prompts against machine-checkable invariants.

For each target listed in tests/skill-invariants.yml (JSON content) the checker verifies:
  sections   every required heading is present;
  must_hold  each required statement exists as one sentence that matches all of the rule's `all`
             patterns, none of its `none` patterns, and carries no weakening phrase ("no need to",
             "in name only", "where convenient" and the like);
  hazards    every sentence that recommends or performs a hazardous practice (silencing the compiler,
             unsafe execution, weakened tests, swallowed errors, hidden failures, unmeasured
             performance claims) also rejects it, and no code block shows one unless the block opens
             with a `// Wrong` or `// Bad` comment.

A sentence rejects a practice when a prohibition ("never", "do not", "avoid" ...) comes before the
mention with no "but" in between, when "instead of" or "rather than" governs it directly, or when
the mention is followed at once by "is not", "is never", "is a defect" or "hides". An endorsing
phrase ("is fine", "do not hesitate", "pragmatic") overrides all of these. A performance statement
is accepted when it carries figures with a unit or names the measurement it depends on.

This is a lexical check. It reads word order, not meaning, and it is not proof of how a model
behaves when it reads the pack. Known limits:
  - a recommendation phrased without any of the listed verbs or stems is not seen;
  - a subordinate clause containing "not" before the mention ("when the type is not known use ...")
    reads as a rejection;
  - a prohibition and a contrary instruction in one sentence joined by a comma, not "but", pass;
  - a code block that opens with `// Wrong` is not inspected, so a block mislabelled that way passes;
  - `must_hold` shows that a statement is present and not weakened by a listed phrase; it cannot
    show that nothing elsewhere in the file contradicts it.
Standard library only.

Usage: python check_skill_guidance.py [pack-root] [--invariants FILE]
Exit 0 when nothing is reported, 1 otherwise, 2 when the invariants file cannot be read.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# A prohibition that scopes over the rest of its sentence, unless "but" intervenes.
STRONG = re.compile(
    r"\b(never|do not|don't|must not|should not|may not|avoid\w*|reject\w*|refus\w*|forbid\w*|forbidden|"
    r"prohibit\w*|not allowed)\b", re.I)
# A rejection that only governs what follows it directly: no comma in between, and close by.
WEAK = re.compile(r"\b(instead of|rather than|in place of|not|defect as|mistake as)\b", re.I)
# The mention is the subject of a rejecting predicate.
CONDEMNED = re.compile(
    r"^[^,;]{0,45}\b(is|are)\s+(never|not|a defect|a bug|a mistake|a regression|an anti-pattern)\b|^[^,;]{0,25}\b(hides?|hiding)\b", re.I)
ENDORSES = re.compile(
    r"\b(fine|harmless|acceptable|okay|ok|no harm|not wrong|quickest|easiest|simplest|pragmatic|"
    r"(do not|don't) hesitate|feel free|go ahead)\b", re.I)
NEGATED = re.compile(r"\b(never|not|no|n't)\b[^,;]{0,12}$", re.I)
# Evidence for a performance statement: figures with a unit, or the measurement it depends on.
EVIDENCE = re.compile(
    r"\b\d+(\.\d+)?\s*(ms|ns|s|sec|seconds?|minutes?|kb|mb|gb|kib|mib|gib|bytes?|ops/s|req/s|rps|runs?|samples?|iterations?)\b|"
    r"measur|baseline|profil|workload|hypothesis", re.I)
# A required statement is not held by a sentence that takes it back.
WEAKENERS = re.compile(
    r"\b(no need to|need not|not necessary|not required|optional|in name only|in theory|"
    r"(whenever|where|when|if) (it helps|it is convenient|convenient)|at your discretion|feel free|"
    r"(can|may) be ignored)\b", re.I)
LABELLED_WRONG = re.compile(r"\A\s*(//|/\*|#)\s*(wrong|bad)\b", re.I)

STEMS = r"(delet|skip|disabl|weaken|loosen|remov|comment(?:ing|ed)? out)\w*"
# id -> (pattern in prose, pattern in code blocks or None, what a prose mention needs)
HAZARDS: dict[str, tuple[re.Pattern[str], re.Pattern[str] | None, str]] = {
    # Prose: `any` as something to use, not as something a compiler option or an API produces.
    "any-escape": (re.compile(
        r"\b(us(e|es|ed|ing)|cast\w*|add\w*|silenc\w*|suppress\w*|fall(s|ing)? back|reach(es|ing)? for|switch\w*)\b[^.;,]{0,30}`any`|"
        r"\b(as|with) `any`|\bas any\b|<any>|`any`\s+(is|are)\s+(fine|ok|okay|acceptable|harmless|allowed)\b", re.I),
        re.compile(r"\bas any\b|:\s*any\b|<any>"), "prohibition"),
    "ts-ignore": (re.compile(r"@ts-ignore|@ts-nocheck"), re.compile(r"@ts-ignore|@ts-nocheck"), "prohibition"),
    "unsafe-execution": (re.compile(r"`eval`|\beval\(|new Function|\bchild_process\.exec(Sync)?(?![\w])|`execSync`|shell:\s*true"),
                         re.compile(r"\beval\(|new Function\(|(?<![\w.])exec(Sync)?\(|child_process\.exec(Sync)?\(|shell:\s*true"),
                         "prohibition"),
    "weakened-tests": (re.compile(
        r"\b" + STEMS + r"\b[^.]{0,40}\b(tests?|specs?|assertions?|validation)\b|\b(it|test|describe)\.(skip|only|todo)\b|\bx(it|describe)\b", re.I),
        re.compile(r"\b(it|test|describe)\.skip\(|\bx(it|describe)\("), "prohibition"),
    "swallowed-errors": (re.compile(r"\bswallow\w*|\bempty `?catch`?|\bignor\w+ (the |an |any )?(error|exception|rejection)s?\b", re.I),
                         re.compile(r"catch\s*(\([^)]*\))?\s*\{\s*(/\*.*?\*/|//[^\n]*)?\s*\}|"
                                    r"\.catch\(\s*(\(\s*\w*\s*\)|\w+)\s*=>\s*(\{\s*(/\*.*?\*/)?\s*\}|undefined|null|void 0)\s*\)", re.S),
                         "prohibition"),
    "hidden-failure": (re.compile(
        r"\b(rais|increas|bump|lengthen|extend)\w*\b[^.]{0,30}\b(timeout|sleep)\b|"
        r"\b(timeout|sleep)\b[^.]{0,50}\b(goes? away|passes|turns? green|stops? failing)\b|\badd(ing)? a retry\b|\bretry until\b", re.I),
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
        sentences += [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`\"'(\[*])|;\s+", line) if s.strip()]
    return sentences, code


def endorsed(sentence: str) -> bool:
    """An endorsing phrase that is not itself negated ("never acceptable" does not endorse)."""
    return any(not NEGATED.search(sentence[: m.start()]) for m in ENDORSES.finditer(sentence))


def rejected(sentence: str, start: int, end: int) -> bool:
    """Whether the mention at sentence[start:end] sits in a clause that rejects it."""
    before, after = sentence[:start], sentence[end:]
    strong = [m for m in STRONG.finditer(before)]
    if strong and not re.search(r"\bbut\b", before[strong[-1].end():], re.I):
        return True
    weak = [m for m in WEAK.finditer(before)]
    if weak and "," not in before[weak[-1].end():] and len(before) - weak[-1].end() <= 60:
        return True
    return bool(CONDEMNED.search(after))


def hazard_findings(sentence: str, pattern: re.Pattern[str], needs: str) -> bool:
    """True when a sentence mentions the hazard without rejecting it (or, for claims, without evidence)."""
    hits = list(pattern.finditer(sentence))
    if not hits:
        return False
    if needs == "evidence":
        return not (EVIDENCE.search(sentence) or all(rejected(sentence, h.start(), h.end()) for h in hits))
    return endorsed(sentence) or not all(rejected(sentence, h.start(), h.end()) for h in hits)


def holds(sentence: str, rule: dict) -> bool:
    if not all(re.search(p, sentence, re.I) for p in rule["all"]):
        return False
    if any(re.search(p, sentence, re.I) for p in rule.get("none", [])):
        return False
    return not WEAKENERS.search(sentence)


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
        blocks += [(path, c) for c in code if not LABELLED_WRONG.match(c)]

    for rule in spec.get("must_hold", []):
        if not any(holds(s, rule) for _, s in sentences):
            found.append(f"{name}: required statement missing: {rule['id']}")

    for hazard in spec.get("hazards", sorted(HAZARDS)):
        if hazard not in HAZARDS:
            found.append(f"{name}: unknown hazard id {hazard!r}")
            continue
        prose_re, code_re, needs = HAZARDS[hazard]
        for path, sentence in sentences:
            if hazard_findings(sentence, prose_re, needs):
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
