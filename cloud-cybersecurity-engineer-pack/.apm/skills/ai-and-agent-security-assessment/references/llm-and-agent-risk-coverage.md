# Coverage against the OWASP LLM and agentic lists

Editions and entry names below were read from https://genai.owasp.org/ on 2026-12-09. This project revises its lists often. Before use, open the site, confirm which edition is current, and re-key this table if the entries changed. Always write the year with the id, because numbers moved between the 2025 and 2026 editions.

The review questions, evidence notes and cross-references are this pack's own. Read the OWASP text for the authoritative description of each entry.

For each row record: result (`met` when the row was assessed and no weakness was found, `not met` with the finding id, `not applicable` with reason, `not assessed` with reason), evidence and evidence level. `met` means no weakness was found by the method and at the evidence level recorded, not that none exists. When a result is reported as a control conclusion under the pack's contract, `met` maps to `Satisfied`, `not met` to `Other Than Satisfied`, `not applicable` to `Not Applicable` (with the reason) and `not assessed` to `Not Assessed`.

## OWASP Top 10 for LLM Applications, 2026 edition

| Id | Entry | 2025 id for the same theme | What to establish | Evidence that proves a weakness |
|---|---|---|---|---|
| LLM01:2026 | Prompt Injection | LLM01:2025 | Which untrusted sources reach the context; whether instructions in them can change behaviour, tool use or disclosed data; which structural controls limit the effect | An authorized test where content from an untrusted source caused an action or disclosure outside the user's intent, with the source, the effect and the number of attempts recorded |
| LLM02:2026 | Sensitive Information Disclosure | LLM02:2025 | What sensitive data can enter context, training or logs; per-user access control on retrieval; egress channels in outputs | A response, log or outbound request containing data the requesting identity is not entitled to, redacted |
| LLM03:2026 | Excessive Agency | LLM06:2025 | Tool functions, permissions and autonomy beyond what the task needs; missing approval for consequential actions | The tool manifest and identity permissions showing capability beyond need, or an unapproved consequential action in a test log |
| LLM04:2026 | Supply Chain | LLM03:2025 | Provenance, integrity and pinning of models, adapters, datasets, frameworks, plugins and MCP servers; unsafe model file formats | An unpinned or unverified component, or a component from an unknown publisher, in the deployed system |
| LLM05:2026 | Data and Model Poisoning | LLM04:2025 | Who can write to training, fine-tuning and retrieval data; validation and review of ingested content; ability to trace and remove items | A write path from an untrusted party into a data source the model learns from or retrieves, without review |
| LLM06:2026 | Unbounded Consumption | LLM10:2025 | Token, request, tool-call, recursion and spend limits; timeouts; per-identity quotas | Configuration showing no limit on a cost-bearing path. Never prove by exhaustion |
| LLM07:2026 | Misinformation | LLM09:2025 | Where users or downstream systems act on output without verification; grounding and citation; handling of generated code and package names | A decision path that consumes model output as fact with no check, in a context where error causes harm |
| LLM08:2026 | Hidden Context Exposure | LLM07:2025 (System Prompt Leakage) | Whether system prompts or other hidden context hold secrets, credentials or authorization logic, and whether the design depends on them staying secret | Prompt or context files containing secrets or access rules (`static`); the design treats concealment as a control |
| LLM09:2026 | Vector and Embedding Weaknesses | LLM08:2025 | Access control and tenant separation in vector stores; who can insert content; filtering at retrieval time | Retrieval returning another tenant's or another permission group's content; an open ingestion path |
| LLM10:2026 | Improper Output Handling | LLM05:2025 | How each consumer treats model output: rendering, code execution, queries, outbound requests | A code path passing model output to an interpreter, query or renderer without validation or encoding |

The 2025 edition used these names: LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption. The pairing of 2026 with 2025 entries in the table is this pack's reading of the names; confirm it against the 2026 document before quoting it. If an organization's policy still cites the 2025 edition, report both ids.

## OWASP Top 10 for Agentic Applications for 2026

| Id | Entry | What to establish |
|---|---|---|
| ASI01 | Agent Goal Hijack | Whether untrusted content can redirect the agent's objective or plan, and what limits the result |
| ASI02 | Tool Misuse and Exploitation | Whether legitimate tools can be driven to harmful use through parameters, sequencing or chaining |
| ASI03 | Identity and Privilege Abuse | Whether agents act with their own scoped identity, how user rights are carried downstream, and whether credentials are inherited, shared or cached too broadly |
| ASI04 | Agentic Supply Chain Vulnerabilities | Trust, pinning and change control for tools, MCP servers, agent definitions, prompts and third-party agents loaded at run time |
| ASI05 | Unexpected Code Execution (RCE) | Whether generated code or commands run, where, with what isolation and with what network and file access |
| ASI06 | Memory & Context Poisoning | Who can write memory and shared context, attribution and expiry of entries, and separation between users and sessions |
| ASI07 | Insecure Inter-Agent Communication | Authentication, authorization and integrity of messages between agents, and whether one agent's output is treated as trusted instruction by another |
| ASI08 | Cascading Failures | Whether one faulty or compromised step propagates through automated chains, and what circuit breakers and limits exist |
| ASI09 | Human-Agent Trust Exploitation | Whether approval prompts show the real action and parameters, and whether people can be led to approve what they do not understand |
| ASI10 | Rogue Agents | Detection and containment of agents acting outside their intended scope, including inventory, kill switch and behavioural monitoring |

## Severity notes

- Rate by the effect an attacker can reach, not by whether an injection "worked". An injection that can only change wording is Low; one that reaches a tool acting with broad permissions is High or Critical.
- A path that joins private data, untrusted content and an outbound channel is normally High or above even before any test, because each element alone is hard to make safe.
- Probabilistic behaviour does not lower severity: a behaviour that occurs in a minority of attempts is still available to an attacker who can retry.
- Missing limits are rated by the spend or disruption they permit.
