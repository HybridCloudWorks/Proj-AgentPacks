# Shared primitives

A shared primitive is a skill, agent, instruction or prompt that ships under the same name, with identical content, in several packs. Every pack installs it into the same user-profile folder, so whichever pack is installed last overwrites the copy with the same files and nothing is lost. A primitive that only shares a name, with different content, is a real install collision; `tooling/check_collisions.py` reports those.

This folder holds the one canonical copy of each shared primitive, laid out like a pack's `.apm/` folder: `skills/`, `agents/`, `instructions/` and `prompts/`. `consumers.json` lists the packs that ship each one.

## Cloud diagrams: AWS, Azure and Google Cloud

| Primitive | What it covers | Shipped by |
|---|---|---|
| skill `drawio-core-generation` | Creating and editing Draw.io diagrams for one provider or several together: generation path, each provider's current icon library, and boundary nesting rules | the AWS, Azure and Google Cloud architect packs, and the AWS, Azure and Google Cloud designer packs |
| skill `diagram-validation-and-evidence` | Structural, icon-currency, boundary and evidence checks, with `scripts/check_drawio.py` and its generated draw.io icon catalog, and `scripts/diff_drawio.py`, the semantic diff of an edited diagram against its original and an approved change manifest | same six packs |
| skill `drawio-render-export-and-review` | Draw.io Desktop export options and rendered review, including how each provider's icons fail visibly | same six packs |
| skill `drawio-xml-authoring` | Provider-neutral Draw.io XML: file structure, stable IDs, and `scripts/edit_drawio.py`, the targeted editor that changes one cell under an approved change manifest and leaves every other byte alone | same six packs |
| skill `drawio-visual-quality-and-preservation` | The COMPACT, STANDARD and DETAILED layout modes, static visual checks and the communication matrix in `scripts/check_visual.py`, and how a visual finding is corrected without redrawing | same six packs |

Cloud providers mostly share concepts, so these skills hold one workflow and a reference per provider.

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
2. For a Draw.io foundation skill, raise that skill's version and the foundation version in `foundation.json` (see below).
3. Run `python tooling/sync_shared.py --dry-run` to see what would be created, updated or refused. It writes nothing.
4. Run `python tooling/sync_shared.py`. It copies each primitive into every listed pack, regenerates `tests/skill-coverage.yml` for each pack whose skills changed, and updates `checksums.json`.
5. Bump the version in each changed pack's `apm.yml`, validate the packs, and open one pull request.

CI runs `python tooling/sync_shared.py --check`, which fails when a copy differs from this folder, when a pack that is not listed ships a primitive with a shared name, when `checksums.json` is out of date, or when `foundation.json` is invalid.

## Python version

Python 3.14 is the minimum supported version for the Draw.io tooling: `check_drawio.py`, `diff_drawio.py`, `edit_drawio.py`, `check_visual.py`, `tooling/build_icon_catalog.py`, `tooling/check_vendor_facts.py`, `tooling/sync_shared.py` and their tests. Develop, validate and run regression tests on Python 3.14 or later; compatibility with 3.9 or 3.12 is not a goal.

`skills/diagram-validation-and-evidence/SKILL.md` states the same minimum from foundation 1.1.1. One place does not match yet, and it is tracked in `docs/architecture/DRAWIO_WP0_DECISION_LOG.md`: the `validate`, `release` and `generate pack` workflows serve every pack and run Python 3.12. Only `watch diagram sources`, which is Draw.io-only, runs 3.14.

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

## Draw.io foundation versions

`foundation.json` is maintained by hand. It names the Draw.io foundation skills (`drawio-core-generation`, `diagram-validation-and-evidence`, `drawio-render-export-and-review`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`), the version of the set, the version of each skill, and the foundation version each of the five consuming packs was validated against. `consumers.json` remains the list of which packs ship which skill.

`sync_shared.py` refuses to synchronize when:

- a version is not a semantic version such as `1.0.0`;
- a foundation skill is not shipped by exactly the packs listed under `consumers`;
- a pack declares a foundation version with a different major version, or one newer than the foundation;
- a foundation skill's content changed since the last synchronization and its version was not raised, or a skill's version was raised and the foundation version was not;
- a version went down;
- a skill left `foundation.json` and the foundation's major version was not raised.

These version rules compare against `checksums.json` in the working tree. They guard the person running the synchronization; they do not compare against the base branch or against released tags, so a reviewer still checks that a foundation change carries a version change.

The record is not shipped inside the packs, so an installed copy cannot yet be checked without this repository.

## Keeping the diagram facts current

- `skills/diagram-validation-and-evidence/scripts/icon_catalog.json` is generated by `python tooling/build_icon_catalog.py --tag <draw.io tag>` from draw.io's public source. It records every AWS, Azure and Google Cloud palette entry: palette title, form, default size and full style, so the checker can catch icons that draw incompletely or recoloured, and `check_drawio.py --find "<product>"` can print the style to copy. Do not edit it by hand. The current catalog was built from draw.io 32.8.2.
- A few draw.io palette entries cannot be taken as they are. Four Azure palette paths differ in letter case from their file and draw a broken image; the catalog records the file's spelling. Where draw.io offers one Azure product under several paths, or Microsoft publishes the icon outside the Azure set (Microsoft Entra ID), `skills/diagram-validation-and-evidence/scripts/icon_preferences.json` names the file to use, the superseded paths, and the reason, render evidence, sources and verification date of each choice. It is the one place these choices live, maintained by hand because they are verified facts, not draw.io data: `check_drawio.py --find` ranks and marks entries from it, the checker reports a superseded file (an error with `--strict`), and `providers.md` points to it. Re-check it whenever the catalog or a Microsoft icon set changes; `build_icon_catalog.py --check` reports any path it names that a new draw.io release no longer offers.
- `diagram-facts.json` ties each provider's current icon release, and the facts `providers.md` states about it, to a marker on its official page. Run `python tooling/check_vendor_facts.py --facts shared-primitives/diagram-facts.json` after changing either.
- The weekly `watch diagram sources` workflow rebuilds the catalog from the newest draw.io release, compares icon lists and palette styles with the committed catalog, and checks the markers. It opens one issue when anything changes, with the steps to adopt the change. `build_icon_catalog.py` exits 1 only for a real change and 2 when it could not fetch or parse draw.io's source; exit 2 fails the run without opening or commenting on the issue.
- A tooling test runs `check_drawio.py --strict` on every committed `.drawio` file, so templates, fixtures and examples cannot teach an icon that draws wrongly.
