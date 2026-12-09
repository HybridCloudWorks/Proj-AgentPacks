# Design decisions

## Original decisions (version 2.0.0)

1. Recreate Python Distinguished Engineer from its user specification and later primary/specialist clarification. The existing trainer pack is an independent artifact; none of its curriculum or persona content is imported.
2. Keep the established canonical .apm source, uppercase DESCRIPTION/VALIDATION_REPORT, authoring prompt, compatibility/docs/tests/tooling/hooks, instructions/prompts/examples/templates, vendor targets and archive families. Copilot retains the exact five-agent/eighteen-Skill/five-instruction/ten-prompt/six-example map.
3. One user-facing primary owns all workflows. Specialists remain optional and in the same agents directory. Copilot uses user-invocable false for specialists and agent delegation on primary; other hosts use documented role/config capabilities without a false universal picker promise.
4. Security gets read/search only, since shell access would defeat a genuine read-only boundary. Performance gets bounded measurement without edit. Tests/eval workers have narrowly assigned edits, with host policy enforcing actual execution permissions.
5. No generic browser/test/mcp tool aliases. External tools and SDKs require independently verified identity/scope; none is preinstalled. Codex approval/sandbox inheritance is documented accurately.
6. Hooks inspect metadata and completion evidence deterministically; they do not auto-run arbitrary repository scripts or approve actions. Missing post-session evidence requests one correction then returns a bounded failure status to avoid loops.
7. Build from an explicit manifest into deterministic archives, omitting cache/legacy files. Generate an ordered full-content artifact catalog and verify archive bytes, paths, parity and embedded report freshness.
8. APM-friendly means preserved source layout and manifest; no undocumented APM schema/version compatibility claim. Live client invocation, cloud behavior and provider evaluation require separate evidence.

## 2026-10-18: restructured to agent-pack-prompt v2

- `apm.yml` limited to APM-defined fields; `targets` declared (copilot, claude, codex, kiro, gemini, agent-skills).
- Instructions and prompts moved under `.apm/` so APM generates `.github/instructions`, `.claude/rules`, `.kiro/steering`, Claude commands, Copilot prompts and Gemini commands from one source.
- Hand-built `targets/` removed; vendor packages are produced by `tooling/build_pack.py` through `apm install` into a scratch project.
- `tools` removed from agents in favour of `compatibility/tool-permissions.yml` (see TOOL_PERMISSION_MATRIX.md).
- Native hook JSON moved to `hooks/samples/`; see hooks/README.md.
- Repository-level `copilot-instructions.md` moved to `examples/repository/` as an optional extra for GitHub Copilot code review.
- Archives are build outputs under `dist/`, not committed. The artifact catalog lists files instead of embedding them.

## Shared Python and TypeScript primitives (2.2.0, 2026-10-18)

- The Python and TypeScript Distinguished Engineer packs had shipped different files under the same names: the agent-evaluation-engineer agent, the skills agent-evaluation, agentic-workflow-design, playwright-validation and secure-agent-engineering, the agentic-security instruction, and the evaluate-agent and validate-web-flow prompts. Installed together into the user profile, whichever pack went last silently replaced the other's. In the instruction's case that also dropped the security rules for one language, because each version matched only its own file types.
- Each of these is now one shared copy, byte-identical in both packs and kept in sync from the repository's canonical copy; CI fails if a copy drifts.
- Unlike cloud providers, the two languages differ in concepts: runtime typing (neither enforces types at runtime, for different reasons), concurrency and cancellation (asyncio tasks against one always-running event loop with abort signals), package installation (source builds against npm lifecycle scripts), and test tooling (pytest against Vitest, Jest and Playwright Test). Each shared skill therefore decides the language from the code under change, carries a table of where the languages differ for that work, and keeps one reference per language. It translates concepts and never carries one language's code or idioms into the other.
- Because both languages are in every copy, either pack alone can handle code in either language; the other pack's deeper language skills are simply absent.
- The shared agent states no status names, because the two contracts define different ones; it follows the contract of the pack whose primary delegated the work. Its tool intent is the narrower of the two former sets: edit, read and shell, without web.
- The shared instruction applies to `.py`, `.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`, `.mjs` and `.cjs` files plus agent Markdown and MCP JSON files. The TypeScript version had also matched every Markdown, JSON and YAML file, which was broader than its rules need.
- The shared prompts carry no `agent` key, because one prompt cannot name both primary agents; Copilot then runs them with the active agent. Language-specific prompts with the same name in both packs (build-mcp-server, design-change, implement-feature, review-pull-request) still collide and await a naming decision.
- The `dist/` archives that were still tracked in git, contrary to the decision above that archives are build outputs, were removed from version control; the build produces them.

## Prompt names qualified (2.3.0, 2026-10-18)

Several packs shipped prompts under the same name with different content, so installing two of them into the user profile silently replaced one pack's slash command with the other's. This pack's prompts now carry the language or provider inside the name; the qualifier is never a prefix. Slash commands change accordingly.

| Old name | New name |
|---|---|
| `build-mcp-server` | `build-python-mcp-server` |
| `design-change` | `design-python-change` |
| `implement-feature` | `implement-python-feature` |
| `review-pull-request` | `review-python-pull-request` |

## Testing skill, runtime references and four workflows (2026-12-08)

- `python-testing` is a nineteenth skill. Before it, the test specialist was routed to the language, async and browser skills, and no skill said how to choose a test layer, a fixture scope or a test double, or how to reproduce a failure. It follows the repository's runner (pytest or unittest), adds no plugin or library without approval, and leaves browser journeys to playwright-validation and agent scoring to agent-evaluation.
- The Python-specific skills keep their short SKILL.md. Decision detail and version-dependent facts live in one `references/` file per skill (`testing.md`, `runtime.md`, `asyncio-runtime.md`, `profiling-tools.md`), each with the date and pages it was checked against and a list of statements that were not re-checked. A skill installed alone still carries its reference, so no reference points into another skill.
- `python-performance-analysis` has seven numbered steps instead of the template's four, because their order is the rule: baseline, reproduce, choose the tool by problem type, find the dominant cost, one targeted change, measure again on the same workload, check correctness. The read-only performance specialist measures and recommends; the primary edits.
- DEBUG, REFACTOR, OPTIMIZE and MODERNIZE are four prompts with the same parts: `## Inputs` (with a `Required:` line), `## Workflow` with `### Method`, `### Skills`, `### Boundaries` and `### Validation`, and `## Expected output`. `refactor-python-code` and `optimize-python-performance` are new; optimization no longer shares the debug prompt.
- The change-discipline rule (no file rewrites, no reformatting or renaming of unrelated code, no public signature change without authorization, out-of-scope edits listed in the report) is stated in full once, in the primary agent, with a path-scoped reminder in `python.instructions.md` and one sentence in the implement prompt.
- `tests/guidance-invariants.yml` lists statements these files must keep, the order of the performance procedure, and listed unsafe wordings that must not come back; `tooling/guidance_invariants.py` checks it and `tests/test_behavior.py` shows that the checker rejects the listed examples and a held-out list of unsafe sentences written in the test file, and accepts a held-out list of safe ones. It is a lexical regression check for the listed patterns: it does not detect arbitrary unsafe instructions or paraphrases (an independent probe with fresh wording found unsafe sentences it missed and legitimate ones it flagged), it can flag an unusual legitimate sentence, `must_hold` pins wording only, and none of it is proof of how a model behaves. The checker's docstring lists what is matched and the known limits, and a test keeps those documented limits true.
- `tests/trigger-cases.yml` inputs for the skills and prompts touched here are written as a user would phrase them. Ten older cases still repeat their skill's activation sentence; the test lists them and the list may only shrink.

## Tool limits (2.4.0, 2026-12-08)

An agent whose intent in `compatibility/tool-permissions.yml` has no `edit` now carries a matching `disallowedTools` line, and the shared validator fails when the two differ. Before this, the read-only rule was text only: APM-installed agents had every tool. A `tools` allow list stays ruled out because APM fails the install on Kiro. The security reviewer (`[read]`) is limited. The performance engineer (`[read, shell]`) was limited too in 2.4.0; it no longer is (see 2.6.0 below).

Claude Code enforces the limit while the work runs as that agent (a subagent, or `claude --agent`); a skill or slash command used from another session keeps that session's tools. Codex and Kiro agent files carry none, APM writes no Gemini agents, and Copilot CLI ignores the line with a warning (tried on 1.0.121).

The security reviewer has no shell, so on macOS and Linux, where Claude Code searches through the shell, it also has no search tool (documented, not run). Its instructions tell it to ask the primary for file paths. From the pack's side only a `tools` list would restore search, which is ruled out above.

## Performance engineer may write its handoff (2.6.0, 2026-12-09)

A specialist that cannot write a file cannot produce the durable handoff file that Code Workflow's controller requires, so a workflow that delegated to it stayed blocked (observed on 2026-12-09 with a read-only reviewer). The rule is now: an agent is read-only only when it is a clear reviewer. The ten reviewers keep their read-only intent and `disallowedTools` line. `python-performance-engineer` now declares `[handoff, read, shell]`. The `handoff` intent lifts only Write, Edit and NotebookEdit, so it keeps a `disallowedTools` line that still denies web, delegation, MCP and the other tools it does not declare. It may write only its own handoff and measurement output; it still proposes patches rather than editing source, and that limit is behavioural, as its shell already was. `python-security-reviewer` stays `[read]`.
