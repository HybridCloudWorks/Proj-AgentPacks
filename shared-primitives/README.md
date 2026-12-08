# Shared primitives

A shared primitive is a skill, agent, instruction or prompt that ships under the same name, with identical content, in several packs. Every pack installs it into the same user-profile folder, so whichever pack is installed last overwrites the copy with the same files and nothing is lost. A primitive that only shares a name, with different content, is a real install collision; `tooling/check_collisions.py` reports those.

This folder holds the one canonical copy of each shared primitive, laid out like a pack's `.apm/` folder: `skills/`, `agents/`, `instructions/` and `prompts/`. `consumers.json` lists the packs that ship each one. Today it holds one set, shared by the Python and TypeScript Distinguished Engineer packs.

## Programming languages: Python and TypeScript

| Primitive | What it covers | Shipped by |
|---|---|---|
| skill `agent-evaluation` | Scenario datasets, deterministic and judged checks, budgets and reports | the Python and TypeScript Distinguished Engineer packs |
| skill `agentic-workflow-design` | States, tools, memory, budgets, cancellation and handoffs | same two packs |
| skill `playwright-validation` | Browser journeys with Playwright for Python or Playwright Test | same two packs |
| skill `secure-agent-engineering` | Agent threats plus each language's dangerous APIs and supply chain | same two packs |
| agent `agent-evaluation-engineer` | The evaluation specialist both primary agents delegate to | same two packs |
| instruction `agentic-security` | Always-on security rules for `.py`, `.ts` and `.js` files and agent or MCP configuration | same two packs |
| prompts `evaluate-agent`, `validate-web-flow` | The workflows that run the evaluation and Playwright skills | same two packs |

Languages differ in concepts, not just names: runtime typing, concurrency and cancellation, package installation and test tooling all work differently. So each language skill picks the language from the code under change, carries a table of where the two languages differ for that work, and keeps one reference per language. It translates concepts between the languages and never carries one language's code or idioms into the other. Because both languages are in every copy, either pack alone can handle code in either language.

## Changing a shared primitive

1. Edit the copy here, never a pack's copy.
2. Run `python tooling/sync_shared.py --dry-run` to see what would be created, updated or refused. It writes nothing.
3. Run `python tooling/sync_shared.py`. It copies each primitive into every listed pack, regenerates `tests/skill-coverage.yml` for each pack whose skills changed, and updates `checksums.json`.
4. Bump the version in each changed pack's `apm.yml`, validate the packs, and open one pull request.

CI runs `python tooling/sync_shared.py --check`, which fails when a copy differs from this folder, when a pack that is not listed ships a primitive with a shared name, or when `checksums.json` is out of date.

## Python version

Python 3.14 is the minimum supported version for `tooling/sync_shared.py` and its tests. One place does not match: the `validate` workflow, which runs `sync_shared.py --check` and the tooling tests, runs Python 3.12. That is tracked in `docs/architecture/DRAWIO_WP0_DECISION_LOG.md`, which also holds the Python version note for the Draw.io scripts.

## Synchronization safeguards

`checksums.json` records the SHA-256 of every shared file as it was last synchronized. The checksum is taken over the file's bytes with CRLF line endings turned into LF, so it is the same on every operating system. `sync_shared.py` writes the file; do not edit it by hand.

The record is how synchronization tells a stale copy from an edited one:

| A pack's copy | State | What `sync_shared.py` does |
|---|---|---|
| Equals the copy here | current | Nothing |
| Does not exist, or is an empty folder | missing | Creates it |
| Equals the version synchronized last | outdated | Replaces it |
| Equals neither | conflict | Writes nothing anywhere and exits 1 |

A conflict means the copy was changed in the pack. Move the change into this folder, or discard it by naming the copy: `python tooling/sync_shared.py --overwrite <pack>/.apm/skills/<name>`. `--overwrite` replaces only the copies it names and is refused when it names a copy that is not in conflict.

Synchronization also writes nothing when a listed primitive's copy in this folder is missing or empty, because copying it would delete every pack's copy.

With no `checksums.json`, every copy that differs is a conflict. A listed pack that was skipped by an earlier run, because it had no `apm.yml` then, is also reported as a conflict when its copy is older than the record.

## Draw.io skills are no longer here

Until 2026-12-08 this folder also held the canonical copy of five provider-neutral Draw.io skills, called the Draw.io foundation: `drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence` and `drawio-render-export-and-review`. On that date they left this folder, together with `foundation.json`, which recorded their versions.

Each of the six cloud packs now owns its copy under `<pack>/.apm/skills/<skill>/`: `aws-cloud-architect-pack`, `aws-expert-designer-pack`, `azure-cloud-architect-pack`, `azure-expert-designer-pack`, `google-cloud-architect-pack` and `google-cloud-expert-designer-pack`. Nothing in this folder and nothing in `tooling/sync_shared.py` synchronizes them. A change to one of these skills is made in the pack, tested by the pack and released with the pack's own version. There is no foundation version.

The six packs still install these skills under the same names, so the first paragraph of this page still applies to them: identical copies are harmless, and `python tooling/check_collisions.py --strict`, which CI runs, fails when same-named copies differ.

`diagram-facts.json` moved to `tooling/diagram-facts.json`.

The record of the change, the list of the files that moved with their checksums, and the maintenance guidance that used to be on this page (the icon catalog, the icon preferences, the diagram facts, the weekly watch and the Python version of the Draw.io scripts) are in [the decision log](../docs/architecture/DRAWIO_WP0_DECISION_LOG.md#pack-owned-drawio-skills-the-foundation-is-retired-2026-12-08). The removed files remain in Git history.
