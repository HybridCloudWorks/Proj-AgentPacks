# Agent Packs

<img src="docs/images/mark.svg" width="72" alt="">

Specialist agents, skills, instructions and prompts for architects and engineers, kept as source and installed into your AI client with [APM](https://github.com/microsoft/apm). Use them to frame a design, test it against Well-Architected and Cloud Adoption Framework guidance, record the decision, and carry it into infrastructure code, review and delivery.

[Code Workflow](https://github.com/saulpatinojr/Proj-Code_Workflow) and [Code Conductor](https://github.com/saulpatinojr/Proj-Code_Conductor) coordinate these specialists. Neither is required to use a pack.

Architecture comes first: requirements, trade-offs and recorded decisions. The packs supply the expertise, a workflow or orchestrator coordinates it, and checks, evidence and a human decision govern what ships. Security applies at every step. AI agents assist; architects and reviewers stay accountable.

![Architecture is the entry point. Agent Packs supply specialists to Code Workflow or Code Conductor. Work is checked and a person decides. Security and governance apply at every layer.](docs/images/ecosystem.svg)

## Start from the architecture

| When you are | Start with |
|---|---|
| Framing a workload or a landing zone | `azure-cloud-architect`, `aws-cloud-architect`, `google-cloud-architect` |
| Drawing it | `azure-expert-designer`, `aws-expert-designer`, `google-cloud-expert-designer` |
| Building it | `terraform-expert-engineer`, `ansible-expert-engineer`, `docker-senior-engineer`, `github-expert-engineer`, the Python and TypeScript packs |
| Challenging a change before it merges | `infrastructure-pr-reviewer`, `cloud-prepress-reviewer` |
| Assessing, testing and auditing its security | `cloud-cybersecurity-engineer` |
| Running and explaining it | `finops-professional-practitioner`, `cloud-documentation-archivist` |
| Teaching it in public: posts, editorials, reviews, newsletters, podcast transcripts | `technical-content-producer` |
| Keeping architecture diagram skills installed, current and drift-checked in any repository | `architecture-drift-guardian` |

Install one, then ask its agent for a design or a review:

```bash
apm install hybridcloudworks/Proj-AgentPacks/azure-cloud-architect-pack#azure-cloud-architect-v1.8.2
```

## Framework coverage

| | Azure | AWS | Google Cloud |
|---|---|---|---|
| Well-Architected | Five pillars | Six pillars | Six pillars |
| Adoption framework | Cloud Adoption Framework | AWS CAF perspectives | Not covered |
| Landing zones | Yes | Yes | Yes |
| Decision records | Yes | Yes | Yes |
| Separate security reviewer agent | No (security skill) | No (security skill) | Yes |

This is guidance for agents. It does not certify an architecture, replace a formal Well-Architected review, or establish compliance.

## Security and governance

Pack instructions call for human approval before consequential actions, and several packs ship a separate read-only security reviewer (Cloudflare, containers, Google Cloud, Python, TypeScript). How far a limit is enforced depends on your client; see **Standard** below. Keep your host's sandbox, identity and approval controls in place.

## From design to delivery

*Forward deployed engineering (FDE)*, as used here, means carrying an architecture into a working, validated solution close to the problem it solves. *Hypervelocity Engineering (HVE)* is AI-assisted delivery that stays disciplined. Microsoft's [HVE Core](https://github.com/microsoft/hve-core) states the principle as "AI carries the rules, humans keep the judgment." These packs use it as a methodological reference. They do not depend on it, are not built on it, and are not affiliated with or endorsed by Microsoft.

## Standard

A pack is an APM package. Its canonical source is `apm.yml` plus the `.apm/` folder: `agents/*.agent.md`, `skills/<name>/SKILL.md`, `instructions/*.instructions.md`, `prompts/*.prompt.md`. Everything a client reads is generated from that source, by APM or by the Code Workflow installer. Packs carry no hand-built vendor folders and no committed archives.

Each top-level `*-pack` folder is one pack built to the master prompt kept in Code Workflow at `docs/agent-pack-prompt.md`.

Agents declare no `tools` field. What each may do is written as intents in `compatibility/tool-permissions.yml`, and an agent whose intent has no `edit` (and is not `inherit`) also carries the matching `disallowedTools` line; `validate_pack.py` fails when they differ and prints the line it expects. Only clear reviewers are read-only. A specialist that is not a reviewer but must write its own handoff and evidence files declares `handoff` instead of `edit`: its line drops only Write, Edit and NotebookEdit, so web, delegation and MCP stay denied, and which files it writes is a rule it follows, not one the host enforces. One agent, the Notion governance reviewer, declares `notion-read`: it keeps MCP so it can read Notion, is denied Notion's write tools by name, and keeps every other server's tools. Claude Code 2.1.178 or later enforces it while the work runs as that agent (a subagent, or `claude --agent`); a skill or slash command used from another session keeps that session's tools. Codex and Kiro agent files carry no tool limit, APM writes no Gemini agents, and Copilot CLI ignores the line with a warning (tried on 1.0.121). Claude Code has two exceptions of its own: a teammate in an agent team keeps `SendMessage` and the task tools whatever the line says, and before 2.1.326 some cloud sessions still offered the artifact tools. A kept shell can still write files and change external systems, so an agent that keeps one needs the host's sandbox or a read-only identity. On macOS and Linux, Claude Code searches through the shell, so a limited agent without one has no search tool there and works from the file paths the primary gives it.

Install one pack into a project with APM:

```bash
apm install hybridcloudworks/Proj-AgentPacks/python-distinguished-engineer-pack#python-distinguished-engineer-v2.6.0
```

Code Workflow installs packs into the user profile so they work in every repository; see that project's docs.

## Packs

Status is the shared validator's result with an APM install check for every target, run on 2026-12-08 (2026-12-09 for the Cloud Cybersecurity, Docker, FinOps, Google Cloud Architect and Python packs); each pack's `VALIDATION_REPORT.md` has its date. Every pack meets the standard.

| Pack | Version | Agents | Skills | Status | Notes |
|---|---|---|---|---|---|
| ansible-expert-engineer-pack | 1.2.1 | 1 | 10 | PASS | Examples, templates and prompts gap-filled. |
| apple-code-reviewer-pack | 2.0.1 | 1 | 6 | PASS | Examples, templates and prompts gap-filled. |
| architecture-drift-guardian-pack | 1.0.0 | 2 | 4 | PASS | Validated 2026-12-20 with an APM install check. Installs, pins, upgrades and drift-checks the open-source [Archify](https://github.com/tt-a1i/archify) diagram skills (Apache-2.0) the one prescribed way; its commands were run against v3.4.0 in a scratch repository. |
| aws-cloud-architect-pack | 1.8.2 | 1 | 19 | PASS | Examples, templates and prompts gap-filled. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| aws-expert-designer-pack | 1.8.2 | 1 | 10 | PASS | Examples, templates and prompts gap-filled. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| azure-cloud-architect-pack | 1.8.2 | 1 | 20 | PASS | Leaked copy of the AWS agent removed. Examples, templates and prompts gap-filled. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| azure-expert-designer-pack | 1.8.2 | 1 | 10 | PASS | Examples, templates and prompts gap-filled. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| cloud-cybersecurity-engineer-pack | 1.0.1 | 4 | 31 | PASS | Written with the Cloud Cybersecurity skill collection (Apache-2.0) as reference knowledge. |
| cloud-documentation-archivist-pack | 1.2.1 | 1 | 18 | PASS | Examples, templates and prompts gap-filled. |
| cloud-prepress-reviewer-pack | 2.0.1 | 1 | 15 | PASS | Leaked copy of the AWS agent removed. Examples, templates and prompts gap-filled. |
| cloudflare-subject-matter-expert-pack | 1.1.0 | 3 | 11 | PASS | Generated from the CloudFlare skill collection. |
| docker-senior-engineer-pack | 1.2.0 | 3 | 6 | PASS | Generated from the Docker skill collection. |
| finops-professional-practitioner-pack | 1.2.0 | 3 | 8 | PASS | Generated from the FinOps skill collection. |
| github-expert-engineer-pack | 1.2.1 | 1 | 18 | PASS | Examples, templates and prompts gap-filled. |
| google-cloud-architect-pack | 1.8.0 | 3 | 22 | PASS | Generated from the Google Cloud skill collection. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| google-cloud-expert-designer-pack | 1.0.1 | 1 | 10 | PASS | Google Cloud counterpart of the AWS and Azure designer packs; separate from google-cloud-architect-pack. Ships its own copy of the five Draw.io skills (AWS, Azure and Google Cloud diagrams). |
| hypervelocity-engineer-pack | 1.2.2 | 1 | 9 | PASS | Examples, templates and prompts gap-filled. |
| infrastructure-pr-reviewer-pack | 2.0.1 | 1 | 8 | PASS | Examples, templates and prompts gap-filled. |
| microsoft-certified-trainer-pack | 1.1.1 | 5 | 18 | PASS | |
| notion-subject-matter-expert-pack | 1.1.0 | 2 | 7 | PASS | Generated from the Notion skill collection. |
| python-distinguished-engineer-pack | 2.6.0 | 5 | 19 | PASS | Shares its agent-evaluation agent, four skills, agentic-security instruction and two prompts with the TypeScript pack. |
| technical-content-producer-pack | 1.1.0 | 2 | 13 | PASS | Validated 2026-12-28 with an APM install check. Ships no author-specific content: each author's voice profile, publication profile and workboard live in their own content workspace. |
| terraform-expert-engineer-pack | 1.2.1 | 1 | 9 | PASS | Examples, templates and prompts gap-filled. |
| typescript-distinguished-engineer-pack | 1.6.1 | 4 | 20 | PASS | Primary set explicitly; review verdicts defined. Examples, templates and prompts gap-filled. Shares its agent-evaluation agent, four skills, agentic-security instruction and two prompts with the Python pack. |

`hypervelocity-engineer-pack` covers GitHub Agentic Workflows, agent composition, token cost, guardrails and review feedback. It is one aspect of AI-assisted delivery, not an implementation of HVE Core.

Orchestrators are not packs: each client's main coordinating agent is generated per desktop from the tools found there and the agents and skills selected, so it lives in `orchestrators/` until the orchestrator standard is defined. The Codex orchestrator seed, formerly `codex-agentic-orchestrator-pack`, is kept there unchanged as reference.

Five packs were generated from third-party skill collections: Notion, CloudFlare, Docker, Google Cloud and FinOps. The Cloud Cybersecurity pack was written in the same staging workspace and passed the same independent checks, with its collection used as reference knowledge only.

## Automation (GitHub Actions)

This repository is public, so GitHub-hosted runners are free. Model usage is not: generation draws on a Claude subscription.

| Workflow | Runs when | What it does |
|---|---|---|
| `validate` | Every push and pull request; weekly; manually | Tooling tests, an install-collision check that fails when two packs ship a primitive of the same name with different content, and `validate_pack.py --install-check` for each pack. Push and pull request cover changed packs on Linux with the pinned APM (`tooling/apm-version.txt`). The weekly run covers every pack on Linux, Windows and macOS with the newest APM. |
| `release` | A tag `<pack-name>-v<version>` is pushed | Checks the tag matches `apm.yml`, validates, builds, and attaches the archives and `SHA256SUMS.txt` to a GitHub release. |
| `watch apm` | Weekly | Opens an issue when an APM release is newer than the pinned version. |
| `watch diagram sources` | Weekly; on changes to its inputs | Rebuilds the icon catalog from the newest draw.io release, compares it with each cloud pack's own copy, and confirms each provider's current icon release on its official page (`tooling/diagram-facts.json`). Opens one issue when either changed. |
| `generate pack` | Manually, by the repository owner | Generates a pack from a public reference repository with Claude Code, runs the engine's checks, and opens a pull request. Needs the secret `CLAUDE_CODE_OAUTH_TOKEN` from `claude setup-token`. |

Generated packs always arrive as pull requests on a `pack/<name>` branch; merging one is the approval. Locally, `python tooling/generate_pack.py publish staging/<name>` does the same.

To release a pack: `git tag -a python-distinguished-engineer-v2.6.0 -m "python-distinguished-engineer-pack 2.6.0" && git push origin python-distinguished-engineer-v2.6.0`. Tag a commit on `main`: a tag runs the release and publish workflows as they are in the tagged commit. Push each release tag with its own `git push`: GitHub starts no workflow for tags when more than three are pushed at once, so a batch push creates no releases.

Without a terminal: open `https://github.com/saulpatinojr/Proj-Agent_Packs/releases/new?tag=python-distinguished-engineer-v2.6.0&target=main` with the pack's own tag in place of the example, and click **Publish release**. GitHub creates the tag and an empty release, and the `release` workflow then adds the notes and the archives. Text typed in the description box stays at the top of the notes; left empty, the pack's description from `apm.yml` is used.

## Working on packs

Edit in a normal git clone, not in a synced folder. Shared tooling lives in `tooling/` at the repository root; packs carry only their own helper scripts.

Some primitives (skills, agents, instructions and prompts) ship under the same name, with identical content, in several packs, so installing any of those packs leaves the same file in place. The Python and TypeScript packs share an agent, four skills, an instruction and two prompts. Each pack owns its copy under its `.apm/` folder; there is no central copy and nothing synchronizes them. To change one, make the same edit in every pack that ships it; `python tooling/check_collisions.py --strict`, which the `validate` workflow runs, fails when same-named copies differ, and a tooling test fails when either pack drops one.

The six AWS, Azure and Google Cloud packs each own their copy of the five Draw.io skills, under the pack's `.apm/skills/` folder. Nothing synchronizes those copies: edit the skill in the pack and release it with the pack. The packs install the skills under the same names, so `python tooling/check_collisions.py --strict`, which the `validate` workflow runs, fails when two packs ship an agent, skill, instruction or prompt of the same name with different content. A pack that changes its copy carries the same change in the other packs or renames its skill. The record is in [the Draw.io decision log](docs/architecture/DRAWIO_WP0_DECISION_LOG.md#pack-owned-drawio-skills-the-foundation-is-retired-2026-12-08).

```bash
python tooling/validate_pack.py <pack> --install-check   # writes <pack>/VALIDATION_REPORT.md
python tooling/build_pack.py <pack>                      # writes <pack>/dist/ and the catalog
python tooling/restructure_pack.py <v1 folder or zip> <new folder> --prompt <master prompt>
```

`restructure_pack.py` converts a prompt-v1 pack to the current layout deterministically and then prints the content checks a person must resolve by hand. `dist/` is ignored by git.

## Reviewed pack presets

[`pack-presets.yml`](pack-presets.yml) is the versioned mapping from repository file patterns to optional pack suggestions and their reasons. Changes are reviewed by pull request here, and Code Conductor reads the file from the same mirrored catalog commit as `apm.yml`. No match means no suggestion. Suggestions go through Code Conductor's existing plan, review, and apply flow; a preset never installs packs silently or globally.

## Where to install from

The catalog is installed from **`hybridcloudworks/Proj-AgentPacks`**, a mirror of this repository's `main` and release tags that the `publish` workflow pushes on every merge and tag. This repository is where packs are written and reviewed; that one is the address in every install line:

```bash
apm install hybridcloudworks/Proj-AgentPacks                                  # the whole catalog, each pack at its release tag (root apm.yml)
apm install -g hybridcloudworks/Proj-AgentPacks                               # the same, into the user profile for every client
apm install hybridcloudworks/Proj-AgentPacks/<pack>#<pack-name>-vX.Y.Z        # one pack
```

`apm.yml` at the root lists every pack at its current release tag; `python tooling/root_manifest.py` regenerates it and CI checks it is current. A version bump names its tag there before the tag is pushed, so `publish` mirrors the tags first and holds `main` back, failing the run, until every tag `apm.yml` names exists (`python tooling/root_manifest.py --check-tags` lists any that are missing). Push the missing tags and the next run mirrors `main`. A released pack is frozen: changing a pack that is already tagged at its version needs a version bump in the same pull request, because the catalog install fails with a content hash mismatch while a pack on `main` differs from its release tag. `python tooling/root_manifest.py --check-released`, which the `validate` workflow runs, fails when that happens.

### Publishing authentication (one-time, repository owner)

The `publish` workflow authenticates as a **GitHub App**, never a personal token: each run mints a one-hour installation token scoped to `hybridcloudworks/Proj-AgentPacks` alone ([`actions/create-github-app-token`](https://github.com/actions/create-github-app-token), pinned by commit).

1. Under the owner's account: **Settings → Developer settings → GitHub Apps → New GitHub App**. Name `AgentPacks Publisher`; homepage this repository's URL; **Webhook: Active off**; *Repository permissions → Contents: Read and write*, nothing else; *Where can this app be installed: Any account* (the app is owned by the person but installed on the organization). Create it and note the **App ID** (a number).
2. On the app's page: **Generate a private key** (a `.pem` download). Then **Install App → HybridCloudWorks → Only select repositories → AgentPacks**; do not install it on the personal account.
3. In `saulpatinojr/Proj-Agent_Packs` → Settings → Secrets and variables → Actions: **variable** `AGENTPACKS_PUBLISH_APP_ID` = the App ID (a number); **secret** (not a variable) `AGENTPACKS_PUBLISH_APP_PRIVATE_KEY` = the full contents of the `.pem` file. From PowerShell, with the key in Downloads: `gh variable set AGENTPACKS_PUBLISH_APP_ID -R saulpatinojr/Proj-Agent_Packs -b <id>` and `gh secret set AGENTPACKS_PUBLISH_APP_PRIVATE_KEY -R saulpatinojr/Proj-Agent_Packs -b (Get-Content -Raw <path to the .pem>)`, then check `gh secret list` before deleting the local `.pem`.
4. Actions → `publish` → **Run workflow** once; it mirrors `main` and every tag. From then on it runs on each merge to `main` and each release tag.

The app has no access to this repository or to anything else in the organization, and the private key never leaves the repository secret.
