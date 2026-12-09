# Agent inventory

| Profile | Responsibility | Invocation | Declared intent (see TOOL_PERMISSION_MATRIX.md) |
|---|---|---|---|
| cloud-cybersecurity-engineer | Scoped security assessment, threat modeling, cloud posture review, authorized penetration testing, vulnerability management, detection and incident response, and audit-ready compliance evidence across AWS, Azure and Google Cloud. Owns integration and the completion report. | User-facing primary (`user-invocable: true`) | delegate, edit, read, shell, web |
| security-control-reviewer | Independent judgment of control design and operating evidence against a named framework, or of an assessment's findings. Returns located findings and a conclusion per control. | Optional specialist (`user-invocable: false`) | read |
| security-evidence-collector | Collection of configuration and log evidence from the accounts, tenants, projects, clusters and repositories named in the assignment, and installed static scanners on local files. Returns hashed, cited evidence. | Optional specialist (`user-invocable: false`) | handoff, read, shell |
| penetration-test-operator | Execution of the test cases listed in approved rules of engagement, inside the window and target list. Returns commands, timestamps, evidence and cleanup. | Optional specialist (`user-invocable: false`) | handoff, read, shell |

## Why these specialists exist

The authoring prompt's section 3 allows a specialist only where separate expertise, context, permissions or independent review adds concrete value. Each of the three meets that test for a different reason.

- security-control-reviewer adds independence and a narrower permission set. An assessor should not grade its own work, so the conclusion on a control, or on the quality of a set of findings, comes from an agent that did not build the control or write the findings. It has no shell, no file-writing tools, no web, no delegation and no MCP, so it cannot touch the systems or files it judges. Because it has no web access, it marks any requirement number or framework version it cannot confirm from the supplied material for the primary to verify.
- security-evidence-collector adds permission and context isolation. Collection is meant to run under its own read-only identity, and large CLI output stays out of the primary's context. It holds file-writing tools, for its own handoff and evidence files, and a shell, and both can change things. Its boundary is the read-only identity and the host's approval settings, which the agent body states openly.
- penetration-test-operator adds permission isolation for the highest-risk activity. It has no web, delegation or MCP tools, it does not plan the test or choose targets, and it cannot widen its own scope. It checks target, time, technique, stop conditions and cleanup before every command and stops on anything outside the rules of engagement. It also holds a shell, and a shell can reach hosts that are not on the target list. Its boundary is the identity it runs as, the host's approval settings and the signed rules of engagement, and its body says so.

No specialist was created per cloud provider, per framework or per security domain. The skills give the primary the same depth without reproducing an organization chart.

## What each specialist receives and returns

| Specialist | Receives | Returns | Never does |
|---|---|---|---|
| security-control-reviewer | The framework or criteria and version, the controls in scope, the assessment period, the evidence files and their manifest | A conclusion per control (Satisfied, Other Than Satisfied, Not Assessed, Not Applicable with reason) with the evidence and its level, findings in the finding format, what it could not examine, a recommendation | Edits a file, runs a command, collects its own evidence, grades work it produced, states that an organization is compliant |
| security-evidence-collector | The targets, the identity and how it is obtained, the evidence wanted, the time bounds for log reads, the path for its files | Each evidence item with command, target, time, exit code and file path, an evidence manifest with a SHA-256 hash per file, skipped commands and why, permission gaps, the identity and contexts used | Runs anything beyond Level 1, reads a secret value, starts an active scan, installs a tool, retries with a stronger identity |
| penetration-test-operator | The signed rules of engagement and `rules-of-engagement.json`, the test cases to run, the tools already installed, the path for its files | Each test case run with command, target, start and end time, exit code, result and evidence with hash, the scope check result, cases not run and why, every artifact created with its cleanup state, stop conditions met | Runs without complete rules of engagement, adds a target or technique, runs a denial-of-service or destructive action, deploys malware or persistence, continues after a stop condition |

## Placement and behaviour per client

The four profiles are installed side by side in each client's agents location; no client needs a dedicated subagents directory. Because the agent files declare no `tools`, an APM install gives the primary whatever tools the host allows. The three specialists carry a `disallowedTools` line matched to their intent, which Claude Code enforces while work runs as that agent. They also set `include-custom-instructions: true` so that Copilot passes the pack's instructions to them.

After an APM install, Codex keeps only each agent's name, description and body, Kiro keeps description, model and tools, and Gemini CLI gets no agents at all, so Gemini users reach the workflow through skills and commands. In those clients the specialists carry no tool limit from the pack.

If a client cannot run subagents, the primary does the same work itself: control conclusions with control-framework-mapping and audit-evidence-and-attestation, collection with the posture and evidence skills, and authorized test execution with penetration-testing-methodology. It works under the same limits and reports that the review, collection or test was not independent.
