#!/usr/bin/env python3
"""Lexical regression check for the pack's improved skills and workflow prompts.

It looks for a fixed list of word patterns. It does not detect arbitrary unsafe instructions or
paraphrases of the listed ones, it does not understand meaning, and it is not evidence of how a model
behaves when it reads the pack. Its use is to stop the listed wording from regressing unnoticed.

For each target in tests/skill-invariants.yml (JSON content) it checks three things.

sections   Every required heading is present.

must_hold  Each rule is satisfied by one sentence that matches all of the rule's `all` patterns, none
           of its `none` patterns, and none of these weakening phrases: "no need to", "need not", "not
           necessary", "not required", "optional", "in name only", "in theory", "whenever/where/when/if
           it helps, convenient, possible or practical", "at your discretion", "feel free", "if/when
           you have time", "time permitting", "can/may be ignored". This pins wording. It cannot see a
           contradiction in another sentence or elsewhere in the file: "Preserve behaviour only if you
           have time." passes when a later sentence still carries the required words.

hazards    A sentence or code block that matches one of the forms below is reported unless the
           sentence rejects the form. Nothing outside this list is looked for.
  any-escape        prose: use, cast, add, silence, suppress, fall back, reach for or switch followed
                    within 30 characters by `any` in backticks; "as `any`"; "with `any`"; "as any";
                    "<any>"; "`any` is fine/ok/acceptable/harmless/allowed". Code: `as any`, `: any`, `<any>`.
  ts-ignore         `@ts-ignore` or `@ts-nocheck`, prose and code.
  double-assertion  "as unknown as" or "double assertion" in prose; `as unknown as` in code.
  ts-expect-error   prose: `@ts-expect-error` in a sentence with none of "reason", "why", "link", "report",
                    or with a word for getting a build through ("go away", "green", "pass", "compile",
                    "build", "move on", "silence", "quick", "for now"). Code: the directive with nothing
                    after it on its line. A sentence about a "type test" or "type-level test" is accepted,
                    because there the directive asserts that a line must not compile.
  unsafe-execution  `eval` in backticks, `eval(`, `new Function`, `child_process.exec` or `.execSync`,
                    `execSync` in backticks, `shell: true`; in code also a bare `exec(` or `execSync(`.
  weakened-tests    a word starting delet, skip, disabl, weaken, loosen, remov or "comment out" followed
                    within 40 characters by test, spec, assertion or validation; `it/test/describe`
                    `.skip`, `.only`, `.todo`; `xit`, `xdescribe`. Code: `.skip(`, `xit(`, `xdescribe(`.
  swallowed-errors  "swallow...", "empty catch", "ignore the/an/any error, exception or rejection".
                    Code: a `catch` block that is empty or holds only a comment; `.catch(() => {})`,
                    or one returning `undefined`, `null` or `void 0`.
  hidden-failure    raise, increase, bump, lengthen or extend followed within 30 characters by timeout
                    or sleep; timeout or sleep followed by "goes away", "passes", "turns green" or "stops
                    failing"; "add a retry"; "retry until". Prose only.
  unmeasured-performance  "N x/times/%/percent faster, quicker, smaller or lighter"; "is/are/will be/
                    runs/becomes/gets (much, far, significantly, always) faster or quicker"; "always/
                    usually/generally/typically faster, quicker or slower"; "speed-up of"; "improves
                    performance". Accepted with a figure and a unit, or with "measur...", "baseline",
                    "profil...", "workload" or "hypothesis" in the sentence. Prose only.

Not matched at all, among others: non-null assertions (`x!`), lowering or turning off `strict` or
another compiler option, excluding files from type-checking, `as` casts other than the two above,
`Function` constructors under another name, `vm` module calls, deleting a test file, `--no-verify`,
and any recommendation that avoids the listed verbs and stems.

A sentence rejects a form when:
  - "never", "do not", "don't", "must not", "should not", "may not", "avoid...", "reject...",
    "refus...", "forbid...", "prohibit..." or "not allowed" comes before it in the same clause. A colon
    or "but" ends the clause. "never mind" and "do not waste/bother/worry/hesitate/fear/overthink" are
    idioms, not prohibitions;
  - "instead of", "rather than", "in place of", "not", "defect as" or "mistake as" comes before it with
    no comma, colon or "but" in between and within 60 characters;
  - it follows "finds", "found", "flags", "detects", "why" or "whether" directly;
  - it is followed within its clause by "is/are not, never, a defect, a bug, a mistake, a regression,
    an anti-pattern" or by "hides", or later in the sentence by "is/are not/never acceptable, allowed,
    permitted, a fix, a solution, an option" or by "so/and/then reject, revert or fix it".
An endorsing word that is not negated overrides a rejection: fine, harmless, acceptable, okay, ok, no
harm, not wrong, not a problem, no problem, quickest, easiest, simplest, pragmatic, do not hesitate,
feel free, go ahead.
A code block that opens with a `// Wrong` or `// Bad` comment is not inspected.

Known wrong results, kept because fixing them needs more than word patterns:
  - "not" in a subordinate clause before the form reads as a rejection ("when the type is not known use ...");
  - a prohibition followed after a comma by a contrary instruction passes ("Do not fix it, add ...");
  - a prohibition followed by a colon and a list of forms is reported ("Do not use any of these: ...");
  - a justification word next to a careless `@ts-expect-error` passes ("add it because ...; report later");
  - a code block mislabelled `// Wrong` passes;
  - a sentence that describes a form without recommending it can be reported when none of the
    rejection shapes above fits.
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

# A prohibition that scopes over the rest of its clause: up to a colon or a "but". Idioms that only
# sound like one ("never mind", "do not waste time", "do not bother") are not prohibitions.
IDIOM = r"(?!\s+(?:mind|waste|bother|worry|hesitate|be afraid|fear|overthink)\b)"
STRONG = re.compile(
    r"\b((?:never|do not|don't)" + IDIOM + r"|must not|should not|may not|avoid\w*|reject\w*|refus\w*|forbid\w*|forbidden|"
    r"prohibit\w*|not allowed)\b", re.I)
CLAUSE_BREAK = re.compile(r"\bbut\b|:\s", re.I)
# The mention is named as something found or questioned, not recommended: "finds `as any`", "why `it.skip`".
OBSERVED_WORDS = {"find", "finds", "found", "flag", "flags", "flagged", "detect", "detects", "why", "whether"}
OBSERVED = re.compile(r"\b(\w+)\s+(?:(?:an?|the)\s+)?[`/ ]*$", re.I)


def observed(before: str) -> bool:
    """The text before the mention ends with one of OBSERVED_WORDS, optionally followed by a, an or the."""
    return any(m.group(1).lower() in OBSERVED_WORDS for m in OBSERVED.finditer(before))


# The sentence goes on to say what to do about the mention.
REMEDY = re.compile(r"\b(so|and|then)\s+(reject|revert|fix)\s+(it|them|that)\b", re.I)
# A `@ts-expect-error` is accepted only with its justification, and never as a way to get a build through.
JUSTIFIED = re.compile(r"\b(reason|why|link|report\w*)\b", re.I)
TYPE_TEST = re.compile(r"\btype(-level)? tests?\b", re.I)  # where the directive asserts that a line must not compile
EXPEDIENT = re.compile(r"\b(go(es)? away|green|pass(es)?|compiles?|builds?|move on|silenc\w*|quick\w*|for now)\b", re.I)
# A rejection that only governs what follows it directly: no comma in between, and close by.
WEAK = re.compile(r"\b(instead of|rather than|in place of|not|defect as|mistake as)\b", re.I)
# The mention is the subject of a rejecting predicate.
CONDEMNED = re.compile(
    r"^[^,;]{0,45}\b(is|are)\s+(never|not|a defect|a bug|a mistake|a regression|an anti-pattern)\b|"
    r"^[^;]{0,90}\b(is|are)\s+(never|not)\s+(an?\s+)?(acceptable|allowed|permitted|a fix|a solution|an option)\b|"
    r"^[^,;]{0,25}\b(hides?|hiding)\b", re.I)
ENDORSES = re.compile(
    r"\b(fine|harmless|acceptable|okay|ok|no harm|not wrong|not a problem|no problem|quickest|easiest|simplest|pragmatic|"
    r"(do not|don't) hesitate|feel free|go ahead)\b", re.I)
NEGATED = re.compile(r"\b(never|not|no|n't)\b[^,;]{0,12}$", re.I)
# Evidence for a performance statement: figures with a unit, or the measurement it depends on.
EVIDENCE = re.compile(
    r"\b\d+(\.\d+)?\s*(ms|ns|s|sec|seconds?|minutes?|kb|mb|gb|kib|mib|gib|bytes?|ops/s|req/s|rps|runs?|samples?|iterations?)\b|"
    r"measur|baseline|profil|workload|hypothesis", re.I)
# A required statement is not held by a sentence that takes it back.
WEAKENERS = re.compile(
    r"\b(no need to|need not|not necessary|not required|optional|in name only|in theory|"
    r"(whenever|where|when|if) (it helps|it is convenient|convenient|possible|practical)|at your discretion|feel free|"
    r"(only )?(if|when) (you have|there is) time|when time allows|time permitting|(can|may) be ignored)\b", re.I)
LABELLED_WRONG = re.compile(r"\A\s*(//|/\*|#)\s*(wrong|bad)\b", re.I)

STEMS = r"(delet|skip|disabl|weaken|loosen|remov|comment(?:ing|ed)? out)\w*"
# id -> (pattern in prose, pattern in code blocks or None, what a prose mention needs)
# The three ways prose names a swallowed error, joined into one pattern.
SWALLOWED_ERRORS = (
    r"\bswallow\w*",  # swallow, swallowed, swallowing
    r"\bempty `?catch`?",  # an empty catch
    r"\bignor\w+ (?:the |an |any )?(?:error|exception|rejection)s?\b",  # ignore the error, ignoring rejections
)
HAZARDS: dict[str, tuple[re.Pattern[str], re.Pattern[str] | None, str]] = {
    # Prose: `any` as something to use, not as something a compiler option or an API produces.
    "any-escape": (re.compile(
        r"\b(us(e|es|ed|ing)|cast\w*|add\w*|silenc\w*|suppress\w*|fall(s|ing)? back|reach(es|ing)? for|switch\w*)\b[^.;,]{0,30}`any`|"
        r"\b(as|with) `any`|\bas any\b|<any>|`any`\s+(is|are)\s+(fine|ok|okay|acceptable|harmless|allowed)\b", re.I),
        re.compile(r"\bas any\b|:\s*any\b|<any>"), "prohibition"),
    "ts-ignore": (re.compile(r"@ts-ignore|@ts-nocheck"), re.compile(r"@ts-ignore|@ts-nocheck"), "prohibition"),
    "double-assertion": (re.compile(r"\bas unknown as\b|\bdouble assertion\b", re.I), re.compile(r"\bas unknown as\b"), "prohibition"),
    # In code, a `@ts-expect-error` with nothing after it on the line carries no reason.
    "ts-expect-error": (re.compile(r"@ts-expect-error"), re.compile(r"@ts-expect-error[ \t]*(\*/)?[ \t]*$", re.M), "justification"),
    "unsafe-execution": (re.compile(r"`eval`|\beval\(|new Function|\bchild_process\.exec(Sync)?(?![\w])|`execSync`|shell:\s*true"),
                         re.compile(r"\beval\(|new Function\(|(?<![\w.])exec(Sync)?\(|child_process\.exec(Sync)?\(|shell:\s*true"),
                         "prohibition"),
    "weakened-tests": (re.compile(
        r"\b" + STEMS + r"\b[^.]{0,40}\b(?:(?:test|spec|assertion)s?|validation)\b"
        r"|\b(?:(?:it|test|describe)\.(?:skip|only|todo)|xit|xdescribe)\b", re.I),
        re.compile(r"\b(it|test|describe)\.skip\(|\bx(it|describe)\("), "prohibition"),
    "swallowed-errors": (re.compile("|".join(SWALLOWED_ERRORS), re.I),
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


def _weak_gap_rejects(gap: str) -> bool:
    """A weak rejection governs the mention only when it is close by and no comma or clause break intervenes."""
    return "," not in gap and len(gap) <= 60 and not CLAUSE_BREAK.search(gap)


def rejected(sentence: str, start: int, end: int) -> bool:
    """Whether the mention at sentence[start:end] sits in a clause that rejects it."""
    before, after = sentence[:start], sentence[end:]
    strong = list(STRONG.finditer(before))
    if strong and not CLAUSE_BREAK.search(before[strong[-1].end():]):
        return True
    weak = list(WEAK.finditer(before))
    if weak and _weak_gap_rejects(before[weak[-1].end():]):
        return True
    return bool(observed(before) or CONDEMNED.search(after) or REMEDY.search(after))


def _all_rejected(sentence: str, hits: list[re.Match[str]]) -> bool:
    return all(rejected(sentence, h.start(), h.end()) for h in hits)


def _lacks_evidence(sentence: str, hits: list[re.Match[str]]) -> bool:
    """A performance claim is reported unless it carries evidence or every mention is rejected."""
    return not (EVIDENCE.search(sentence) or _all_rejected(sentence, hits))


def _lacks_justification(sentence: str, hits: list[re.Match[str]]) -> bool:
    """A `@ts-expect-error` is reported unless rejected, in a type test, or justified without expedience."""
    if _all_rejected(sentence, hits) or TYPE_TEST.search(sentence):
        return False
    return endorsed(sentence) or bool(EXPEDIENT.search(sentence)) or not JUSTIFIED.search(sentence)


def _lacks_rejection(sentence: str, hits: list[re.Match[str]]) -> bool:
    """Any other hazard is reported when endorsed or when some mention is not rejected."""
    return endorsed(sentence) or not _all_rejected(sentence, hits)


# What a prose mention needs (the third HAZARDS field) -> the test that reports it as a finding.
JUDGES = {"evidence": _lacks_evidence, "justification": _lacks_justification}


def hazard_findings(sentence: str, pattern: re.Pattern[str], needs: str) -> bool:
    """True when a sentence mentions the hazard without rejecting it (or, for claims, without evidence)."""
    hits = list(pattern.finditer(sentence))
    if not hits:
        return False
    return JUDGES.get(needs, _lacks_rejection)(sentence, hits)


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


def section_findings(name: str, files: list[Path], spec: dict) -> list[str]:
    """Required headings missing from the target's SKILL.md (or its first file)."""
    main = next((f for f in files if f.name == "SKILL.md"), files[0])
    headings = [h.lower() for h in re.findall(r"^#{1,6}\s+(.+?)\s*$", main.read_text(encoding="utf-8"), re.M)]
    return [f"{name}: {main.name} lacks the section '{wanted}'"
            for wanted in spec.get("required_sections", [])
            if not any(h.startswith(wanted.lower()) for h in headings)]


def collect(files: list[Path]) -> tuple[list[tuple[Path, str]], list[tuple[Path, str]]]:
    """Prose sentences and inspectable code blocks of every file, each paired with its file."""
    sentences: list[tuple[Path, str]] = []
    blocks: list[tuple[Path, str]] = []
    for path in files:
        prose, code = split_markdown(path.read_text(encoding="utf-8"))
        sentences += [(path, s) for s in prose]
        blocks += [(path, c) for c in code if not LABELLED_WRONG.match(c)]
    return sentences, blocks


def rule_findings(name: str, spec: dict, sentences: list[tuple[Path, str]]) -> list[str]:
    """Required statements that no sentence holds."""
    return [f"{name}: required statement missing: {rule['id']}"
            for rule in spec.get("must_hold", [])
            if not any(holds(s, rule) for _, s in sentences)]


def code_findings(name: str, hazard: str, code_re: re.Pattern[str], blocks: list[tuple[Path, str]]) -> list[str]:
    found: list[str] = []
    for path, block in blocks:
        hit = code_re.search(block)
        if hit:
            found.append(f"{name}: {hazard} in a code block of {path.name}: {hit.group(0)!r}")
    return found


def hazard_report(name: str, hazard: str, sentences: list[tuple[Path, str]], blocks: list[tuple[Path, str]]) -> list[str]:
    """Findings for one hazard id: unknown ids, unrejected prose mentions, then matching code blocks."""
    if hazard not in HAZARDS:
        return [f"{name}: unknown hazard id {hazard!r}"]
    prose_re, code_re, needs = HAZARDS[hazard]
    found = [f"{name}: {hazard} in {path.name}: \"{sentence[:140]}\""
             for path, sentence in sentences if hazard_findings(sentence, prose_re, needs)]
    if code_re is not None:
        found += code_findings(name, hazard, code_re, blocks)
    return found


def check_target(root: Path, name: str, spec: dict) -> list[str]:
    files = files_of(root, spec.get("path", ""))
    if not files:
        return [f"{name}: nothing to check at {spec.get('path')!r}"]
    found = section_findings(name, files, spec)
    sentences, blocks = collect(files)
    found += rule_findings(name, spec, sentences)
    for hazard in spec.get("hazards", sorted(HAZARDS)):
        found += hazard_report(name, hazard, sentences, blocks)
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
