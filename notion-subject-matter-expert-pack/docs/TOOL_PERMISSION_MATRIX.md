# Tool and permission matrix

| Agent | Read and search | Edit local files | Execute | Web | Notion read | Notion write | Delegate |
|---|---|---|---|---|---|---|---|
| notion-subject-matter-expert | Authorized workspace and repository | Drafts, integration code and tests in the user's repository | The pack's check scripts and the project's tests | Official Notion and vendor documentation | Within task scope | Level 1 as requested; Level 2 after explicit approval | notion-governance-reviewer |
| notion-governance-reviewer | Assigned content and change lists | None | None | None | Only what the primary hands over | None | None |

## Tool contracts

- Read and search: needed for discovery and evidence. Stay within the task's scope; do not browse unrelated private pages. Level 0.
- Edit: local drafts, integration code and tests in the repository the user is working in. Level 1. Preserve the user's changes.
- Execute: the pack's `tooling/` scripts and the project's own test commands. Shell access can write files and reach the network, so it is never a read-only guarantee; the reviewer gets none.
- Web: reading official Notion and vendor documentation for current facts. Do not send workspace content in queries without approval.
- Notion read: search, fetch and data-source queries. The connector's identity decides what is reachable; the agent narrows further to the task.
- Notion write: create, update, move, duplicate, archive, comment, schema and sharing operations, gated by the approval matrix. Every write is confirmed by fetching the result.
- Delegate: the primary may launch the reviewer where the host supports subagents.

## How permissions are declared

Canonical agents in `.apm/agents` carry no `tools` field. APM copies agent frontmatter verbatim to Claude Code and GitHub Copilot, drops it for Codex, and rejects anything outside Kiro's capability tags, so no single `tools` value is valid everywhere. Each agent's intended permissions are declared in `compatibility/tool-permissions.yml` as intents (read, edit, shell, web, delegate) plus a `notion` line naming the Notion operations it should receive. `compatibility/capability-map.yml` records the per-vendor translations an installer applies, with the user's Notion MCP server name substituted.

On an APM install, an agent whose intent has no `edit` carries a `disallowedTools` line, which Claude Code enforces while the work runs as that agent (a subagent, or `claude --agent`); a skill or slash command used from another session keeps that session's tools. An agent that may edit, or whose intent is `inherit`, gets the host's full tool set. Codex, Kiro and Gemini get no tool limit from the pack, and Copilot is not known to enforce the line. The reviewer is denied every MCP tool, because a deny list cannot keep a server's read tools and drop its write tools without knowing the server's name; it reviews what the primary fetched and put in the handoff. Real access control comes from the connector's sign-in identity, Notion's sharing settings and the host's permission prompts. Codex subagents inherit the parent session's sandbox and approvals.
