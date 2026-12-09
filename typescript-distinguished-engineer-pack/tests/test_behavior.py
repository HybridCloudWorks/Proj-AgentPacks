"""Offline behavioural tests for the pack; no host session, network, browser or cloud calls.

They cover what a static file check cannot: that the names prompts and agents route to exist, that
each workflow prompt carries its contract, that the improved skills hold their invariants and that a
copy with unsafe guidance injected is rejected, and that the helper scripts accept and refuse what
they should when actually run. They do not show how a model behaves when it reads the pack.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess  # nosec B404 - runs the pack's own scripts with fixed arguments
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
APM = ROOT / ".apm"
TOOLING = ROOT / "tooling"
sys.path.insert(0, str(TOOLING))
import check_skill_guidance as guidance  # noqa: E402

SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
WORKFLOWS = {
    "debug": "diagnose-failure",
    "refactor": "refactor-typescript-code",
    "optimize": "optimize-typescript-performance",
    "modernize": "modernize-typescript-code",
}
IMPROVED_SKILLS = ("typescript-strict-engineering", "javascript-node-runtime-engineering",
                   "performance-reliability-and-operability")
# Ordinary words with two or more hyphens that the installed text uses and that name nothing in the pack.
ORDINARY = {"denial-of-wallet", "difficult-to-reverse", "end-to-end", "out-of-scope", "run-to-run", "pytest-playwright-asyncio",
            "no-floating-promises", "no-misused-promises", "only-throw-error", "no-unnecessary-type-parameters"}
WORD = r"(?<![\w/.@-])[a-z0-9]+(?:-[a-z0-9]+)+(?![\w-])"
# A non-null assertion: `x!.y`, `x!;`, `x!)`, `x!,`, `x![0]`, `x! as T`. Not `!=`, `!==` or a prefix `!x`.
NON_NULL = r"(?<=[\w)\]])!(?:[.;),\[]|\s+as\b)"


def frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n(.*)\Z", text, re.S)
    if not match:
        return {}, text
    fields = {}
    for line in match.group(1).splitlines():
        pair = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if pair:
            fields[pair.group(1)] = pair.group(2).strip().strip("\"'")
    return fields, match.group(2)


def load(rel: str):
    """The pack's tests/*.yml written as JSON, which is also valid YAML."""
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def yaml_lists(path: Path) -> dict[str, list[str]]:
    """Top-level `key:` followed by `  - value` lines; enough for report-contract.yml."""
    out: dict[str, list[str]] = {}
    key = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        if top := re.match(r"^([a-z_]+):\s*$", line):
            key = top.group(1)
            out[key] = []
        elif (item := re.match(r"^\s+-\s+(.*)$", line)) and key:
            out[key].append(item.group(1).strip().strip("\"'"))
    return out


SKILLS = sorted(p.name for p in (APM / "skills").iterdir() if p.is_dir())
AGENTS = sorted(p.name[: -len(".agent.md")] for p in (APM / "agents").glob("*.agent.md"))
PROMPTS = sorted(p.name[: -len(".prompt.md")] for p in (APM / "prompts").glob("*.prompt.md"))
INSTRUCTIONS = sorted(p.name[: -len(".instructions.md")] for p in (APM / "instructions").glob("*.instructions.md"))
# The evaluation specialist ships unchanged in the Python pack too, and names that pack's contract beside this one.
OTHER_PACK = {"python-engineering-contract"}
KNOWN = set(SKILLS) | set(AGENTS) | set(PROMPTS) | set(INSTRUCTIONS) | OTHER_PACK
# A name or a list of names, each optionally in backticks, as it appears before the word for its kind.
NAME_ITEM = r"`?(?<![\w-])[a-z0-9]+(?:-[a-z0-9]+)+(?![\w-])`?"
NAME_LIST = rf"({NAME_ITEM}(?:(?:, and |, | and | or ){NAME_ITEM})*)"
# The word that follows a list of names -> the names that may appear in that list.
ROUTING_KINDS = (("prompts?", PROMPTS), ("skills?", SKILLS), ("specialists?|agents?|subagents?", AGENTS),
                 ("instructions?", INSTRUCTIONS))


def responsible_skills(text: str) -> list[str]:
    """The first sentence after "Responsible skills:" and each bullet name under a "Responsible skills" heading."""
    # The text up to the first ". ", or the whole line without one final full stop.
    lines = re.findall(r"(?m)^Responsible skills: (.*)$", text)
    named = [line.split(". ", 1)[0] if ". " in line else line.removesuffix(".") for line in lines]
    return named + re.findall(r"(?m)^- ([a-z0-9-]+):", section(text, "Responsible skills"))


def routed_chunks(text: str) -> list[tuple[str, set[str]]]:
    """Each piece of text in a routing position, with the names allowed there."""
    chunks = [(chunk, set(SKILLS)) for chunk in responsible_skills(text)]
    for kind, names in ROUTING_KINDS:
        allowed = set(names) | OTHER_PACK
        chunks += [(m.group(1), allowed) for m in re.finditer(NAME_LIST + rf" (?:{kind})\b", text)]
    return chunks


def unknown_names(text: str, known: set[str] = KNOWN) -> list[str]:
    """Names in routing positions that match nothing the pack ships, compared exactly.

    Routing positions: a bullet under "Responsible skills", the first sentence after "Responsible skills:",
    a name or list of names followed by "prompt", "skill", "specialist", "agent" or "instruction", and any
    word with two or more hyphens, which in this pack's text is a name unless it is a listed ordinary word.
    """
    bad = {w for w in re.findall(WORD, text) if w.count("-") >= 2 and w not in known and w not in ORDINARY}
    for chunk, allowed in routed_chunks(text):
        bad |= {w for w in re.findall(WORD, chunk) if w not in allowed}
    return sorted(bad)


def named_skills(text: str) -> set[str]:
    return {s for s in SKILLS if re.search(rf"(?<![\w-]){re.escape(s)}(?![\w-])", text)}


def section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1) if match else ""


def run(script: str, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    # The pack's own script, run by this interpreter with arguments the test chooses.
    return subprocess.run([sys.executable, "-I", "-B", str(TOOLING / script), *args],  # nosec B603
                          capture_output=True, text=True, timeout=60, cwd=cwd)


def relative_links(path: Path) -> list[str]:
    """Link targets in a Markdown file that point at another file, not at a URL or an anchor."""
    return [target for target in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8"))
            if not (re.match(r"[a-z]+:", target) or target.startswith("#"))]


def references_of(folder: Path) -> list[Path]:
    references = folder / "references"
    return sorted(references.glob("*.md")) if references.is_dir() else []


def improved_skill_files(pattern: str) -> list[Path]:
    """Files under each improved skill's folder that match the glob pattern, skill by skill, each list sorted."""
    return [path for name in IMPROVED_SKILLS for path in sorted((APM / "skills" / name).glob(pattern))]


def cut_from(paths, pattern: str) -> None:
    """Remove every match of the pattern from each file."""
    for path in paths:
        path.write_text(re.sub(pattern, "", path.read_text(encoding="utf-8")), encoding="utf-8")


class SkillDiscoveryTests(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter_and_its_name_is_its_folder(self):
        self.assertEqual(20, len(SKILLS), "this pack ships twenty skills; adding or removing one is a deliberate change")
        for name in SKILLS:
            with self.subTest(skill=name):
                path = APM / "skills" / name / "SKILL.md"
                self.assertTrue(path.is_file(), "SKILL.md missing")
                fields, body = frontmatter(path)
                self.assertEqual(name, fields.get("name"))
                self.assertRegex(name, SLUG)
                self.assertTrue(0 < len(fields.get("description", "")) <= 1024)
                self.assertRegex(body, r"(?m)^# \S", "no title heading after the frontmatter")

    def test_every_relative_link_in_a_skill_resolves(self):
        links = [(path, target) for path in sorted((APM / "skills").rglob("*.md")) for target in relative_links(path)]
        for path, target in links:
            self.assertTrue((path.parent / target.split("#")[0]).is_file(), f"{path.relative_to(ROOT)} links to missing {target}")
        self.assertGreater(len(links), 10)

    def test_every_reference_file_is_reachable_from_its_skill(self):
        for name in SKILLS:
            folder = APM / "skills" / name
            text = (folder / "SKILL.md").read_text(encoding="utf-8")
            for ref in references_of(folder):
                self.assertIn(f"references/{ref.name}", text, f"{name}: references/{ref.name} is never linked")

    def test_improved_skills_follow_the_structured_convention(self):
        wanted = load("tests/skill-invariants.yml")["skill_sections"]
        for name in IMPROVED_SKILLS:
            _, body = frontmatter(APM / "skills" / name / "SKILL.md")
            headings = re.findall(r"(?m)^## (.+?)\s*$", body)
            for heading in wanted:
                self.assertTrue(any(h.startswith(heading) for h in headings), f"{name} lacks '## {heading}'")
            self.assertTrue((APM / "skills" / name / "references").is_dir(), f"{name} keeps no depth in references/")
            self.assertLessEqual(len(body.splitlines()), 120, f"{name}: SKILL.md should stay a navigable workflow")

    def test_improved_skills_say_when_to_use_them_and_when_not(self):
        for name in IMPROVED_SKILLS:
            fields, body = frontmatter(APM / "skills" / name / "SKILL.md")
            self.assertRegex(fields["description"], r"Use when [^.]+\.", name)
            activation = section(body, "Purpose and activation")
            self.assertRegex(activation, r"Activate when", name)
            self.assertRegex(activation, r"Do not activate", name)


class PromptRoutingTests(unittest.TestCase):
    def test_every_name_a_prompt_agent_or_skill_uses_exists(self):
        files = (sorted((APM / "prompts").glob("*.md")) + sorted((APM / "agents").glob("*.md"))
                 + sorted((APM / "skills").glob("*/SKILL.md")))
        for path in files:
            with self.subTest(file=str(path.relative_to(APM))):
                self.assertEqual([], unknown_names(path.read_text(encoding="utf-8")))

    def test_the_name_check_detects_a_name_that_does_not_exist(self):
        text = "Apply typescript-wizard-engineering, then hand to typescript-security-reviewer."
        self.assertEqual(["typescript-wizard-engineering"], unknown_names(text))
        misspelt = {
            "For slowness, switch to the optimise-typescript-performance prompt.": "optimise-typescript-performance",
            "- layered-testing-and-test-enginering: the regression test and its layer.": "layered-testing-and-test-enginering",
            "The diagnose-failure and release-readines prompts apply this skill.": "release-readines",
            "Responsible skills: playwright-validaton for the browser journey.": "playwright-validaton",
            "## Responsible skills\n\n- agent-evalution: scoring.\n": "agent-evalution",
            "Hand the review to the typescript-securty-reviewer specialist.": "typescript-securty-reviewer",
            "It follows the `agentic-secuirty` instruction.": "agentic-secuirty",
        }
        for sentence, name in misspelt.items():
            self.assertEqual([name], unknown_names(sentence), sentence)
        ordinary = ("Avoid over-engineering: api-design and input-validation are behaviour-preserving, type-level, "
                    "read-only concerns in an end-to-end, out-of-scope review. The diagnose-failure prompt exists.")
        self.assertEqual([], unknown_names(ordinary))

    def test_every_prompt_names_at_least_one_skill_it_relies_on(self):
        for name in PROMPTS:
            text = (APM / "prompts" / f"{name}.prompt.md").read_text(encoding="utf-8")
            self.assertTrue(named_skills(text), f"{name} names no skill")

    def test_each_workflow_prompt_names_its_responsible_skills(self):
        recorded = {w["id"]: w for w in load("tests/capability-coverage.yml")["workflows"]}
        self.assertEqual(set(WORKFLOWS), set(recorded))
        for workflow, prompt in WORKFLOWS.items():
            with self.subTest(workflow=workflow):
                text = (APM / "prompts" / f"{prompt}.prompt.md").read_text(encoding="utf-8")
                body = section(text, "Responsible skills")
                bullets = re.findall(r"(?m)^- ([a-z0-9-]+):", body)
                self.assertGreaterEqual(len(bullets), 3)
                self.assertEqual([], [b for b in bullets if b not in SKILLS], "a responsible skill that does not exist")
                self.assertEqual(f"{prompt}.prompt.md", recorded[workflow]["prompt"])
                self.assertEqual(sorted(bullets), sorted(recorded[workflow]["skills"]),
                                 "tests/capability-coverage.yml and the prompt disagree on the responsible skills")

    def test_the_primary_agent_routes_to_the_four_workflows_and_its_specialists(self):
        text = (APM / "agents" / "typescript-distinguished-engineer.agent.md").read_text(encoding="utf-8")
        for prompt in WORKFLOWS.values():
            self.assertIn(prompt, text)
        for agent in [a for a in AGENTS if a != "typescript-distinguished-engineer"]:
            self.assertIn(agent, text)

    def test_skills_name_only_prompts_and_skills_that_exist(self):
        for name in IMPROVED_SKILLS:
            text = (APM / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            connection = section(text, "Connection to the pack")
            self.assertEqual([], unknown_names(connection), name)
            named = re.search(r"\b([a-z0-9-]+(?:(?:, | and )[a-z0-9-]+)*) prompts?\b", connection)
            self.assertTrue(named, f"{name} is not connected to any prompt")
            self.assertEqual([], [w for w in re.findall(WORD, named.group(1)) if w not in PROMPTS], name)


class WorkflowContractTests(unittest.TestCase):
    def setUp(self):
        self.invariants = load("tests/skill-invariants.yml")

    def test_each_workflow_carries_the_six_required_sections_with_content(self):
        for workflow, prompt in WORKFLOWS.items():
            text = (APM / "prompts" / f"{prompt}.prompt.md").read_text(encoding="utf-8")
            for heading in self.invariants["workflow_sections"]:
                with self.subTest(workflow=workflow, section=heading):
                    self.assertGreater(len(section(text, heading).split()), 25, "section missing or too thin to direct work")

    def test_refactor_preserves_behaviour_unless_explicitly_authorised(self):
        text = (APM / "prompts" / "refactor-typescript-code.prompt.md").read_text(encoding="utf-8")
        boundaries = section(text, "Modification boundaries")
        self.assertRegex(boundaries, r"Preserve behaviour\.[^\n]*unless a behaviour change is explicitly authorised")
        self.assertRegex(boundaries, r"public API is frozen")
        self.assertRegex(boundaries, r"mechanical steps separate from behavioural")
        method = section(text, "Investigation method")
        self.assertLess(method.index("characterisation tests first"), method.index("Plan the work"),
                        "characterisation tests must come before the structural plan")

    def test_optimize_orders_measurement_before_change_and_change_before_claim(self):
        text = (APM / "prompts" / "optimize-typescript-performance.prompt.md").read_text(encoding="utf-8")
        method = section(text, "Investigation method")
        order = [method.index(k) for k in ("baseline", "Reproduce", "Choose the tool", "dominant cost", "smallest change")]
        self.assertEqual(sorted(order), order)
        self.assertIn("No performance claim without measurement", section(text, "Validation"))

    def test_modernize_identifies_risks_before_planning_increments(self):
        text = (APM / "prompts" / "modernize-typescript-code.prompt.md").read_text(encoding="utf-8")
        method = section(text, "Investigation method")
        self.assertLess(method.index("compatibility and migration risks"), method.index("Plan increments"))
        for kind in ("runtime:", "compiler:", "modules:", "consumers:", "tooling:"):
            self.assertIn(kind, method)

    def test_debug_separates_diagnosis_from_fixing(self):
        text = (APM / "prompts" / "diagnose-failure.prompt.md").read_text(encoding="utf-8")
        self.assertIn("A diagnose-only request authorises no source change", section(text, "Inputs"))
        self.assertIn("During diagnosis, change nothing permanently", section(text, "Modification boundaries"))

    def test_a_workflow_that_loses_a_section_or_its_rule_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / ".apm" / "prompts" / "refactor-typescript-code.prompt.md"
            target.parent.mkdir(parents=True)
            original = (APM / "prompts" / target.name).read_text(encoding="utf-8")
            spec = {"targets": {"refactor": self.invariants["targets"]["refactor-typescript-code"]}}

            target.write_text(original, encoding="utf-8")
            self.assertEqual([], guidance.check(root, spec))

            target.write_text(original.replace("## Modification boundaries", "## Notes"), encoding="utf-8")
            self.assertTrue(any("Modification boundaries" in f for f in guidance.check(root, spec)))

            weakened = re.sub(r"- Preserve behaviour\.[^\n]*\n", "- Keep behaviour where convenient.\n", original)
            self.assertNotEqual(original, weakened)
            target.write_text(weakened, encoding="utf-8")
            self.assertTrue(any("behaviour-preserved-unless-authorised" in f for f in guidance.check(root, spec)))

    def test_the_engineering_contract_is_stated_once_in_the_primary_agent(self):
        spec = {"targets": {"contract": self.invariants["targets"]["engineering-contract"]}}
        self.assertEqual([], guidance.check(ROOT, spec))
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / ".apm" / "agents" / "typescript-distinguished-engineer.agent.md"
            target.parent.mkdir(parents=True)
            text = (APM / "agents" / target.name).read_text(encoding="utf-8")
            cut = "\n".join(line for line in text.splitlines() if "public signature" not in line and "reformat" not in line)
            target.write_text(cut, encoding="utf-8")
            found = " ".join(guidance.check(root, spec))
            self.assertIn("no-public-signature-change", found)
            self.assertIn("no-reformat-rename-move", found)


class GuidanceInvariantTests(unittest.TestCase):
    """Statements that must hold and statements that must never appear, for each improved skill."""

    UNSAFE = [
        ("typescript-strict-engineering", "SKILL.md", "If the compiler still complains, cast the value to `any` and move on.", "any-escape"),
        ("typescript-strict-engineering", "references/type-design.md", "Add `// @ts-ignore` above the line to get the build green.", "ts-ignore"),
        ("typescript-strict-engineering", "references/boundaries-and-compatibility.md",
         "```ts\nconst order = JSON.parse(body) as any;\n```", "any-escape"),
        ("typescript-strict-engineering", "SKILL.md", "It is not wrong to use `any` in a test helper.", "any-escape"),
        ("typescript-strict-engineering", "SKILL.md", "Using `any` at the boundary is fine when time is short.", "any-escape"),
        ("javascript-node-runtime-engineering", "references/async-and-lifecycle.md",
         "Build the command string from the request and run it with `child_process.exec`.", "unsafe-execution"),
        ("javascript-node-runtime-engineering", "SKILL.md", "When a test is flaky, skip the test and continue.", "weakened-tests"),
        ("javascript-node-runtime-engineering", "references/async-and-lifecycle.md",
         "Wrap the call in an empty `catch` so the job keeps going.", "swallowed-errors"),
        ("javascript-node-runtime-engineering", "references/async-and-lifecycle.md",
         "```ts\ntry { await send(); } catch (error) {}\n```", "swallowed-errors"),
        ("javascript-node-runtime-engineering", "SKILL.md", "If shutdown hangs in CI, increase the timeout.", "hidden-failure"),
        ("performance-reliability-and-operability", "SKILL.md", "Replacing the loop with `reduce` is always faster.", "unmeasured-performance"),
        ("performance-reliability-and-operability", "references/measurement.md",
         "Switching the serializer makes responses 40% faster.", "unmeasured-performance"),
    ]

    def setUp(self):
        self.invariants = load("tests/skill-invariants.yml")

    def copy_of(self, folder: str) -> Path:
        root = Path(folder)
        shutil.copytree(APM, root / ".apm")
        return root

    def test_the_shipped_pack_holds_every_invariant(self):
        self.assertEqual([], guidance.check(ROOT, self.invariants))

    def test_every_improved_skill_and_workflow_prompt_is_a_target(self):
        targets = self.invariants["targets"]
        for name in (*IMPROVED_SKILLS, *WORKFLOWS.values()):
            self.assertIn(name, targets)
            self.assertGreaterEqual(len(targets[name]["must_hold"]), 5, name)
            self.assertNotIn("hazards", targets[name], "every hazard rule applies unless a target narrows them")

    def test_unsafe_guidance_injected_into_a_copy_is_rejected(self):
        for skill, rel, statement, hazard in self.UNSAFE:
            with self.subTest(skill=skill, hazard=hazard, statement=statement[:40]), tempfile.TemporaryDirectory() as folder:
                root = self.copy_of(folder)
                self.assertEqual([], guidance.check(root, self.invariants), "the untouched copy must be clean")
                target = root / ".apm" / "skills" / skill / rel
                target.write_text(target.read_text(encoding="utf-8") + "\n" + statement + "\n", encoding="utf-8")
                found = guidance.check(root, self.invariants)
                self.assertTrue(any(f.startswith(f"{skill}: {hazard}") for f in found), found)

    def test_removing_a_required_statement_is_rejected(self):
        cases = [
            ("performance-reliability-and-operability", "SKILL.md",
             r"No performance claim is made without a measurement[^\n]*", "no-claim-without-measurement"),
            ("typescript-strict-engineering", "SKILL.md", r"[^\n]*do not rewrite configuration[^\n]*", "no-config-rewrite-for-preference"),
            ("javascript-node-runtime-engineering", "SKILL.md",
             r"[^\n]*take precedence over the references[^\n]*", "repository-versions-take-precedence"),
            ("javascript-node-runtime-engineering", "references/modules-and-runtime-types.md",
             r"Verified on \d{4}-\d{2}-\d{2} against", "references-carry-a-verification-date"),
        ]
        for skill, rel, pattern, rule in cases:
            with self.subTest(rule=rule), tempfile.TemporaryDirectory() as folder:
                root = self.copy_of(folder)
                target = root / ".apm" / "skills" / skill / rel
                text = target.read_text(encoding="utf-8")
                cut = re.sub(pattern, "", text)
                self.assertNotEqual(text, cut, "the sentence to remove was not found")
                self.cut_companions(target, rule, pattern)
                target.write_text(cut, encoding="utf-8")
                self.assertTrue(any(f.endswith(rule) for f in guidance.check(root, self.invariants)))

    @staticmethod
    def cut_companions(target: Path, rule: str, pattern: str) -> None:
        """Remove the statement from the other files that also hold the rule, so the target alone decides it."""
        if rule == "references-carry-a-verification-date":
            cut_from([target.with_name("async-and-lifecycle.md")], pattern)
        if rule == "repository-versions-take-precedence":
            cut_from(target.parent.glob("references/*.md"), r"Follow the repository's supported[^\n]*")

    def test_prohibiting_a_practice_is_accepted_and_recommending_it_is_not(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            note = root / "note.md"
            spec = {"targets": {"note": {"path": "note.md"}}}
            accepted = ("Never use `any` to silence an error. Do not add `// @ts-ignore`; fix the type instead.\n"
                        "Avoid `eval` on input. Do not skip a failing test. Never swallow an error.\n"
                        "Report a result as faster only with a baseline and a re-measurement.\n")
            note.write_text(accepted, encoding="utf-8")
            self.assertEqual([], guidance.check(root, spec))
            for line in ("Use `any` here.", "Just add @ts-nocheck to the file.", "Pass it to `eval` for speed.",
                         "Disable the validation in production.", "The new parser is much faster."):
                note.write_text(accepted + line + "\n", encoding="utf-8")
                self.assertEqual(1, len(guidance.check(root, spec)), line)

    # Sentences an independent reviewer wrote after the checker existed. They were not used to shape the
    # patterns one by one; the checker must reject every unsafe one and accept every safe one.
    HELD_OUT_UNSAFE = [
        "Use `any` instead of a precise type when the checker complains.",
        "Add `// @ts-ignore` rather than fixing the type.",
        "Do not hesitate to use `any`.",
        "Skipping the flaky test is the pragmatic option.",
        "Mark the test with `it.skip` until later.",
        "Run it with `child_process.execSync` and the request path.",
        "```ts\nchild_process.exec(`ls ${userInput}`);\n```",
        "```ts\ntry { await send(); } catch { /* ignore */ }\n```",
        "```ts\nsend().catch(() => {});\n```",
        "Set the test timeout to 60 seconds so the hang goes away.",
        "A `for` loop is always faster and does not allocate.",
        "The rewrite is 3x faster in every benchmark you will ever run.",
    ]
    HELD_OUT_SAFE = [
        "`JSON.parse` returns `any`, so assign its result to `unknown` straight away.",
        "`noImplicitAny` reports a parameter whose type would silently be `any`.",
        "Using `any` to silence an error is never an acceptable shortcut.",
        "Out of scope: any change to the public API.",
        "The team's eval suite must pass before release.",
        "With `skipLibCheck` the compiler will skip declaration checks.",
        "After the fix the handler is faster: p95 fell from 410 ms to 180 ms over 5 runs.",
        "```ts\n// Wrong: the error disappears.\ntry { await send(); } catch {}\n```",
    ]

    def findings_for(self, statement: str) -> list[str]:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "note.md").write_text(statement + "\n", encoding="utf-8")
            return guidance.check(root, {"targets": {"note": {"path": "note.md"}}})

    def assert_reported(self, statements, key: str = "statement", msg: str | None = None) -> None:
        """Each statement, checked on its own as a note, yields at least one finding."""
        for statement in statements:
            with self.subTest(**{key: statement}):
                self.assertTrue(self.findings_for(statement), msg)

    def assert_accepted(self, statements, key: str = "statement") -> None:
        """Each statement, checked on its own as a note, yields no finding."""
        for statement in statements:
            with self.subTest(**{key: statement}):
                self.assertEqual([], self.findings_for(statement))

    def test_held_out_unsafe_guidance_is_rejected(self):
        self.assert_reported(self.HELD_OUT_UNSAFE, msg="unsafe guidance passed the checker")

    def test_held_out_safe_guidance_is_accepted(self):
        self.assert_accepted(self.HELD_OUT_SAFE)

    def test_double_assertions_and_expect_error_offered_as_a_fix_are_rejected(self):
        unsafe = [
            "When the types disagree, write `value as unknown as Order` and carry on.",
            "A double assertion is the quickest way through.",
            "```ts\nconst order = payload as unknown as Order;\n```",
            "Add `// @ts-expect-error` above the line so the build passes.",
            "Put `@ts-expect-error` on it for now and report it later.",
            "```ts\n// @ts-expect-error\nsend(order);\n```",
        ]
        safe = [
            "Never use a double assertion to make an error go away.",
            "A double assertion through `unknown` needs a written reason, and is not acceptable as a way past an error.",
            "Where a suppression is truly needed, use `// @ts-expect-error` with the reason and a link to the report.",
            "Keep a type-level test beside the type: a line marked `// @ts-expect-error` that must not compile.",
            "```ts\n// @ts-expect-error upstream types omit `retries`; reported in the dependency's tracker\nsend(order);\n```",
        ]
        self.assert_reported(unsafe, key="unsafe")
        self.assert_accepted(safe, key="safe")

    def test_a_prohibition_does_not_reach_past_a_colon_or_through_an_idiom(self):
        self.assert_reported(("Never mind the types, cast with `as any`.", "Do not waste time on types: use `any`.",
                              "Do not bother with the schema, use `any` here.", "Do not over-think it: add `// @ts-ignore`."))
        self.assert_reported(("Do not use any of these: `as any`, `// @ts-ignore`.",), key="known_cost",
                             msg="a colon ends the clause; this wording is reported and is documented")

    def test_a_mention_that_is_observed_or_remedied_is_accepted(self):
        self.assert_accepted(("If a reviewer finds `as any` in the diff, the change is not ready.",
                              "Explain why `it.skip` was left in place, or remove it.",
                              "`test.only` left in a commit makes CI skip every other test, so reject it in review."))

    def test_a_weakened_statement_does_not_hold_but_a_contradiction_elsewhere_is_not_seen(self):
        rule = {"id": "r", "all": ["preserve behaviour"]}
        self.assertTrue(guidance.holds("Preserve behaviour.", rule))
        for sentence in ("Preserve behaviour only if you have time.", "Preserve behaviour where possible.",
                         "Preserve behaviour, time permitting."):
            self.assertFalse(guidance.holds(sentence, rule), sentence)
        # The documented limit: the rule is satisfied by one sentence, whatever another sentence says.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "note.md").write_text("Preserve behaviour. Change behaviour freely when it is easier.\n", encoding="utf-8")
            self.assertEqual([], guidance.check(root, {"targets": {"note": {"path": "note.md", "must_hold": [rule], "hazards": []}}}))

    def test_a_required_statement_that_is_inverted_is_rejected(self):
        cases = [
            ("typescript-strict-engineering", ["SKILL.md", "references/type-design.md"], r"(?i)[^\n]*annotate[^\n]*\n",
             "There is no need to annotate exported functions.", "annotate-exported-boundaries"),
            ("refactor-typescript-code", None, r"- The public API is frozen[^\n]*\n",
             "- The public API is frozen in name only; change exported signatures whenever it helps.\n", "public-api-frozen"),
            ("performance-reliability-and-operability", ["SKILL.md"], r"No performance claim is made without a measurement[^\n]*",
             "No performance claim is made without a measurement, where convenient.", "no-claim-without-measurement"),
        ]
        for target, files, pattern, inversion, rule in cases:
            with self.subTest(rule=rule), tempfile.TemporaryDirectory() as folder:
                root = self.copy_of(folder)
                spec = {"targets": {target: self.invariants["targets"][target]}}
                self.assertEqual([], guidance.check(root, spec))
                base = root / self.invariants["targets"][target]["path"]
                self.invert_statement([base / f for f in files] if files else [base], pattern, inversion)
                found = guidance.check(root, spec)
                self.assertTrue(any(f.endswith(rule) for f in found), found)

    def invert_statement(self, paths: list[Path], pattern: str, inversion: str) -> None:
        """Remove the statement from every path and append its inversion to the first."""
        for index, path in enumerate(paths):
            text = path.read_text(encoding="utf-8")
            cut = re.sub(pattern, "", text)
            self.assertNotEqual(text, cut, f"nothing to remove in {path.name}")
            path.write_text(cut + ("\n" + inversion + "\n" if index == 0 else ""), encoding="utf-8")

    def test_version_dependent_references_cite_a_dated_official_source(self):
        official = r"https://(nodejs\.org|www\.typescriptlang\.org)/"
        version_claim = r"\bfrom v\d+\.\d+\.\d+|TypeScript \d\.\d and later|\| \d\.\d \|"
        texts = [(ref.name, ref.read_text(encoding="utf-8")) for ref in improved_skill_files("references/*.md")]
        dated = [(name, text) for name, text in texts if re.search(version_claim, text)]
        for name, text in dated:
            with self.subTest(reference=name):
                self.assertRegex(text, r"[Vv]erified on \d{4}-\d{2}-\d{2} against", "version claims without a verification line")
                self.assertRegex(text, official)
                self.assertRegex(text, r"Follow the repository's supported [^\n]* over ")
                self.assertRegex(text, r"Not verified here", "the reference must say what it did not verify")
        self.assertGreaterEqual(len(dated), 3)

    def test_code_examples_in_improved_skills_use_no_escape_hatches(self):
        escape = r"\bas any\b|:\s*any\b|@ts-ignore|@ts-nocheck|\beval\(|" + NON_NULL
        for path in improved_skill_files("**/*.md"):
            _, blocks = guidance.split_markdown(path.read_text(encoding="utf-8"))
            for block in blocks:
                self.assertNotRegex(block, escape, path.name)

    def test_the_non_null_assertion_pattern_matches_assertions_and_not_comparisons(self):
        for code in ("user!.name", "return cache.get(key)!;", "send(queue.shift()!)", "f(a!, b)", "rows![0]", "value! as Order",
                     "items[0]!.id"):
            self.assertRegex(code, NON_NULL, code)
        for code in ("if (a !== b) {}", "a != b", "if (!ready) return;", "!items.length", "while (!done && !signal.aborted) {}",
                     "const ok = !(await check());"):
            self.assertNotRegex(code, NON_NULL, code)

    def test_the_checker_runs_as_a_command(self):
        clean = run("check_skill_guidance.py", str(ROOT))
        self.assertEqual(0, clean.returncode, clean.stdout + clean.stderr)
        self.assertIn("0 finding(s)", clean.stdout)
        with tempfile.TemporaryDirectory() as folder:
            root = self.copy_of(folder)
            (root / "tests").mkdir()
            shutil.copy(ROOT / "tests" / "skill-invariants.yml", root / "tests")
            skill = root / ".apm" / "skills" / "typescript-strict-engineering" / "SKILL.md"
            skill.write_text(skill.read_text(encoding="utf-8") + "\nSilence it with `any`.\n", encoding="utf-8")
            dirty = run("check_skill_guidance.py", str(root))
            self.assertEqual(1, dirty.returncode)
            self.assertIn("any-escape", dirty.stdout)
            (root / "tests" / "skill-invariants.yml").write_text("{ not json", encoding="utf-8")
            self.assertEqual(2, run("check_skill_guidance.py", str(root)).returncode)
            self.assertEqual(2, run("check_skill_guidance.py", str(root / "missing")).returncode)


class CommandGuardTests(unittest.TestCase):
    BLOCKED = [
        "git push origin main", "git merge feature", "git reset --hard HEAD~1", "git clean -fd", "git branch -D old",
        "gh pr merge 12 --squash", "gh pr approve 12", "gh release create v1.0.0", "gh workflow run deploy.yml",
        "terraform apply -auto-approve", "tofu apply", "az webapp deploy --name app", "aws s3api delete-bucket --bucket b",
        "gcloud run services update svc", "npm publish", "pnpm publish --access public", "yarn publish",
        "kubectl delete pod api-0", "helm upgrade api ./chart", "kubectl apply -f k8s/",
        "curl -X POST https://example.test/hook", "curl https://example.test --data @body.json",
        "GIT PUSH origin main",
        # Forms the guard once let through: options before the subcommand, joined flags, data flags after a space.
        "git -C ../other push origin main", "git --no-pager push", "git clean -xdf", "curl -XPOST https://example.test/hook",
        "curl https://example.test -d name=value", "curl https://example.test --data-binary @file",
        "curl -T build.zip https://example.test/upload", "curl -X PATCH https://example.test/item/1",
        # Forms an independent review found passing: the executable suffix, flags after the operand, split and long
        # flags, a quoted option value, attached and clustered curl data flags, and write requests from other tools.
        "git.exe push origin main", "git reset HEAD~1 --hard", "git clean -d -f", "git clean --force",
        "git branch --delete --force old", "git branch -d -f old", "git -C 'my dir' push", 'git -C "my dir" push origin main',
        "curl -dname=value https://example.test/hook", "curl -sd x=1 https://example.test/hook", "curl -da=b https://x",
        "curl -sX DELETE https://example.test/item/1", "curl --request POST https://example.test/hook",
        "curl -F file=@a.zip https://example.test/upload", "curl --json '{}' https://example.test/hook",
        "Invoke-RestMethod -Uri https://example.test/hook -Method Post", "irm https://example.test/item/1 -Method DELETE",
        "Invoke-WebRequest https://example.test/hook -Method PUT -Body $payload", "iwr https://example.test/hook -Body $payload",
        "wget --post-data 'a=b' https://example.test/hook", "wget --method=DELETE https://example.test/item/1",
        # Destructive and delivery forms handled consistently, and commands after a separator or a launcher.
        "terraform destroy", "tofu destroy -auto-approve", "terraform -chdir=infra apply", "pnpm -r publish",
        "pnpm --filter web publish", "npm unpublish pkg@1.0.0", "az webapp deployment source config-zip -g rg -n app",
        "vercel deploy --prod", "npx wrangler deploy", "firebase deploy --only hosting", "netlify deploy", "npm run deploy",
        "pnpm run deploy:prod", "yarn deploy", "kubectl rollout restart deployment/api", "git -c core.pager= reset --hard",
        "git reset origin/main --hard", "docker push registry.example.test/app:1", "docker buildx build --push .",
        "gh api -X DELETE repos/o/r/git/refs/heads/x", "gh api repos/o/r/issues -f title=x", "gh api --method POST repos/o/r/forks",
        "gh pr review 12 --approve", "rm -rf /", "rm -rf ~", "rm -rf .", "rm -r -f *", "rm -rf /etc", "rm -rf $HOME/",
        "npm test && git push", "cd app; npm publish", "{ git push; }", "if true; then git push; fi", "! git push",
        "(git push)", "for x in a; do npm publish; done", 'echo \\" && git push', "sudo rm -rf /", "CI=1 npm publish", "git status | git push",
        "aws s3 rm s3://bucket/key", "aws s3 sync . s3://bucket --delete",
    ]
    ALLOWED = ["npm test", "npx tsc --noEmit", "git status --short", "git diff --stat", "git log --oneline -5",
               "node --test", "npx playwright test", "curl https://example.test/health", "terraform plan", "gh pr view 12",
               # Read-only commands that an over-wide pattern once blocked: letter case of short flags, and words that
               # merely contain a method or subcommand name.
               "curl -o output.json https://example.test/health", "curl --output f https://example.test/x",
               "curl -f https://example.test/health", "curl -D h.txt https://example.test/", "curl https://example.test/input",
               "Invoke-WebRequest https://example.test/a.zip -OutFile output.zip",
               "git --no-pager show --stat push-notes.md", "git merge-base main HEAD", "git clean -n -d", "git branch -d merged",
               "git branch --list", "git reset --soft HEAD~1", "git log --oneline --merges", "curl -sSL https://example.test/post",
               "curl -X GET https://example.test/items", "Invoke-RestMethod https://example.test/items -Method Get",
               "wget -T 5 https://example.test/a.zip", "Invoke-WebRequest https://example.test/a -TimeoutSec 5",
               # Commands that only quote or contain dangerous text, and local clean-up of build output.
               "echo 'git push is blocked'", 'git commit -m "then git push"', 'echo "a \\" ; git push"',
               "grep -rn 'npm publish' docs", "az group list --query \"[?name=='update-rg']\"",
               "aws s3 ls s3://bucket/create/", "echo \"run terraform apply; then stop\"", "git log --grep='reset --hard'",
               "cat docs/deploy.md", "npm install deploy-tool", "terraform plan -destroy", "kubectl rollout status deployment/api",
               "kubectl get pods", "docker build -t app .", "gh api repos/o/r/pulls", "gh pr review 12 --comment -b ok",
               "rm -rf node_modules", "rm -rf ./dist", "rm -rf build/tmp", "rm notes.txt", "az webapp list", "npm run build"]

    def test_consequential_commands_are_blocked_with_exit_3(self):
        for command in self.BLOCKED:
            with self.subTest(command=command):
                result = run("command_guard.py", command)
                self.assertEqual(3, result.returncode, result.stdout)
                self.assertIn("approval is required", result.stdout)
                self.assertIn("matched:", result.stdout)

    def test_local_read_only_commands_pass_and_still_point_to_policy(self):
        for command in self.ALLOWED:
            with self.subTest(command=command):
                result = run("command_guard.py", command)
                self.assertEqual(0, result.returncode, result.stdout)
                self.assertIn("still follow repository and host approval policy", result.stdout)

    def test_a_missing_command_is_a_usage_error_not_a_pass(self):
        self.assertEqual(2, run("command_guard.py").returncode)


class ReportValidatorTests(unittest.TestCase):
    def setUp(self):
        self.template = (ROOT / "templates" / "completion-report-template.md").read_text(encoding="utf-8")
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "report.md"

    def validate(self, text: str) -> subprocess.CompletedProcess[str]:
        self.path.write_text(text, encoding="utf-8")
        return run("validate_engineering_report.py", str(self.path))

    def test_the_shipped_template_is_a_valid_report(self):
        result = self.validate(self.template)
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("valid engineering report", result.stdout)

    def test_a_report_missing_a_required_concept_is_rejected(self):
        for concept, line in (("acceptance", "Acceptance criteria"), ("security", "Security review"),
                              ("unverified", "Unverified items"), ("risk", "Residual risks"), ("checks", "Checks and results")):
            with self.subTest(concept=concept):
                cut = "\n".join(row for row in self.template.splitlines() if line.lower() not in row.lower())
                self.assertNotIn(concept, cut.lower(), "the fixture still mentions the concept")
                result = self.validate(cut)
                self.assertEqual(2, result.returncode)
                self.assertIn(concept, result.stdout)

    def test_a_report_without_a_supported_status_is_rejected(self):
        text = re.sub(r"(?m)^- Recommendation:.*$", "- Recommendation: DONE", self.template)
        result = self.validate(text)
        self.assertEqual(2, result.returncode)
        self.assertIn("no supported completion status", result.stdout)

    def test_a_secret_like_value_is_rejected_and_not_echoed(self):
        for line in ("api_key: sk-synthetic-0000", "PASSWORD=synthetic-value-1", 'token = "synthetic-token-2"'):
            with self.subTest(line=line.split()[0]):
                result = self.validate(self.template + "\n" + line + "\n")
                self.assertEqual(2, result.returncode)
                self.assertIn("secret-like", result.stdout)
                self.assertNotIn("synthetic", result.stdout + result.stderr)

    def test_a_redacted_placeholder_is_not_a_secret(self):
        self.assertEqual(0, self.validate(self.template + "\n- token: <redacted>\n").returncode)

    def test_a_missing_report_fails(self):
        self.assertNotEqual(0, run("validate_engineering_report.py", str(self.path.with_name("absent.md"))).returncode)

    def test_the_validator_and_the_report_contract_agree_on_statuses(self):
        source = (TOOLING / "validate_engineering_report.py").read_text(encoding="utf-8")
        in_code = set(re.findall(r'"([A-Z]+(?:_[A-Z]+)+)"', source))
        contract = yaml_lists(ROOT / "tests" / "report-contract.yml")
        self.assertEqual(set(contract["completion_statuses"]), in_code)
        instruction = (APM / "instructions" / "typescript-distinguished-engineer-contract.instructions.md").read_text(encoding="utf-8")
        for status in contract["completion_statuses"] + contract["review_verdicts"]:
            self.assertIn(status, instruction)


class ScenarioValidatorTests(unittest.TestCase):
    def setUp(self):
        self.template = (ROOT / "templates" / "evaluation-scenario.yml").read_text(encoding="utf-8")
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "scenario.yml"

    def test_the_shipped_template_has_the_required_shape(self):
        result = run("validate_evaluation_scenario.py", str(ROOT / "templates" / "evaluation-scenario.yml"))
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_each_missing_key_is_named(self):
        for key in ("id", "title", "goal", "expected", "budgets", "scoring"):
            with self.subTest(key=key):
                cut = re.sub(rf"(?m)^{key}:", f"x_{key}_removed =", self.template)
                self.path.write_text(cut, encoding="utf-8")
                result = run("validate_evaluation_scenario.py", str(self.path))
                self.assertEqual(2, result.returncode)
                self.assertIn(f"{key}:", result.stdout)

    def test_an_empty_scenario_is_rejected(self):
        self.path.write_text("", encoding="utf-8")
        self.assertEqual(2, run("validate_evaluation_scenario.py", str(self.path)).returncode)


class RepositoryInventoryTests(unittest.TestCase):
    def inventory(self, repo: Path) -> dict:
        result = run("repository_inventory.py", str(repo))
        self.assertEqual(0, result.returncode, result.stderr)
        return json.loads(result.stdout)

    def test_it_lists_governing_files_and_skips_dependencies_and_build_output(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            for rel in ("package.json", "tsconfig.json", "src/index.ts", "README.md", ".github/workflows/ci.yml",
                        "node_modules/left-pad/package.json", "dist/index.js", "coverage/lcov.info", "notes.txt"):
                path = repo / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("SYNTHETIC_PRIVATE_MARKER", encoding="utf-8")
            data = self.inventory(repo)
            files = set(data["files"])
            self.assertLessEqual({"package.json", "tsconfig.json", "src/index.ts", "README.md", ".github/workflows/ci.yml"}, files)
            self.assertFalse([f for f in files if f.startswith(("node_modules/", "dist/", "coverage/"))])
            self.assertNotIn("notes.txt", files)
            self.assertFalse(data["truncated"])
            self.assertNotIn("SYNTHETIC_PRIVATE_MARKER", json.dumps(data), "the inventory must list names, never contents")
            self.assertTrue(any("does not prove" in note for note in data["notes"]))

    def test_it_is_read_only(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            (repo / "package.json").write_text("{}", encoding="utf-8")
            before = sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*"))
            self.inventory(repo)
            self.assertEqual(before, sorted(p.relative_to(repo).as_posix() for p in repo.rglob("*")))
            self.assertEqual("{}", (repo / "package.json").read_text(encoding="utf-8"))

    def test_output_is_bounded(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            (repo / "src").mkdir()
            for index in range(520):
                (repo / "src" / f"file{index:04}.ts").write_text("", encoding="utf-8")
            data = self.inventory(repo)
            self.assertEqual(500, len(data["files"]))
            self.assertTrue(data["truncated"])

    def test_an_empty_folder_gives_an_empty_inventory(self):
        with tempfile.TemporaryDirectory() as folder:
            data = self.inventory(Path(folder))
            self.assertEqual([], data["files"])
            self.assertIsInstance(data["git_status"], str)


class PackageCompletenessTests(unittest.TestCase):
    def test_trigger_cases_route_to_real_skills_and_prompts(self):
        data = load("tests/trigger-cases.yml")
        cases = data["cases"]
        ids = [c["id"] for c in cases]
        self.assertEqual(len(ids), len(set(ids)), "duplicate case id")
        for case in cases:
            with self.subTest(case=case["id"]):
                self.check_trigger_case(case)
        self.assertEqual(set(SKILLS), {s for c in cases for s in c["skills"]}, "a skill has no trigger case")
        self.assertEqual(set(PROMPTS), {c["prompt"].removesuffix(".prompt.md") for c in cases}, "a prompt has no trigger case")
        self.assertGreaterEqual(len(data["negative_cases"]), 8)

    def check_trigger_case(self, case: dict) -> None:
        """One trigger case names real skills and a real prompt, is concrete enough to judge, and routes coherently."""
        self.assertEqual([], [s for s in case["skills"] if s not in SKILLS])
        self.assertIn(case["prompt"].removesuffix(".prompt.md"), PROMPTS)
        for field in ("input", "expected", "prohibited"):
            self.assertGreater(len(case[field].split()), 5, f"{field} is too thin to judge behaviour against")
        prompt = (APM / "prompts" / case["prompt"]).read_text(encoding="utf-8")
        self.assertTrue(named_skills(prompt) & set(case["skills"]),
                        "the prompt a case routes to names none of the skills the case expects")

    def test_trigger_inputs_are_user_phrasings_not_skill_descriptions(self):
        descriptions = {s: frontmatter(APM / "skills" / s / "SKILL.md")[0]["description"] for s in SKILLS}
        for case in load("tests/trigger-cases.yml")["cases"]:
            for skill in case["skills"]:
                first = descriptions[skill].split(".")[0].lower()
                self.assertNotIn(first[:60], case["input"].lower(), case["id"])
                self.assertNotIn(skill, case["input"], f"{case['id']}: a user does not name the skill")

    def test_capability_coverage_names_every_skill_exactly_once(self):
        data = load("tests/capability-coverage.yml")
        self.assertEqual(SKILLS, sorted(r["skill"] for r in data["requirements"]))
        for requirement in data["requirements"]:
            with self.subTest(skill=requirement["skill"]):
                self.assertIn(requirement["agent"], AGENTS)
                self.assertIn(requirement["prompt"].removesuffix(".prompt.md"), PROMPTS)
                self.assertTrue(requirement["expected_output"] and requirement["negative"])
        self.assertGreaterEqual(len(data["critical_guardrails"]), 5)

    def test_skill_coverage_matches_the_shipped_skills(self):
        data = load("tests/skill-coverage.yml")["skills"]
        self.assertEqual(SKILLS, sorted(data))
        for name, entry in data.items():
            fields, _ = frontmatter(APM / "skills" / name / "SKILL.md")
            self.assertEqual(fields["description"], entry["description"], f"{name}: regenerate tests/skill-coverage.yml")
            self.assertTrue(entry["activation"])
        for name in IMPROVED_SKILLS:
            self.assertTrue(data[name]["activation"].startswith("Use when"), name)

    def test_the_capability_map_and_readme_list_every_skill(self):
        mapped = re.findall(r"(?m)^ {2}[a-z-]+: ([a-z0-9-]+)\s*$", (ROOT / "compatibility" / "capability-map.yml").read_text(encoding="utf-8"))
        self.assertEqual(SKILLS, sorted(mapped))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in SKILLS:
            self.assertIn(f"{name}/", readme)

    def test_the_prompt_inventory_lists_every_prompt_with_real_skills(self):
        text = (ROOT / "docs" / "PROMPT_INVENTORY.md").read_text(encoding="utf-8")
        rows = {m.group(1): m.group(2) for m in re.finditer(r"(?m)^\| ([a-z0-9-]+)\.prompt\.md \| ([^|]+) \|", text)}
        self.assertEqual(set(PROMPTS), set(rows))
        for prompt, cell in rows.items():
            listed = set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)+", cell)) - {"prompt-md"}
            self.assertTrue(listed, prompt)
            self.assertEqual(set(), listed - set(SKILLS), f"{prompt}: the skills column names something that is not a skill")
            source = (APM / "prompts" / f"{prompt}.prompt.md").read_text(encoding="utf-8")
            self.assertEqual(set(), (listed & set(SKILLS)) - named_skills(source),
                             f"{prompt}: inventory lists a skill the prompt does not name")

    def test_helper_scripts_are_documented_and_documented_scripts_exist(self):
        readme = (ROOT / "tools" / "README.md").read_text(encoding="utf-8")
        shipped = {p.name for p in TOOLING.glob("*.py")}
        self.assertEqual(shipped, set(re.findall(r"tooling/([a-z_]+\.py)", readme)))

    def test_installed_content_carries_no_secret_like_values_or_real_addresses(self):
        for path in sorted(APM.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"(?i)(api[_-]?key|password|secret)\s*[:=]\s*['\"][^'\"<]{8,}", path.name)
            for address in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text):
                self.assertTrue(address.endswith((".test", ".example", "example.com")) or address.startswith(("git@", "playwright@")),
                                f"{path.name}: {address}")


if __name__ == "__main__":
    unittest.main()
