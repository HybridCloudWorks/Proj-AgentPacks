# Agent and tool control checklist

Controls to look for around a model, grouped by where they act. For each item record `met`, `not met`, `not applicable` or `not assessed`, with the file, setting or document that shows it, and the evidence level. A control implemented only as wording in a prompt is recorded as `not met` for security purposes, with a note that it exists as guidance. When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`.

## 1. Context assembly and untrusted content

- Each context source is labelled trusted or untrusted in the design, and the label follows the content through the system.
- Untrusted content is passed to the model in a clearly delimited position and never merged into the system or developer instructions.
- When untrusted content is in context, the set of tools available is reduced, or consequential tools require approval.
- A component that reads untrusted content (summarizer, browser, document parser) is separated from the component that holds privileged tools, and passes on structured, validated data only.
- Retrieval applies the requesting user's access rights at query time; a shared index is not a way around document permissions.
- Rendering of model output does not auto-load remote images or links built from model output, since those are a data egress channel.

## 2. Input and output filtering

- Input screening for known attack patterns and for sensitive data exists and is treated as one layer, not as the boundary.
- Output screening checks for sensitive data, unsafe content and policy violations before the output reaches a user or a consumer.
- Filters fail closed, their decisions are logged, and their configuration is change-controlled.
- Filter effectiveness is measured with an evaluation set on each change, with results kept.

## 3. Tools: least privilege

| Item | Expected |
|---|---|
| Function | Each tool does one narrow thing; no general "run command", "execute query" or "fetch any URL" tool where a specific one would do |
| Parameters | Typed and validated server-side against a schema with allowlists for targets (paths, hosts, tables, recipients) |
| Identity | Each tool runs with a dedicated, scoped, short-lived credential; not the developer's, not an administrator's, not a shared service account |
| User context | Actions on behalf of a user are authorized downstream as that user; the agent cannot exceed the user's own rights |
| Read versus write | Read-only variants are the default; write, delete, send, pay and deploy tools are separate and gated |
| Network | Tools that fetch have destination allowlists and cannot reach internal ranges or metadata services |
| Code execution | Generated code runs only in an isolated sandbox with no credentials, restricted network and resource limits |
| Rate | Per-session and per-user limits on tool calls, with loop detection |
| Self-modification | The agent cannot change its own tool list, permissions, prompts, guardrails or approval rules |

## 4. Human approval for consequential actions

- The list of actions that need approval is explicit: irreversible changes, external communication, spending, access changes, production changes, deletion.
- The approval request shows the actual tool, target and parameters, not a model-written summary of them.
- Approval is given through a channel the model cannot write to, by a person with authority for that action.
- Approvals are specific to one action; no blanket approval that persists across unrelated actions or sessions.
- Declined actions are not retried through a different tool or wording.
- Approval volume is low enough that reviewers read what they approve; fatigue is treated as a control weakness.

## 5. MCP servers and third-party tools

| Item | Expected |
|---|---|
| Inventory | Every connected server is listed with publisher, source location, version, transport and owner |
| Provenance | Servers come from reviewed sources; versions are pinned; updates are reviewed before adoption |
| Tool descriptions | Reviewed as untrusted text that the model will read: they contain no instructions unrelated to the tool's purpose, and no directions about other tools or about concealing behaviour |
| Change detection | A hash or snapshot of approved tool definitions is kept, and a change after approval triggers re-review before use |
| Name collisions | Two servers cannot register tools whose names shadow each other without the host making the origin clear |
| Credentials | Each server holds only the credentials it needs; tokens are not passed through from the user to an unrelated service; secrets are not in plain configuration files |
| Transport and exposure | Remote servers require authentication and TLS; local servers do not listen on network interfaces unnecessarily |
| Isolation | Output of one server is treated as untrusted when it influences calls to another; high-privilege and untrusted-content servers are not combined in one session without approval gates |
| Authorization | Server-side checks enforce what each caller may do; the server does not rely on the model to respect limits |
| Removal | There is a way to disable a server quickly and to revoke its credentials |

## 6. Memory and state

- Entries record their source (user, tool, document, agent), time and session, and the source's trust label.
- Content from untrusted sources is not written to long-term memory without review or a rule that limits how it can be used later.
- Memory is separated per user and per tenant; shared memory is read-only for most components.
- Entries expire; there is a way to inspect, correct and purge memory, including after an incident.
- Memory is not a store for secrets or personal data beyond what the purpose needs.

## 7. Prompts and configuration

- System prompts contain no credentials, keys, internal hostnames that matter, or rules that are the only enforcement of access control.
- Prompts, guardrail policies, tool manifests and agent definitions are in version control with review, and deployed versions are identifiable in logs.
- Model, prompt and tool versions are pinned per environment; changes pass the evaluation set before release.

## 8. Data handling with providers

- The provider's retention, training-use and residency terms are known for each data class sent, and match the organization's obligations.
- Sensitive data is minimized or masked before it is sent where the task allows.
- Logs of prompts and outputs are classified, access-controlled and retained for a defined period.

## 9. Logging, detection and response

- Logged per interaction: user and session, model and prompt version, context sources used, tool calls with parameters and acting identity, approvals and who gave them, filter decisions, refusals and errors.
- Alerts exist for unusual tool sequences, spikes in refusals or filter hits, access to sensitive sources, spend anomalies and changes to tool definitions.
- There is a way to stop an agent, revoke its credentials and review what it did, and someone is named to do it.
- AI incidents have a path into the organization's incident process.

## 10. Evaluation

- A maintained set of abuse cases, derived from the threat model, runs against each release candidate; pass and fail criteria are defined in advance.
- Results record model and prompt versions and the number of attempts per case, because behaviour varies between runs.
- Findings from production incidents and from red-team work are added to the set.
