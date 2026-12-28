# Technical Content Producer agent pack

Version 1.1.0. Built to agent-pack-prompt v2.3. One user-facing primary agent, one optional independent reviewer, thirteen skills, two instruction files and twelve prompts for writing technical content in an author's own voice: blog posts, editorials, product and service reviews, newsletters and podcast episodes as transcripts.

## What is in the pack

- `apm.yml` and `.apm/`: the canonical source. `agents/`, `skills/` (four with their templates, one with its catalog, one with its rubric, one with its layouts), `instructions/`, `prompts/`. Every vendor file is generated from here.
- `docs/`: agent, skill and prompt inventories, approval, handoff, permission, security, evaluation and maintenance documents, design decisions and source traceability.
- `compatibility/`: capability map, compatibility matrix, optional skills, vendor sources, and `tool-permissions.yml` (each agent's intended permissions).
- `hooks/`: helper scripts for a workspace preflight and a draft lint. Nothing here is installed as a native hook.
- `examples/`: worked workflows for each format, including a blocked outcome.
- `templates/`: skeletons for each format, the review report, the review request and the completion report.
- `tests/`: unit tests, synthetic fixtures, capability coverage, trigger cases, the report contract and the generated skill coverage.
- `tooling/`: pack-specific helpers (draft lint and preflight, completion contract check). Validation and build tooling is shared at the repository root.
- `AGENT-PACK-README.md` and `VALIDATION_REPORT.md` are produced by the shared build and validation tooling.

## How it works

1. The producer reads three files in the content workspace's `.content-studio/` folder: the voice profile, the publication profile and the workboard. It creates any that are missing from the author's samples and the site's own writing guide.
2. It picks the piece on the workboard, builds a claim ledger with a primary source for every claim, drafts in the author's voice, and runs a self-edit gate.
3. It hands the draft to the read-only reviewer, which checks claims, code, voice, format, integrity and disclosure and returns a verdict: SIGN_OFF, SIGN_OFF_WITH_FIXES or CHANGES_REQUIRED.
4. With a sign-off and the fixes applied, it packages the piece for the publication and stops. Publishing, scheduling and sending wait for the author.

The pack ships no author-specific content. Each author's voice, site rules and plan live in their own workspace.

## Install

Into a project with APM, for the clients that project uses:

```bash
apm install saulpatinojr/Proj-Agent_Packs/technical-content-producer-pack --target claude,copilot,codex
```

Into the user profile, so the pack works in every repository: use the Code Workflow installer. APM's `-g` install covers Claude Code fully but leaves Copilot agents at project scope and does not deploy Codex instructions.

## Use

Invoke `technical-content-producer` from the client's agent picker, or use a prompt such as `draft-blog-post`, `write-podcast-episode` or `review-draft`. The reviewer is not user-invocable; the producer delegates to it.

## Permissions and approvals

Canonical agents declare no `tools`; see `docs/TOOL_PERMISSION_MATRIX.md` and `compatibility/tool-permissions.yml`. Anything that publishes, schedules, sends, uploads, contacts a person or shares an unpublished draft is Level 2 and needs the author's explicit approval (`docs/APPROVAL_MATRIX.md`). Written instructions are not access control; keep CMS and email credentials out of the session unless the author is publishing.

## Build and validate

```bash
python ../tooling/skill_coverage.py .                 # regenerate tests/skill-coverage.yml
python ../tooling/validate_pack.py . --install-check   # shared validator; writes VALIDATION_REPORT.md
python -m unittest discover -s tests                   # pack unit tests only
```

Archives and the artifact catalog are build outputs of the shared tooling and are not committed.
