"""Routing tests for the seven diagram operations of this pack. Offline: standard library only, text only.

They read the agent and the prompts in .apm and check that each operation (CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT
and REBUILD) can be reached and keeps its rule: an UPDATE, REPAIR or REFLOW is a targeted edit under an approved change
manifest that ends with the semantic diff and is never a regeneration; a REVIEW or an EXPORT does not write the diagram; a
REBUILD needs the user's explicit authorization wherever it is mentioned; and the visual-quality skill is used by every
operation it applies to. The tests look for short phrases, not whole paragraphs. No file of the pack is modified.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / ".apm" / "agents" / "aws-expert-designer.agent.md"
PROMPTS = ROOT / ".apm" / "prompts"
XML_SKILL = "drawio-xml-authoring"
VISUAL_SKILL = "drawio-visual-quality-and-preservation"
EVIDENCE_SKILL = "diagram-validation-and-evidence"
EXPORT_SKILL = "drawio-render-export-and-review"

# Operation -> the prompts that serve it. REBUILD has no prompt: the agent states how it is handled.
ROUTES = {
    "CREATE": ("design-aws-diagram", "diagram-from-infrastructure-code", "model-aws-architecture-pattern"),
    "UPDATE": ("update-aws-diagram",),
    "REPAIR": ("repair-aws-drawio-xml",),
    "REFLOW": ("reflow-aws-diagram-layout",),
    "REVIEW": ("review-aws-diagram",),
    "EXPORT": ("export-drawio-diagram",),
    "REBUILD": (),
}
EDITING = ("UPDATE", "REPAIR", "REFLOW")
READ_ONLY = ("REVIEW", "EXPORT")
# The sentence in which each prompt names its own operation.
DECLARES = {"CREATE": "is a CREATE", "UPDATE": "This is an UPDATE", "REPAIR": "This is a REPAIR", "REFLOW": "This is a REFLOW",
            "REVIEW": "This is a REVIEW", "EXPORT": "This is an EXPORT"}
# Every edit of the targeted editor. A read-only prompt names none of them.
EDIT_OPERATIONS = ("set_label", "set_style", "set_geometry", "set_waypoints", "set_parent", "set_id", "add_cell", "remove_cell",
                   "move_cell", "decode_page", "add_root_cells")
EXPLICIT = re.compile(r"explicit(ly)? (rebuild )?authoriz")
PERMITS_REGENERATION = re.compile(r"(?i)\b(may|can|should|must|free to) (regenerate|rebuild|redraw)\b")


def prompt(name: str) -> str:
    return (PROMPTS / f"{name}.prompt.md").read_text(encoding="utf-8")


def prompts_of(*operations: str) -> list[str]:
    return [name for operation in operations for name in ROUTES[operation]]


def routing_bullets() -> dict[str, str]:
    """The agent's "Operation routing" list: operation -> the text of its bullet, with wrapped lines joined."""
    text = AGENT.read_text(encoding="utf-8")
    start = text.index("## Operation routing")
    section = text[start:text.index("\n## ", start + 1)]
    bullets: dict[str, str] = {}
    current = None
    for line in section.splitlines():
        match = re.match(r"- ([A-Z]+): (.*)", line)
        if match:
            current = match.group(1)
            bullets[current] = match.group(2)
        elif current and line.startswith("  "):
            bullets[current] += " " + line.strip()
        else:
            current = None
    return bullets


class AgentRouting(unittest.TestCase):
    def setUp(self):
        self.text = AGENT.read_text(encoding="utf-8")
        self.bullets = routing_bullets()

    def test_every_operation_has_one_routing_entry(self):
        self.assertEqual(sorted(ROUTES), sorted(self.bullets))
        for operation in ROUTES:
            self.assertIn(operation, self.text.split("## Operation routing")[0], f"the operating contract does not name {operation}")

    def test_each_entry_names_the_prompts_that_exist(self):
        for operation, names in ROUTES.items():
            for name in names:
                self.assertIn(f"`{name}`", self.bullets[operation], f"{operation} does not route to {name}")
                self.assertTrue((PROMPTS / f"{name}.prompt.md").is_file(), name)

    def test_every_prompt_is_reached_by_exactly_one_operation(self):
        on_disk = sorted(path.name[: -len(".prompt.md")] for path in PROMPTS.glob("*.prompt.md"))
        self.assertEqual(on_disk, sorted(prompts_of(*ROUTES)))
        for name in on_disk:
            owners = [operation for operation, bullet in self.bullets.items() if f"`{name}`" in bullet]
            self.assertEqual(1, len(owners), f"{name} is routed by {owners}")

    def test_entries_name_the_skills_and_the_rule_of_each_operation(self):
        expected = {
            "CREATE": (f"`{VISUAL_SKILL}`", "layout mode", "before layout", "new file", "validation"),
            "UPDATE": (f"`{XML_SKILL}`", "change manifest", "semantic diff", "--baseline", "Never a regeneration"),
            "REPAIR": ("Only the defects the manifest names", "semantic diff", "baseline check"),
            "REFLOW": ("cells the manifest names", "every other cell, ID, edge and waypoint stays", "layout mode"),
            "REVIEW": ("Read-only", f"`{EVIDENCE_SKILL}`", "check_visual.py", "communication matrix", "not written or changed"),
            "EXPORT": (f"`{EXPORT_SKILL}`", "separate paths", "not written or changed"),
            "REBUILD": ("no prompt of its own", "explicit authorization", "keep the original", "Never choose a REBUILD"),
        }
        for operation, needles in expected.items():
            for needle in needles:
                self.assertIn(needle, self.bullets[operation], f"{operation} entry does not say {needle!r}")

    def test_agent_never_infers_or_chooses_a_rebuild(self):
        for needle in ("Never infer a REBUILD", "REBUILD needs the user's explicit authorization", "REVIEW and EXPORT never write",
                       "never regenerate the file to clear a failure", "Never route a change to an existing diagram through the build"):
            self.assertIn(needle, self.text)
        self.assertIsNone(PERMITS_REGENERATION.search(self.text))

    def test_agent_never_invents_protocols_or_ports(self):
        for needle in ("Never invent a protocol, a port or a direction", "`not stated`"):
            self.assertIn(needle, self.text)


class PromptRouting(unittest.TestCase):
    def test_every_prompt_targets_the_agent_and_declares_its_operation(self):
        for operation, names in ROUTES.items():
            for name in names:
                text = prompt(name)
                self.assertRegex(text, r"(?m)^agent: aws-expert-designer$", name)
                self.assertIn(DECLARES[operation], text, f"{name} does not say it {DECLARES[operation]!r}")

    def test_create_prompts_choose_the_mode_first_end_with_validation_and_write_a_new_file(self):
        for name in prompts_of("CREATE"):
            text = prompt(name)
            workflow = text[text.index("## Workflow"):text.index("## Expected output")]
            self.assertIn(f"`{VISUAL_SKILL}`", workflow, name)
            self.assertIn("--select-mode", workflow, name)
            self.assertLess(workflow.index("--select-mode"), workflow.index("`aws-xml-authoring`"), f"{name}: mode chosen after the XML")
            self.assertLess(workflow.index("--select-mode"), workflow.index("check_drawio.py --strict"), name)
            last_step = [line for line in workflow.splitlines() if re.match(r"\d+\. ", line)][-1]
            self.assertIn(f"`{EVIDENCE_SKILL}`", last_step, f"{name} does not end with validation")
            self.assertRegex(text, r"(not|[Nn]ever) write over an existing diagram|is read, never written", name)
            self.assertIn("`update-aws-diagram`", text, f"{name} does not send a change of an existing diagram to the update prompt")

    def test_editing_prompts_use_the_editor_the_manifest_and_the_semantic_diff(self):
        for name in prompts_of(*EDITING):
            text = prompt(name)
            for needle in (f"`{XML_SKILL}`", "scripts/edit_drawio.py", "change manifest", "diff_drawio.py", "semantic diff",
                           "--inventory", "--manifest"):
                self.assertIn(needle, text, f"{name} does not say {needle!r}")
            self.assertRegex(text, r"(?i)unexpected", f"{name} does not say what happens to an unexpected change")
            self.assertRegex(text, r"wait for approval|approval of it before the first write", name)

    def test_editing_prompts_forbid_regeneration(self):
        for name in prompts_of(*EDITING):
            text = prompt(name)
            self.assertRegex(text, r"Do not rebuild the diagram|[Nn]ever rebuild (it|the diagram)", name)
            self.assertIsNone(PERMITS_REGENERATION.search(text), name)
        self.assertIn("Never regenerate the file to clear a failure", prompt("update-aws-diagram"))
        self.assertIn("Never choose a REBUILD yourself", prompt("update-aws-diagram"))
        self.assertIn("never chosen to make a reflow easier", prompt("reflow-aws-diagram-layout"))
        for name in prompts_of("UPDATE", "REFLOW"):
            self.assertRegex(prompt(name), r"(Do not|Never) .{0,40}run an automatic layout over", name)

    def test_repair_changes_only_the_named_defects(self):
        text = prompt("repair-aws-drawio-xml")
        for needle in ("fixes the named structural defects", "changes nothing the diagram claims", "Keep every existing ID that is valid",
                       "does not correct appearance", "AUTHORIZED or DEPENDENT"):
            self.assertIn(needle, text)

    def test_reflow_moves_only_the_named_cells(self):
        text = prompt("reflow-aws-diagram-layout")
        for needle in ("geometry, waypoints and drawing order change, and nothing else", "name the cells that will move",
                       "set_geometry", "set_waypoints", "keeping every ID, label, style, parent and endpoint as it is",
                       "The diagram keeps its layout mode", "on the cells the manifest names"):
            self.assertIn(needle, text)

    def test_review_and_export_do_not_modify_the_source(self):
        review, export = prompt("review-aws-diagram"), prompt("export-drawio-diagram")
        for needle in ("it is read-only", "Do not edit or overwrite the diagram", "do not rewrite the source", "reads and never writes",
                       "outside the source folder"):
            self.assertIn(needle, review)
        for needle in ("never writes or changes it", "An export never edits the source", "never overwrite the source",
                       "an existing file is never overwritten", f"`{EXPORT_SKILL}`", "it only reads"):
            self.assertIn(needle, export)
        for name in prompts_of(*READ_ONLY):
            text = prompt(name)
            for write in ("edit_drawio.py", *EDIT_OPERATIONS):
                self.assertNotIn(write, text, f"{name} is read-only and must not name the write operation {write}")
            self.assertNotRegex(text, r"(?i)\b(fix|correct|repair) (the|each|every|all|any) (finding|defect|error)s? (in|on) (the|that) ", name)
            self.assertRegex(text, r"separate (UPDATE|REFLOW)", f"{name} does not send a correction to its own operation")

    def test_rebuild_needs_explicit_authorization_wherever_it_is_mentioned(self):
        self.assertEqual([], sorted(path.name for path in PROMPTS.glob("*rebuild*")), "REBUILD has no prompt of its own")
        mentioned = 0
        for path in sorted(PROMPTS.glob("*.prompt.md")):
            for paragraph in path.read_text(encoding="utf-8").splitlines():
                if "REBUILD" in paragraph:
                    mentioned += 1
                    self.assertRegex(paragraph, EXPLICIT, f"{path.name} mentions REBUILD without explicit authorization")
        self.assertGreaterEqual(mentioned, 5)
        for name in prompts_of(*EDITING):
            self.assertIn("REBUILD", prompt(name), f"{name} does not say how a rebuild is handled")
        cases = (ROOT / "tests" / "trigger-cases.yml").read_text(encoding="utf-8")
        case = cases[cases.index("id: unauthorized-rebuild"):]
        self.assertIn("rebuild only on explicit authorization", case[:case.index("\n  - id:")])


class VisualQualityRouting(unittest.TestCase):
    def test_every_prompt_names_the_skill_and_its_check(self):
        for name in prompts_of(*ROUTES):
            text = prompt(name)
            self.assertIn(f"`{VISUAL_SKILL}`", text, name)
            self.assertIn("check_visual.py", text, name)

    def test_editing_prompts_check_against_the_baseline(self):
        originals = {"UPDATE": "<updated> --baseline <original>", "REPAIR": "<repaired> --baseline <original>",
                     "REFLOW": "<reflowed> --baseline <original>"}
        for operation, command in originals.items():
            for name in ROUTES[operation]:
                text = prompt(name)
                self.assertIn(f"check_visual.py {command}", text, name)
                self.assertRegex(text, r"keeps (its|the diagram's) layout mode", name)

    def test_review_checks_read_only_with_the_matrix(self):
        text = prompt("review-aws-diagram")
        for needle in ("check_visual.py <file>", "DETAILED", "check_visual.py --matrix", "`not stated`", "never inferred"):
            self.assertIn(needle, text)
        self.assertNotIn("--baseline", text)

    def test_protocols_and_ports_are_never_invented(self):
        for name in (*prompts_of("CREATE", "UPDATE"), "review-aws-diagram"):
            self.assertRegex(prompt(name), r"protocol or (a )?port", name)
        for name in ("design-aws-diagram", "diagram-from-infrastructure-code", "model-aws-architecture-pattern", "update-aws-diagram"):
            self.assertRegex(prompt(name), r"only (when|where) the (requirements?|source|user|request)", name)
        self.assertIn("`not stated`", prompt("diagram-from-infrastructure-code"))


if __name__ == "__main__":
    unittest.main()
