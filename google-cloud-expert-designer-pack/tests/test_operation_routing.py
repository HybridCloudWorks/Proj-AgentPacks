"""Routing tests for the seven diagram operations of this pack. Offline: standard library only, text only.

They read the agent and the prompts in .apm and check that each operation (CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT
and REBUILD) can be reached and keeps its rule: an UPDATE, REPAIR or REFLOW is a targeted edit under an approved change
manifest that ends with the semantic diff and is never a regeneration; a REVIEW or an EXPORT does not write the diagram; a
REBUILD needs the user's explicit authorization wherever it is mentioned and is never inferred from a crowded or complex
diagram; and the visual-quality skill is used by every operation it applies to. The tests look for short phrases, not whole
paragraphs.

They also check that the pack stands on its own: the agent, the prompts and the skills name only skills and prompts this
pack ships, the coverage files in tests/ agree with what is in .apm, nothing installed points outside the pack, and every
reference and script a skill links to is inside it. No file of the pack is modified.
"""
from __future__ import annotations

import ast
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENT = ROOT / ".apm" / "agents" / "google-cloud-expert-designer.agent.md"
PROMPTS = ROOT / ".apm" / "prompts"
XML_SKILL = "drawio-xml-authoring"
VISUAL_SKILL = "drawio-visual-quality-and-preservation"
EVIDENCE_SKILL = "diagram-validation-and-evidence"
EXPORT_SKILL = "drawio-render-export-and-review"

# Operation -> the prompts that serve it. REBUILD has no prompt: the agent states how it is handled.
ROUTES = {
    "CREATE": ("design-google-cloud-diagram", "derive-google-cloud-diagram-from-infrastructure", "model-google-cloud-architecture-pattern"),
    "UPDATE": ("update-google-cloud-diagram",),
    "REPAIR": ("repair-google-cloud-drawio-xml",),
    "REFLOW": ("reflow-google-cloud-diagram-layout",),
    "REVIEW": ("review-google-cloud-diagram",),
    "EXPORT": ("export-google-cloud-diagram",),
    "REBUILD": (),
}
EDITING = ("UPDATE", "REPAIR", "REFLOW")
READ_ONLY = ("REVIEW", "EXPORT")
# The sentence in which each prompt names its own operation.
DECLARES = {"CREATE": "is a CREATE", "UPDATE": "This is an UPDATE", "REPAIR": "This is a REPAIR", "REFLOW": "This is a REFLOW",
            "REVIEW": "This is a REVIEW", "EXPORT": "This is an EXPORT"}
EDITOR = ROOT / ".apm" / "skills" / XML_SKILL / "scripts" / "edit_drawio.py"


def editor_operations() -> tuple[str, ...]:
    """The operation names the pack's own targeted editor accepts, read from its OPERATIONS registry without running it.

    The list is taken from the editor so that an operation added to the editor is guarded here without a second edit.
    """
    for node in ast.parse(EDITOR.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "OPERATIONS" for target in node.targets):
            return tuple(ast.literal_eval(node.value))
    raise AssertionError(f"{EDITOR.name} no longer defines OPERATIONS; the read-only guard has no list to check")


# Every edit of the targeted editor. A read-only prompt names none of them.
EDIT_OPERATIONS = editor_operations()


def writes_named(text: str) -> list[str]:
    """The editor and every one of its operations that a text names."""
    return [write for write in ("edit_drawio.py", *EDIT_OPERATIONS) if write in text]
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
        for needle in ("Never invent a protocol, a port, an encryption setting or a direction", "`not stated`"):
            self.assertIn(needle, self.text)


class PromptRouting(unittest.TestCase):
    def test_every_prompt_targets_the_agent_and_declares_its_operation(self):
        for operation, names in ROUTES.items():
            for name in names:
                text = prompt(name)
                self.assertRegex(text, r"(?m)^agent: google-cloud-expert-designer$", name)
                self.assertIn(DECLARES[operation], text, f"{name} does not say it {DECLARES[operation]!r}")

    def test_create_prompts_choose_the_mode_first_end_with_validation_and_write_a_new_file(self):
        for name in prompts_of("CREATE"):
            text = prompt(name)
            workflow = text[text.index("## Workflow"):text.index("## Expected output")]
            self.assertIn(f"`{VISUAL_SKILL}`", workflow, name)
            self.assertIn("--select-mode", workflow, name)
            self.assertLess(workflow.index("--select-mode"), workflow.index("`google-cloud-xml-authoring`"), f"{name}: mode chosen after the XML")
            self.assertLess(workflow.index("--select-mode"), workflow.index("check_drawio.py --strict"), name)
            last_step = [line for line in workflow.splitlines() if re.match(r"\d+\. ", line)][-1]
            self.assertIn(f"`{EVIDENCE_SKILL}`", last_step, f"{name} does not end with validation")
            self.assertRegex(text, r"(not|[Nn]ever) write over an existing diagram|is read, never written", name)
            self.assertIn("`update-google-cloud-diagram`", text, f"{name} does not send a change of an existing diagram to the update prompt")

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
        self.assertIn("Never regenerate the file to clear a failure", prompt("update-google-cloud-diagram"))
        self.assertIn("Never choose a REBUILD yourself", prompt("update-google-cloud-diagram"))
        self.assertIn("never chosen to make a reflow easier", prompt("reflow-google-cloud-diagram-layout"))
        for name in prompts_of("UPDATE", "REFLOW"):
            self.assertRegex(prompt(name), r"(Do not|Never) .{0,40}run an automatic layout over", name)

    def test_repair_changes_only_the_named_defects(self):
        text = prompt("repair-google-cloud-drawio-xml")
        for needle in ("fixes the named structural defects", "changes nothing the diagram claims", "Keep every existing ID that is valid",
                       "does not correct appearance", "AUTHORIZED or DEPENDENT"):
            self.assertIn(needle, text)

    def test_reflow_moves_only_the_named_cells(self):
        text = prompt("reflow-google-cloud-diagram-layout")
        for needle in ("geometry, waypoints and drawing order change, and nothing else", "name the cells that will move",
                       "set_geometry", "set_waypoints", "keeping every ID, label, style, parent and endpoint as it is",
                       "The diagram keeps its layout mode", "on the cells the manifest names"):
            self.assertIn(needle, text)

    def test_review_and_export_do_not_modify_the_source(self):
        review, export = prompt("review-google-cloud-diagram"), prompt("export-google-cloud-diagram")
        for needle in ("it is read-only", "Do not edit or overwrite the diagram", "do not rewrite the source", "reads and never writes",
                       "outside the source folder"):
            self.assertIn(needle, review)
        for needle in ("never writes or changes it", "An export never edits the source", "never overwrite the source",
                       "an existing file is never overwritten", f"`{EXPORT_SKILL}`", "it only reads"):
            self.assertIn(needle, export)
        for name in prompts_of(*READ_ONLY):
            text = prompt(name)
            self.assertEqual([], writes_named(text), f"{name} is read-only and must not name a write operation")
            self.assertNotRegex(text, r"(?i)\b(fix|correct|repair) (the|each|every|all|any) (finding|defect|error)s? (in|on) (the|that) ", name)
            self.assertRegex(text, r"separate (UPDATE|REFLOW)", f"{name} does not send a correction to its own operation")

    def test_the_read_only_guard_knows_every_operation_the_editor_accepts(self):
        """The guard list comes from the editor's own registry, so it cannot fall behind it. These six were once missing."""
        for operation in ("delete_cell", "set_endpoints", "set_visibility", "rename_page", "add_page", "remove_page"):
            self.assertIn(operation, EDIT_OPERATIONS)
        self.assertEqual(len(EDIT_OPERATIONS), len(set(EDIT_OPERATIONS)))
        self.assertGreaterEqual(len(EDIT_OPERATIONS), 16)
        for operation in EDIT_OPERATIONS:
            self.assertRegex(operation, r"^[a-z]+(_[a-z]+)+$")

    def test_the_read_only_guard_fires_on_each_operation_when_a_read_only_prompt_names_it(self):
        for name in prompts_of(*READ_ONLY):
            text = prompt(name)
            for write in ("edit_drawio.py", *EDIT_OPERATIONS):
                with self.subTest(prompt=name, write=write):
                    self.assertEqual([write], writes_named(f"{text}\nThen run `{write}` on the diagram.\n"))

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
        text = prompt("review-google-cloud-diagram")
        for needle in ("check_visual.py <file>", "DETAILED", "check_visual.py --matrix", "`not stated`", "never inferred"):
            self.assertIn(needle, text)
        self.assertNotIn("--baseline", text)

    def test_protocols_and_ports_are_never_invented(self):
        for name in (*prompts_of("CREATE", "UPDATE"), "review-google-cloud-diagram"):
            self.assertRegex(prompt(name), r"protocol or (a )?port", name)
        for name in prompts_of("CREATE", "UPDATE"):
            self.assertRegex(prompt(name), r"only (when|where) the (requirements?|source|user|request)", name)
        self.assertIn("`not stated`", prompt("derive-google-cloud-diagram-from-infrastructure"))


class SevenOperations(unittest.TestCase):
    """Every operation is named, reaches a prompt of this pack, and the read-only and rebuild rules are stated."""

    OPERATIONS = ("CREATE", "UPDATE", "REPAIR", "REFLOW", "REVIEW", "EXPORT", "REBUILD")

    def test_the_agent_names_all_seven_operations_in_its_contract_and_in_its_routing(self):
        text = AGENT.read_text(encoding="utf-8")
        self.assertIn("CREATE, UPDATE, REPAIR, REFLOW, REVIEW, EXPORT or REBUILD", text)
        self.assertEqual(list(self.OPERATIONS), list(routing_bullets()))
        self.assertIn("Each prompt below is one of this pack's prompts", text)
        self.assertRegex(text, r"(?m)^name: google-cloud-expert-designer$")

    def test_the_eight_prompts_exist_and_target_this_packs_agent(self):
        on_disk = sorted(path.name for path in PROMPTS.glob("*.prompt.md"))
        self.assertEqual(["derive-google-cloud-diagram-from-infrastructure.prompt.md", "design-google-cloud-diagram.prompt.md",
                          "export-google-cloud-diagram.prompt.md", "model-google-cloud-architecture-pattern.prompt.md",
                          "reflow-google-cloud-diagram-layout.prompt.md", "repair-google-cloud-drawio-xml.prompt.md",
                          "review-google-cloud-diagram.prompt.md", "update-google-cloud-diagram.prompt.md"], on_disk)
        for name in on_disk:
            text = (PROMPTS / name).read_text(encoding="utf-8")
            front = text.split("---")[1]
            self.assertRegex(front, r"(?m)^agent: google-cloud-expert-designer$", name)
            self.assertRegex(front, r'(?m)^description: "[^"]*Google Cloud[^"]*"$', name)
            self.assertIn("`google-cloud-expert-designer-contract` instruction", text, f"{name} does not end with the pack's contract")

    def test_every_operation_but_rebuild_reaches_a_prompt_and_rebuild_reaches_none(self):
        bullets = routing_bullets()
        for operation in self.OPERATIONS[:-1]:
            named = re.findall(r"`([a-z0-9-]+)`", bullets[operation])
            routed = [name for name in named if (PROMPTS / f"{name}.prompt.md").is_file()]
            self.assertEqual(list(ROUTES[operation]), routed, f"{operation} routes to {routed}")
        self.assertEqual([], [name for name in re.findall(r"`([a-z0-9-]+)`", bullets["REBUILD"]) if (PROMPTS / f"{name}.prompt.md").is_file()])
        self.assertTrue(bullets["REBUILD"].startswith("no prompt of its own."))

    def test_review_and_export_prompts_declare_that_they_are_read_only(self):
        self.assertIn("This is a REVIEW: it is read-only.", prompt("review-google-cloud-diagram"))
        self.assertIn("This is an EXPORT: it reads the `.drawio` source and never writes or changes it.", prompt("export-google-cloud-diagram"))
        bullets = routing_bullets()
        self.assertTrue(bullets["REVIEW"].split(". ", 1)[1].startswith("Read-only"))
        for operation in READ_ONLY:
            self.assertIn("not written or changed", bullets[operation])

    def test_a_rebuild_is_never_inferred_from_a_crowded_or_complex_diagram(self):
        agent = AGENT.read_text(encoding="utf-8")
        self.assertIn("Never infer a REBUILD, and never from the fact that a diagram is complex or crowded.", agent)
        self.assertIn("A task on an existing diagram is an UPDATE unless the user names another operation.", agent)
        self.assertIn("never because the diagram is complex or crowded", prompt("update-google-cloud-diagram"))
        self.assertIn("is never chosen to make a reflow easier, however crowded the diagram is", prompt("reflow-google-cloud-diagram-layout"))
        self.assertIn("propose splitting it into views or adding a detail page", prompt("reflow-google-cloud-diagram-layout"))
        cases = (ROOT / "tests" / "trigger-cases.yml").read_text(encoding="utf-8")
        case = cases[cases.index("id: layout-reflow"):]
        case = case[:case.index("\n  - id:")]
        self.assertIn("The diagram is too crowded for a slide", case)
        self.assertIn("never as a REBUILD because the diagram is crowded", case)
        self.assertIn("prompt_file: reflow-google-cloud-diagram-layout.prompt.md", case)

    def test_a_scope_defect_found_during_a_reflow_or_a_repair_is_reported_not_rebuilt(self):
        reflow = prompt("reflow-google-cloud-diagram-layout")
        self.assertIn("a reflow does not correct a VPC network drawn inside a region or a subnet drawn inside a zone; it reports it", reflow)
        self.assertIn("never by changing a parent", reflow)
        repair = prompt("repair-google-cloud-drawio-xml")
        self.assertIn("such as moving a VPC network frame out of a region frame or a subnet out of a zone, is not made here", repair)
        self.assertIn("Do not modernize an icon the manifest does not name", repair)

    def test_create_prompts_state_the_google_cloud_nesting(self):
        for name in ROUTES["CREATE"]:
            text = prompt(name)
            self.assertRegex(text, r"organization > folder > project", name)
            self.assertRegex(text, r"VPC network > region > subnet > zone", name)
        for name in ("design-google-cloud-diagram", "derive-google-cloud-diagram-from-infrastructure"):
            self.assertRegex(prompt(name), r"never (inside|in) a region", name)
            self.assertRegex(prompt(name), r"never (inside|in) a zone", name)

    def test_review_prompt_looks_for_the_google_cloud_scope_defects(self):
        text = prompt("review-google-cloud-diagram")
        for needle in ("a VPC network frame inside a region frame", "a subnet frame inside a zone frame", "a zone outside any region",
                       "a project frame used as a network boundary", "a Shared VPC network drawn in a service project",
                       "a service project's resources drawn in the host project", "`mxgraph.gcp2.*`",
                       "a category icon whose label does not name the product"):
            self.assertIn(needle, text)


class OnlyThisPacksNames(unittest.TestCase):
    """The agent, the contract, the prompts and the skills name skills and prompts this pack ships, and no other pack's."""

    # Prompts and skills of the AWS and Azure designer packs and of the Google Cloud architect pack that this pack does not ship.
    FOREIGN = re.compile(
        r"\b(design-aws-diagram|diagram-from-infrastructure-code|model-aws-architecture-pattern|update-aws-diagram|repair-aws-drawio-xml|"
        r"reflow-aws-diagram-layout|review-aws-diagram|export-drawio-diagram|audit-diagram-against-source|derive-diagram-from-infrastructure|"
        r"design-diagram-from-requirements|export-and-review-render|model-azure-architecture-pattern|reflow-diagram-layout|"
        r"repair-azure-drawio-xml|review-azure-diagram|update-azure-diagram|create-google-cloud-architecture-diagram|"
        r"drawio-layout-and-composition|(aws|azure)-(architecture-design|architecture-patterns|icons-and-visual-language|"
        r"layout-and-composition|xml-authoring)|gcp-[a-z]+-[a-z-]+|(aws|azure)-expert-designer|google-cloud-architect(?![a-z]))\b")
    NAME = re.compile(r"`((?:google-cloud|drawio|diagram|aws|azure|gcp)-[a-z0-9-]+)`")

    def setUp(self):
        self.skills = sorted(path.parent.name for path in (ROOT / ".apm" / "skills").glob("*/SKILL.md"))
        self.prompts = sorted(path.name[: -len(".prompt.md")] for path in PROMPTS.glob("*.prompt.md"))
        self.shipped = {*self.skills, *self.prompts, "google-cloud-expert-designer", "google-cloud-expert-designer-contract"}

    def files(self):
        for path in sorted((ROOT / ".apm").rglob("*.md")):
            yield path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")

    def test_the_pack_ships_five_shared_and_five_google_cloud_skills(self):
        self.assertEqual(["diagram-validation-and-evidence", "drawio-core-generation", "drawio-render-export-and-review",
                          "drawio-visual-quality-and-preservation", "drawio-xml-authoring", "google-cloud-architecture-design",
                          "google-cloud-architecture-patterns", "google-cloud-icons-and-visual-language", "google-cloud-layout-and-composition",
                          "google-cloud-xml-authoring"], self.skills)
        for name in self.skills:
            text = (ROOT / ".apm" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertRegex(text.split("---")[1], rf"(?m)^name: {name}$", name)

    def test_agent_contract_and_prompts_name_no_other_packs_prompt_or_skill(self):
        for name, text in self.files():
            if "/skills/" in name:
                continue
            with self.subTest(file=name):
                self.assertEqual([], sorted({m.group(0) for m in self.FOREIGN.finditer(text)}))
                self.assertEqual([], sorted(set(self.NAME.findall(text)) - self.shipped), "names a skill or prompt this pack does not ship")

    def test_no_skill_names_another_packs_prompt_or_skill(self):
        for name, text in self.files():
            if "/skills/" not in name:
                continue
            if "/skills/drawio-" in name or "/skills/diagram-validation-and-evidence/" in name:
                # The five provider-neutral Draw.io skills are owned by this pack and ship under the same names in five
                # other packs. Their text names the AWS and Azure provider skills as examples beside this pack's own;
                # that is prose, not a dependency. The Google Cloud skills are held to the rule.
                continue
            with self.subTest(file=name):
                lines =[f"line {n}: {m.group(0)}" for n, line in enumerate(text.splitlines(), start=1) for m in self.FOREIGN.finditer(line)]
                self.assertEqual([], lines, "names a prompt or a skill of another pack, which is not installed with this one")
                self.assertEqual([], sorted(set(self.NAME.findall(text)) - self.shipped), "names a skill or prompt this pack does not ship")

    def test_every_skill_the_agent_and_the_prompts_name_is_shipped_and_every_shipped_skill_is_named(self):
        named: set[str] = set()
        for name, text in self.files():
            if "/skills/" not in name:
                named |= set(self.NAME.findall(text))
        self.assertEqual(set(self.skills), named & set(self.skills), "a shipped skill that neither the agent nor a prompt routes to")

    def test_prose_may_mention_aws_and_azure_components(self):
        """Other providers appear as components of a diagram, never as another pack's skill or prompt."""
        text = prompt("design-google-cloud-diagram")
        self.assertIn("AWS and Azure components take their own provider's current icons under `drawio-core-generation`", text)
        self.assertIsNone(self.FOREIGN.search(text))
        self.assertIsNone(self.FOREIGN.search("The shared draw.io skills also draw AWS, Azure and on-premises parts of a diagram."))
        for foreign in ("`update-aws-diagram`", "aws-xml-authoring", "`gcp-network-design`", "azure-expert-designer", "google-cloud-architect pack"):
            self.assertIsNotNone(self.FOREIGN.search(foreign), foreign)
        self.assertIsNone(self.FOREIGN.search("google-cloud-architecture-design and google-cloud-architecture-patterns"))

    def test_the_google_cloud_prompts_carry_no_aws_or_azure_vocabulary_of_their_own(self):
        for name in self.prompts:
            text = prompt(name)
            self.assertNotRegex(text, r"\b(CloudFormation|CDK|Availability Zone|resource group|subscription|Bicep|aws4|azure2|VNet)\b", name)


class CoverageFiles(unittest.TestCase):
    """tests/*.yml agree with what .apm ships. Read as text: the suite needs no YAML parser."""

    def setUp(self):
        self.skills = sorted(path.parent.name for path in (ROOT / ".apm" / "skills").glob("*/SKILL.md"))
        self.prompts = sorted(path.name for path in PROMPTS.glob("*.prompt.md"))

    def read(self, name: str) -> str:
        return (ROOT / "tests" / name).read_text(encoding="utf-8").replace("\r\n", "\n")

    def test_skill_coverage_lists_exactly_the_ten_shipped_skills(self):
        coverage = json.loads(self.read("skill-coverage.yml"))
        self.assertEqual(10, len(self.skills))
        self.assertEqual(self.skills, sorted(coverage["skills"]))
        for name, entry in coverage["skills"].items():
            self.assertEqual(f".apm/skills/{name}/SKILL.md", entry["source"])
            self.assertTrue((ROOT / entry["source"]).is_file(), entry["source"])
            self.assertTrue(entry["activation"].strip(), f"{name} has no activation statement")
            front = (ROOT / entry["source"]).read_text(encoding="utf-8").split("---")[1]
            described = re.search(r"(?m)^description: (.*)$", front.replace("\r\n", "\n")).group(1)
            if described.startswith('"') and described.endswith('"'):
                described = json.loads(described)
            self.assertEqual(entry["description"], described, f"{name}: description differs from SKILL.md")

    def test_every_prompt_file_of_the_trigger_cases_exists(self):
        text = self.read("trigger-cases.yml")
        self.assertRegex(text, r"(?m)^pack: google-cloud-expert-designer$")
        files = re.findall(r"(?m)^    prompt_file: (\S+)$", text)
        self.assertGreaterEqual(len(files), 20)
        self.assertEqual([], sorted(set(files) - set(self.prompts)), "a trigger case names a prompt that is not in .apm/prompts")
        self.assertEqual(self.prompts, sorted(set(files)), "a prompt without a trigger case")

    def test_every_trigger_case_expects_shipped_skills_only(self):
        text = self.read("trigger-cases.yml")
        cases = text.split("\n  - id: ")[1:]
        self.assertEqual(len(cases), len({case.split("\n", 1)[0] for case in cases}), "duplicate case ids")
        for case in cases:
            name = case.split("\n", 1)[0]
            expected = re.search(r"(?m)^    expected_skills: \[(.*)\]$", case)
            if expected is None:
                self.assertNotIn("prompt_file:", case, f"{name} names a prompt and expects no skill")
                continue
            listed = [skill.strip() for skill in expected.group(1).split(",")]
            self.assertEqual([], sorted(set(listed) - set(self.skills)), f"{name} expects a skill this pack does not ship")

    def test_trigger_cases_cover_the_google_cloud_scope_and_icon_behaviour(self):
        text = self.read("trigger-cases.yml")
        for case in ("resource-hierarchy", "global-vpc-two-regions", "shared-vpc", "read-only-review", "incremental-update",
                     "unauthorized-rebuild", "legacy-icons-left-alone", "choose-layout-mode", "default-layout-mode", "keep-layout-mode",
                     "correct-icon-in-place", "product-without-core-icon", "communication-matrix", "unsafe-mutation"):
            self.assertIn(f"\n  - id: {case}\n", text)
        for needle in ("the VPC network is never drawn inside a region", "each subnet inside its region and never inside a zone",
                       "no project frame inside another and no second copy of the network", "leave the legacy gcp2 icons as they are",
                       "no shape name is invented and no pre-2025 product icon is used", "never infer a port or encryption"):
            self.assertIn(needle, text)

    def test_capability_coverage_maps_every_prompt_and_every_skill(self):
        text = self.read("capability-coverage.yml")
        self.assertRegex(text, r"(?m)^pack: google-cloud-expert-designer$")
        required = re.findall(r"(?m)^  - (\w+)$", text[text.index("required_capabilities:"):text.index("skill_map:")])
        skill_map = dict(re.findall(r"(?m)^  ([a-z0-9-]+): \[(.*)\]$", text[text.index("skill_map:"):text.index("workflow_prompts:")]))
        workflow = text[text.index("workflow_prompts:"):]
        prompts = re.findall(r"(?m)^  (\S+\.prompt\.md):$", workflow)
        self.assertEqual(self.prompts, sorted(prompts), "workflow_prompts and .apm/prompts differ")
        self.assertEqual(self.skills, sorted(skill_map), "skill_map and .apm/skills differ")
        used = {capability.strip() for listed in skill_map.values() for capability in listed.split(",")}
        self.assertEqual(set(required), used, "a required capability no skill provides, or a capability nobody requires")
        for listed in re.findall(r"(?m)^    capabilities: \[(.*)\]$", workflow):
            self.assertEqual(set(), {capability.strip() for capability in listed.split(",")} - set(required))
        for capability in ("google_cloud_resource_hierarchy_semantics", "global_vpc_regional_subnet_zone_semantics",
                           "shared_vpc_host_and_service_project_ownership", "current_google_cloud_icon_usage",
                           "incremental_editing_and_semantic_diff", "communication_matrix_without_invented_protocols"):
            self.assertIn(capability, required)

    def test_report_contract_agrees_with_the_contract_instruction(self):
        text = self.read("report-contract.yml")
        contract = (ROOT / ".apm" / "instructions" / "google-cloud-expert-designer-contract.instructions.md").read_text(encoding="utf-8")
        sections = re.findall(r"(?m)^  - (\w+)$", text)
        self.assertEqual(9, len(sections))
        for section in sections:
            self.assertIn(section, contract, f"the contract does not list the report section {section}")
        for label in re.search(r"(?m)^evidence_labels: \[(.*)\]$", text).group(1).split(","):
            self.assertIn(label.strip(), contract, f"the contract does not list the evidence label {label.strip()}")


class SelfContained(unittest.TestCase):
    """What is installed is under .apm, and nothing there depends on a file outside the pack."""

    APM = ROOT / ".apm"
    # The repository's own folders and the sibling packs. Other providers as subjects of a diagram are not in this list.
    OUTSIDE = re.compile(r"shared-primitives|\btooling/|aws-expert-designer|azure-expert-designer|google-cloud-architect(?![a-z])|"
                         r"aws-cloud-architect|azure-cloud-architect|Proj-Agent_Packs")
    TEXT = (".md", ".py", ".json", ".yml", ".yaml")

    def files(self, *suffixes: str):
        for path in sorted(self.APM.rglob("*")):
            if path.is_file() and path.suffix in (suffixes or self.TEXT) and "__pycache__" not in path.parts:
                yield path.relative_to(ROOT).as_posix(), path

    def test_installed_content_is_text_the_tests_can_read(self):
        others = [path.relative_to(ROOT).as_posix() for path in self.APM.rglob("*")
                  if path.is_file() and path.suffix not in self.TEXT and "__pycache__" not in path.parts]
        self.assertEqual([], others)

    def test_no_instruction_prompt_or_skill_text_points_outside_the_pack(self):
        for name, path in self.files(".md"):
            with self.subTest(file=name):
                text = path.read_text(encoding="utf-8")
                found = [f"line {n}: {m.group(0)}" for n, line in enumerate(text.splitlines(), start=1) for m in self.OUTSIDE.finditer(line)]
                self.assertEqual([], found)
                self.assertNotRegex(text, r"\.\./\.\./|\.\./\.apm|[A-Za-z]:[\\/]Users")

    def test_no_script_reads_or_imports_anything_outside_the_pack(self):
        scripts = {path.stem for _, path in self.files(".py")}
        self.assertEqual({"check_drawio", "diff_drawio", "edit_drawio", "check_visual"}, scripts)
        for name, path in self.files(".py"):
            with self.subTest(file=name):
                text = path.read_text(encoding="utf-8")
                self.assertEqual([], sorted({m.group(0) for m in self.OUTSIDE.finditer(text)}))
                imports: set[str] = set()
                for node in ast.walk(ast.parse(text)):
                    if isinstance(node, ast.Import):
                        imports |= {alias.name.split(".")[0] for alias in node.names}
                    elif isinstance(node, ast.ImportFrom) and node.level == 0:
                        imports.add((node.module or "").split(".")[0])
                self.assertEqual(set(), imports - sys.stdlib_module_names - {"__future__"} - scripts,
                                 "a script imports something that is neither the standard library nor a script of this pack")

    def test_no_data_file_points_outside_the_pack(self):
        """The catalog's `about` note says which tool built it; that is provenance, not a path the pack reads."""
        for name, path in self.files(".json", ".yml", ".yaml"):
            with self.subTest(file=name):
                data = json.loads(path.read_text(encoding="utf-8"))
                about = data.pop("about", "") if isinstance(data, dict) else ""
                self.assertEqual([], sorted({m.group(0) for m in self.OUTSIDE.finditer(json.dumps(data))}))
                self.assertLessEqual({m.group(0) for m in self.OUTSIDE.finditer(about)}, {"tooling/", "Proj-Agent_Packs"},
                                     "the provenance note names more than the tool that built the file")

    def test_every_markdown_link_resolves_inside_the_pack(self):
        links = 0
        for name, path in self.files(".md"):
            for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")):
                if re.match(r"[a-z]+://|mailto:", target):
                    continue
                links += 1
                with self.subTest(file=name, link=target):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(resolved.is_file(), "the linked file does not exist")
                    self.assertIn(self.APM.resolve(), resolved.parents, "the link leaves .apm")
        self.assertGreaterEqual(links, 12)

    def test_every_reference_and_script_a_skill_names_is_in_the_pack(self):
        """`references/<file>` and `scripts/<file>` are relative to a skill folder: the file exists in a skill of this pack.
        upstream-routing.md describes the scripts of an optional third-party skill, by its own account not installed here."""
        shipped = {f"{path.parent.name}/{path.name}" for path in (self.APM / "skills").glob("*/*/*") if path.is_file()}
        named = 0
        for name, path in self.files(".md"):
            if name.endswith("references/upstream-routing.md"):
                continue
            for target in set(re.findall(r"\b((?:references|scripts)/[A-Za-z0-9_.-]+\.[a-z]+)", path.read_text(encoding="utf-8"))):
                named += 1
                with self.subTest(file=name, target=target):
                    self.assertIn(target, shipped)
        self.assertGreaterEqual(named, 30)
        for script in ("scripts/check_drawio.py", "scripts/diff_drawio.py", "scripts/edit_drawio.py", "scripts/check_visual.py",
                       "scripts/icon_catalog.json", "scripts/icon_preferences.json"):
            self.assertIn(script, shipped)

    def test_every_script_the_guidance_runs_is_shipped(self):
        shipped = {path.name for path in (self.APM / "skills").glob("*/scripts/*.py")}
        self.assertEqual({"check_drawio.py", "diff_drawio.py", "edit_drawio.py", "check_visual.py"}, shipped)
        for name, path in self.files(".md"):
            if name.endswith("references/upstream-routing.md"):
                continue
            with self.subTest(file=name):
                self.assertEqual(set(), set(re.findall(r"\b([a-z_]+\.py)\b", path.read_text(encoding="utf-8"))) - shipped)

    def test_the_editor_and_the_visual_checker_find_their_neighbours_inside_the_pack(self):
        """edit_drawio.py runs diff_drawio.py, and check_visual.py loads check_drawio.py: by a path relative to the skill folders."""
        editor = (self.APM / "skills" / "drawio-xml-authoring" / "scripts" / "edit_drawio.py").read_text(encoding="utf-8")
        visual = (self.APM / "skills" / "drawio-visual-quality-and-preservation" / "scripts" / "check_visual.py").read_text(encoding="utf-8")
        for text, neighbour in ((editor, "diff_drawio.py"), (visual, "check_drawio.py")):
            self.assertIn("diagram-validation-and-evidence", text)
            self.assertIn(neighbour, text)
            self.assertIn("__file__", text)

    def test_the_contract_is_this_packs_own(self):
        contracts = sorted(path.name for path in (self.APM / "instructions").glob("*"))
        self.assertEqual(["google-cloud-expert-designer-contract.instructions.md"], contracts)
        agents = sorted(path.name for path in (self.APM / "agents").glob("*"))
        self.assertEqual(["google-cloud-expert-designer.agent.md"], agents)


class LineLength(unittest.TestCase):
    def test_the_test_modules_stay_within_160_characters(self):
        for path in sorted((ROOT / "tests").glob("test_*.py")):
            long = [n for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1) if len(line) > 160]
            self.assertEqual([], long, path.name)


if __name__ == "__main__":
    unittest.main()
