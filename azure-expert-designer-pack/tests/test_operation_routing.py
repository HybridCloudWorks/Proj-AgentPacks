"""Routing of the seven diagram operations in this pack. Offline: standard library only.

The agent and the prompts are text, so these tests read the source files under `.apm/` and pin the phrases that
carry each rule: which prompt and skills serve CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT and REBUILD, that the
three editing operations use the targeted editor under an approved change manifest and the semantic diff and never
regenerate the file, that a review, an audit and an export leave the source alone, that a REBUILD needs the user's
explicit authorization wherever it is mentioned, and that the visual-quality skill is named wherever it applies.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / ".apm" / "agents" / "azure-expert-designer.agent.md"
PROMPTS = ROOT / ".apm" / "prompts"
VISUAL = "drawio-visual-quality-and-preservation"

# Operation -> the prompts that serve it. REBUILD has no prompt: the agent holds its rule.
ROUTES = {
    "CREATE": ("design-diagram-from-requirements", "derive-diagram-from-infrastructure", "model-azure-architecture-pattern"),
    "UPDATE": ("update-azure-diagram",),
    "REPAIR": ("repair-azure-drawio-xml",),
    "REFLOW": ("reflow-diagram-layout",),
    "REVIEW": ("review-azure-diagram", "audit-diagram-against-source"),
    "EXPORT": ("export-and-review-render",),
    "REBUILD": (),
}
EDIT_OPERATIONS = ("UPDATE", "REPAIR", "REFLOW")
READ_ONLY_OPERATIONS = ("REVIEW", "EXPORT")
# How each prompt says which operation it is.
SELF_NAMES = {
    "CREATE": "is a CREATE",
    "UPDATE": "This is an UPDATE",
    "REPAIR": "This is a REPAIR",
    "REFLOW": "This is a REFLOW",
    "REVIEW": "This is a REVIEW",
    "EXPORT": "This is an EXPORT",
}
# Operations and options of the targeted editor, and the files it takes. None belongs in a read-only prompt.
WRITE_TOKENS = ("edit_drawio.py", "--edits", "set_style", "set_geometry", "set_waypoints", "set_parent", "set_id",
                "move_cell", "decode_page", "add_root_cells", "--preflight")


def prompt(stem: str) -> str:
    return (PROMPTS / f"{stem}.prompt.md").read_text(encoding="utf-8")


def blocks(text: str) -> list[str]:
    """Paragraphs and list items, with the wrapped lines of a list item joined to its first line."""
    out: list[str] = []
    for line in text.splitlines():
        if line.startswith("  ") and out and out[-1].strip():
            out[-1] += " " + line.strip()
        else:
            out.append(line)
    return [b for b in out if b.strip()]


def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.;:])\s+", " ".join(text.split())) if s]


def last_workflow_step(text: str) -> str:
    section = text.split("## Workflow", 1)[1].split("\n## ", 1)[0]
    steps = [b for b in blocks(section) if re.match(r"\d+\. ", b)]
    return steps[-1]


class AgentRouting(unittest.TestCase):
    """The agent names each operation and says which prompt and skills handle it."""

    @classmethod
    def setUpClass(cls):
        cls.text = AGENT.read_text(encoding="utf-8")
        section = cls.text.split("\n## Operations\n", 1)[1].split("\n## ", 1)[0]
        cls.routes = {}
        for block in blocks(section):
            match = re.match(r"- ([A-Z]+): (.*)", block)
            if match:
                cls.routes[match.group(1)] = match.group(2)

    def test_every_operation_has_one_route(self):
        self.assertEqual(sorted(ROUTES), sorted(self.routes))

    def test_each_route_names_its_prompts_and_no_other(self):
        every = {stem for stems in ROUTES.values() for stem in stems}
        for operation, stems in ROUTES.items():
            named = set(re.findall(r"`([a-z0-9-]+)` (?:and `[a-z0-9-]+` )?prompts?", self.routes[operation]))
            named |= {s for s in every if f"`{s}`" in self.routes[operation]}
            with self.subTest(operation=operation):
                self.assertEqual(set(stems), named & every)

    def test_routed_prompts_exist_and_every_prompt_is_routed(self):
        shipped = sorted(p.name[: -len(".prompt.md")] for p in PROMPTS.glob("*.prompt.md"))
        self.assertEqual(shipped, sorted(stem for stems in ROUTES.values() for stem in stems))

    def test_create_route_chooses_the_mode_and_ends_with_validation(self):
        route = self.routes["CREATE"]
        for needle in (VISUAL, "before any layout", "drawio-core-generation", "write a new file", "scripts/check_visual.py"):
            self.assertIn(needle, route)
        self.assertLess(route.index(VISUAL), route.index("diagram-validation-and-evidence"))
        self.assertRegex(route, r"end with\s+`diagram-validation-and-evidence`")

    def test_update_route_is_targeted_editing_under_a_manifest(self):
        route = self.routes["UPDATE"]
        for needle in ("drawio-xml-authoring", "scripts/edit_drawio.py", "approved change manifest", "semantic diff",
                       "scripts/diff_drawio.py", "scripts/check_visual.py UPDATED --baseline ORIGINAL", "never regenerates"):
            self.assertIn(needle, route)

    def test_repair_route_touches_only_the_named_defects(self):
        route = self.routes["REPAIR"]
        for needle in ("only the cells of the defects the manifest names", "manifest", "semantic diff", "visual baseline"):
            self.assertIn(needle, route)

    def test_reflow_route_moves_only_named_cells_and_keeps_the_mode(self):
        route = self.routes["REFLOW"]
        for needle in ("moves only the cells the manifest names", "Every other cell keeps its geometry",
                       "every ID, edge and unnamed waypoint stays as it is", "keeps its layout mode"):
            self.assertIn(needle, route)

    def test_review_route_is_read_only_and_checks_visual_quality(self):
        route = self.routes["REVIEW"]
        for needle in ("Read-only", "no file is written or changed", "scripts/check_visual.py", "communication matrix",
                       "DETAILED", "`not stated`"):
            self.assertIn(needle, route)

    def test_export_route_never_writes_the_source(self):
        route = self.routes["EXPORT"]
        for needle in ("drawio-render-export-and-review", "never written", "separate output paths"):
            self.assertIn(needle, route)

    def test_rebuild_route_needs_explicit_authorization(self):
        route = self.routes["REBUILD"]
        for needle in ("no prompt performs one", "explicit authorization", "Never choose a REBUILD", "keep the original"):
            self.assertIn(needle, route)

    def test_no_write_tool_in_a_read_only_route(self):
        for operation in READ_ONLY_OPERATIONS:
            for token in WRITE_TOKENS + ("diff_drawio.py",):
                with self.subTest(operation=operation, token=token):
                    self.assertNotIn(token, self.routes[operation])

    def test_agent_keeps_its_standing_rules(self):
        for needle in ("Never infer a REBUILD", "A task on an existing diagram is an UPDATE unless the user names another operation",
                       "REVIEW and EXPORT never write the diagram", "never regenerate the file to clear a failure",
                       "Never route a change to an existing diagram through the build workflow",
                       "Never invent a protocol, a port or a direction"):
            self.assertIn(needle, self.text)


class PromptOperations(unittest.TestCase):
    """Each prompt says which operation it is, and only that one."""

    def test_each_prompt_names_its_operation(self):
        for operation, stems in ROUTES.items():
            for stem in stems:
                text = prompt(stem)
                with self.subTest(prompt=stem):
                    self.assertIn(SELF_NAMES[operation], text)
                    for other, phrase in SELF_NAMES.items():
                        if other != operation:
                            self.assertNotIn(phrase, text)


class CreatePrompts(unittest.TestCase):
    def test_mode_first_new_file_and_validation_last(self):
        for stem in ROUTES["CREATE"]:
            text = prompt(stem)
            with self.subTest(prompt=stem):
                for needle in (VISUAL, "scripts/check_visual.py --select-mode", "COMPACT, STANDARD or DETAILED",
                               "scripts/check_visual.py <file> --mode <mode>", "`--matrix`",
                               "Write a new file. Never write over an existing diagram from this prompt.",
                               "Write a protocol or a port on an edge only where"):
                    self.assertIn(needle, text)
                self.assertLess(text.index("--select-mode"), text.index("drawio-layout-and-composition"),
                                "the mode is chosen before layout")
                last = last_workflow_step(text)
                self.assertIn("diagram-validation-and-evidence", last)
                self.assertRegex(last, r"[Aa]fter the last edit")
                for token in WRITE_TOKENS:
                    self.assertNotIn(token, text, "a CREATE prompt never edits an existing diagram")


class EditPrompts(unittest.TestCase):
    def test_targeted_editor_manifest_and_semantic_diff(self):
        for operation in EDIT_OPERATIONS:
            for stem in ROUTES[operation]:
                text = prompt(stem)
                with self.subTest(prompt=stem):
                    for needle in ("drawio-xml-authoring", "scripts/edit_drawio.py", "--dry-run", "change manifest",
                                   "semantic diff", "scripts/diff_drawio.py --inventory", "--manifest <manifest>",
                                   "The approved change manifest", "Changing an existing diagram"):
                        self.assertIn(needle, text)
                    self.assertRegex(text, r"wait for approval|get the user's approval of it before the first write")
                    self.assertLess(text.index("--inventory"), text.index("scripts/edit_drawio.py"),
                                    "the inventory and the manifest come before the first edit")

    def test_regeneration_is_forbidden(self):
        for operation in EDIT_OPERATIONS:
            for stem in ROUTES[operation]:
                text = prompt(stem)
                with self.subTest(prompt=stem):
                    self.assertRegex(text, r"(?i)\b(never|do not) [^.]*\bregenerate\b")
                    self.assertRegex(text, r"(?i)\b(never|do not) [^.]*\brebuild\b")
                    for sentence in sentences(text):
                        if re.search(r"automatic layout|importer or converter", sentence):
                            self.assertRegex(sentence, r"\b(Never|never|Do not)\b", sentence)
                        if re.search(r"--layout|--normalize", sentence):
                            self.assertIn("never with `--layout` or `--normalize`", sentence)

    def test_visual_check_runs_against_the_baseline(self):
        for operation in EDIT_OPERATIONS:
            for stem in ROUTES[operation]:
                text = prompt(stem)
                with self.subTest(prompt=stem):
                    self.assertIn(VISUAL, text)
                    self.assertRegex(text, r"scripts/check_visual\.py <(updated|repaired|reflowed)> --baseline <original>")
                    self.assertIn("layout mode", text)
                    self.assertIn("after the last edit", last_workflow_step(text))

    def test_update_changes_only_what_the_request_names(self):
        text = prompt("update-azure-diagram")
        for needle in ("Every cell the request does not name stays as it is", "Never regenerate the file to clear a failure",
                       "Never choose a REBUILD yourself to make the change easier", "The diagram keeps its layout mode",
                       "Never add a protocol or a port the evidence does not state"):
            self.assertIn(needle, text)

    def test_repair_changes_only_the_named_defects(self):
        text = prompt("repair-azure-drawio-xml")
        for needle in ("fixes the named structural defects and changes nothing the diagram claims",
                       "list the defects and the cells each repair touches in a change manifest",
                       "Do not change what the diagram means", "every difference must be AUTHORIZED or DEPENDENT",
                       "Never rebuild or regenerate the diagram to repair it"):
            self.assertIn(needle, text)

    def test_reflow_moves_only_the_named_cells(self):
        text = prompt("reflow-diagram-layout")
        for needle in ("geometry, waypoints and drawing order change, and nothing else", "name the cells that will move",
                       "only the crowded area's cells are named", "the same cells, parents and edges",
                       "cell IDs stay stable", "geometry and waypoint changes only, on the cells the manifest names",
                       "A changed parent, label, style or endpoint is UNEXPECTED", "the diagram keeps it",
                       "never rebuild it or regenerate any part of it"):
            self.assertIn(needle, text)


class ReadOnlyPrompts(unittest.TestCase):
    def test_review_and_audit_do_not_modify_anything(self):
        for stem, statement in (("review-azure-diagram", "Do not modify the diagram, its exports or the source files."),
                                ("audit-diagram-against-source", "Do not modify the diagram or the source.")):
            text = prompt(stem)
            with self.subTest(prompt=stem):
                self.assertIn("read-only", text)
                self.assertIn(statement, text)
                self.assertRegex(text, r"Confirm the (reviewed|diagram) file is unchanged at the end")

    def test_export_does_not_modify_the_source(self):
        text = prompt("export-and-review-render")
        for needle in ("It reads the `.drawio` source and does not modify it", "separate output path",
                       "An export never edits the source", "never overwrite it to obtain an export",
                       "drawio-render-export-and-review", "pass `-k` so no existing file is overwritten",
                       "Never pass `--layout` or `--normalize`"):
            self.assertIn(needle, text)

    def test_no_write_operation_is_referenced(self):
        for operation in READ_ONLY_OPERATIONS:
            for stem in ROUTES[operation]:
                text = prompt(stem)
                for token in WRITE_TOKENS:
                    with self.subTest(prompt=stem, token=token):
                        self.assertNotIn(token, text)

    def test_a_fix_is_always_a_separate_operation(self):
        for operation in READ_ONLY_OPERATIONS:
            for stem in ROUTES[operation]:
                for sentence in sentences(prompt(stem)):
                    if re.search(r"(?i)\b(fix|fixing|fixed|correct it|repair it)\b", sentence):
                        with self.subTest(prompt=stem, sentence=sentence):
                            self.assertRegex(sentence, r"separate (UPDATE|REFLOW)|recommended fix")

    def test_an_audit_hands_its_findings_to_an_approved_update(self):
        text = prompt("audit-diagram-against-source")
        self.assertIn("`update-azure-diagram` prompt", text)
        self.assertIn("It needs the user's approval before any edit", text)

    def test_review_checks_visual_quality_read_only(self):
        text = prompt("review-azure-diagram")
        for needle in (f"Apply `{VISUAL}`, read-only", "scripts/check_visual.py --select-mode <file>",
                       "scripts/check_visual.py <file>", "`--matrix`", "DETAILED mode with eight or more flows",
                       "as `not stated`; do not infer one"):
            self.assertIn(needle, text)
        self.assertNotIn("--baseline", text, "a review has no edited file to compare")

    def test_audit_sends_visual_quality_to_the_review_and_invents_no_protocol(self):
        # A drift audit compares the diagram with its source; how it looks is the review prompt's part of REVIEW.
        text = prompt("audit-diagram-against-source")
        self.assertRegex(text, rf"`review-azure-diagram` prompt checks it with `{VISUAL}`")
        self.assertIn("as `not stated`; do not infer one", text)


class RebuildAuthorization(unittest.TestCase):
    """Wherever a REBUILD is mentioned, the text asks for the user's authorization and never offers it freely."""

    GATE = re.compile(r"explicit(ly)? authoriz|the user must ask|Never infer a REBUILD|Never choose a REBUILD")

    def sources(self) -> dict[str, str]:
        texts = {AGENT.name: AGENT.read_text(encoding="utf-8")}
        texts.update({p.name: p.read_text(encoding="utf-8") for p in sorted(PROMPTS.glob("*.prompt.md"))})
        return texts

    def test_every_mention_carries_the_gate(self):
        seen = 0
        for name, text in self.sources().items():
            for block in blocks(text):
                if "REBUILD" in block:
                    seen += 1
                    with self.subTest(file=name, block=block[:80]):
                        self.assertRegex(block, self.GATE)
        self.assertGreaterEqual(seen, 6, "the agent and the update, repair, reflow and derive prompts mention REBUILD")

    def test_files_that_mention_it_state_explicit_authorization(self):
        for name, text in self.sources().items():
            if "REBUILD" in text:
                with self.subTest(file=name):
                    self.assertRegex(text, r"explicit(ly)? authoriz")

    def test_update_and_reflow_prompts_handle_a_rebuild_request(self):
        update = prompt("update-azure-diagram")
        self.assertIn("If the user asks for a regenerated diagram, that is a REBUILD: say what it would lose and get "
                      "explicit authorization first.", update)
        reflow = prompt("reflow-diagram-layout")
        self.assertIn("replacing the diagram is a REBUILD that needs the user's explicit authorization", reflow)

    def test_no_prompt_is_a_rebuild(self):
        for name, text in self.sources().items():
            with self.subTest(file=name):
                self.assertNotRegex(text, r"This (prompt )?is a REBUILD")

    def test_agent_states_what_comes_before_the_authorization(self):
        text = AGENT.read_text(encoding="utf-8")
        self.assertIn("REBUILD needs the user's explicit authorization for that diagram, given after you have said why a "
                      "targeted change is not enough and what may be lost", text)


class VisualQualityCoverage(unittest.TestCase):
    """The visual-quality skill is named by every prompt of an operation it applies to."""

    def test_skill_and_checker_are_named_where_they_apply(self):
        applies = [stem for operation in ("CREATE",) + EDIT_OPERATIONS for stem in ROUTES[operation]]
        applies.append("review-azure-diagram")
        for stem in applies:
            text = prompt(stem)
            with self.subTest(prompt=stem):
                self.assertIn(VISUAL, text)
                self.assertIn("scripts/check_visual.py", text)

    def test_agent_names_the_skill_for_each_kind_of_operation(self):
        text = AGENT.read_text(encoding="utf-8")
        for needle in (VISUAL, "scripts/check_visual.py --select-mode", "scripts/check_visual.py UPDATED --baseline ORIGINAL",
                       "the communication matrix says `not stated`"):
            self.assertIn(needle, text)


class LineLength(unittest.TestCase):
    def test_this_module_and_the_operations_section_stay_within_160_characters(self):
        section = AGENT.read_text(encoding="utf-8").split("\n## Operations\n", 1)[1].split("\n## ", 1)[0]
        lines = section.splitlines() + Path(__file__).read_text(encoding="utf-8").splitlines()
        self.assertEqual([], [line for line in lines if len(line) > 160])


if __name__ == "__main__":
    unittest.main()
