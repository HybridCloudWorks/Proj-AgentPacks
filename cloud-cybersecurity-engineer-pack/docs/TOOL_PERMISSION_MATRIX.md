# Tool and permission matrix

## Intents per agent

Declared in `compatibility/tool-permissions.yml`.

| Agent | Intent |
|---|---|
| cloud-cybersecurity-engineer | delegate, edit, read, shell, web |
| security-control-reviewer | read |
| security-evidence-collector | handoff, read, shell |
| penetration-test-operator | handoff, read, shell |

## What each agent uses its tools for

| Agent | Read and search | Edit | Shell | Web | Delegate | Changes to systems |
|---|---|---|---|---|---|---|
| cloud-cybersecurity-engineer | Workspace and supplied material | Scopes, plans, registers, reports and drafts in the approved workspace | The pack's checking scripts, installed static tools on local files, read-only cloud CLI commands on named targets | The issuing bodies' sites and provider documentation, to confirm versions | The three specialists | Only an explicitly approved, exact Level 2 action |
| security-control-reviewer | The assigned controls, evidence files and manifest | None | None | None | None | None |
| security-evidence-collector | The assigned targets' CLI output and local files | Its own handoff and evidence files only | Level 1 inspection commands and installed static scanners on local files | None | None | None |
| penetration-test-operator | The rules of engagement, the assigned test cases and their output | Its own handoff and evidence files only | The test cases the rules of engagement list, one command at a time, each after a scope check | None | None | Only what an assigned test case does inside the rules of engagement, with cleanup recorded |

## Tool contracts

- Read and search: Level 0. Record the paths and documents behind each fact.
- Edit: Level 1 in the approved workspace. Preserve the user's work, never alter an original evidence file, and review the final diff.
- Shell: Level 1 only for the checking scripts, static tools on local files and read-only inspection of named targets. Every active test command is Level 2 under rules of engagement.
- Web: the issuing body's own site and provider documentation. No source code, secrets, findings, indicators or customer data in a query. Sending a file, hash or indicator to an external service is Level 2.
- Delegate: send only the handoff fields in the contract. The primary keeps accountability.
- Changes to systems: absent from every default profile, and added only for an explicit, scoped, user-authorized action.

## The honest limits of a shell

A shell can run anything the identity behind it is allowed to do. That has four consequences the pack states openly instead of hiding.

1. No tool limit makes a shell read-only. The same command line that lists a resource can delete it. For the evidence collector, "Level 1 only" is a rule the agent follows. The real limit is the read-only identity it runs as and the host's approval settings.
2. No tool limit keeps a shell inside a target list or a time window. The penetration test operator can reach a host that is not in scope. The scope check it runs before each command (`scope_guard.py`) compares the command's target and time with the rules of engagement and tells the agent to stop. It does not block anything. The real limit is the identity, the network position, the host's approval settings and the signed rules of engagement.
3. No tool limit scopes file writes to a path. The collector and the operator hold the file-writing tools so they can write their own handoff and evidence files. Which files they write is a rule they follow.
4. A shell can reach the network. The collector and the operator are denied the web tools, but a shell command can still make a network request. The denial removes a convenient route; it does not isolate the agent.

Both shell-holding specialists say this in their own bodies, and their returns state that the limit was a rule they followed. If stronger isolation is needed, run them in a sandboxed host profile with a dedicated identity and an egress policy. The pack cannot provide that.

The control assessor has no shell, so none of this applies to it. On macOS and Linux a profile without a shell may have no search tool; the assessor then asks the primary for file paths and lists what it could not examine.

## How permissions are declared

No agent file under `.apm/agents` has a `tools` field, because no single value would work everywhere: APM passes the field unchanged to Claude Code and GitHub Copilot, which use different tool names, removes it for Codex, and refuses the agent for Kiro unless every value is a Kiro capability tag.

The intended permissions are written instead as intents (read, edit, handoff, shell, web, delegate) in `compatibility/tool-permissions.yml`, with per-client translations in `compatibility/capability-map.yml` for installers that generate vendor files.

- An agent whose intent has no `edit` carries a `disallowedTools` line matched to its intent. Claude Code enforces it while the work runs as that agent (a subagent, or `claude --agent`). A skill or command used from another session keeps that session's tools.
- `handoff` lifts only the file-writing tools. Every other limit stays, so the collector and the operator are still denied web, delegation and MCP tools.
- The primary may edit, so it carries no `disallowedTools` line and gets the host's full tool set.
- Codex and Kiro agent files carry no tool limit from the pack, and Gemini CLI receives no agents. The repository validator records that Copilot CLI 1.0.121 ignored the line with a warning in one run on 2026-12-08. Copilot in VS Code and on GitHub was not tried.

In every client, the limits that actually hold are the host's permission and approval settings and the identity the agent runs as.
