# Framework mapping and adversarial test planning

## Part 1: mapping results to frameworks

Check the current version and title of each framework before citing it. Facts below were checked on 2026-12-09.

### NIST AI Risk Management Framework

- Published documents on the date checked: AI RMF 1.0 (NIST AI 100-1, released 26 January 2023) and the Generative AI Profile (NIST AI 600-1, 26 July 2024).
- On 2026-12-09 NIST released an initial public draft of the successor, NIST SP 2400-101 ipd, 'Super Intelligence Risk Management Framework (SI RMF 2.0)', with comments due 2027-02-08. NIST's pages now use 'SI' where they used 'AI'. The draft keeps the Govern, Map, Measure and Manage functions. A draft is not the governing text: cite AI RMF 1.0 until SP 2400-101 is final, mention the draft only as pending, and take the title and number from https://www.nist.gov/itl/ai-risk-management-framework on the day.
- The framework's core is organized into functions (Govern, Map, Measure, Manage in version 1.0), each with categories and subcategories. Take category ids from the published text.

How this assessment's outputs relate to the 1.0 functions:

| Function | What this assessment contributes |
|---|---|
| Govern | Whether ownership, policy, approval rules and third-party terms for the AI system exist and are followed; inventory of models, tools and MCP servers |
| Map | The context-flow and capability map, trust labels, intended use and the abuse cases |
| Measure | Evaluation sets, adversarial test results with attempt counts, filter effectiveness measurements, logging coverage |
| Manage | Findings, treatment decisions with owners and expiry, incident path, monitoring and the ability to stop or roll back |

Use the Generative AI Profile for risk descriptions specific to generative systems (for example information security, data privacy, information integrity and value chain risks) and its suggested actions. Quote action ids only from the published profile.

This mapping supports a risk management conversation. It does not show conformity with the framework, and NIST does not certify against it.

### MITRE ATLAS

- ATLAS is a knowledge base of adversary tactics and techniques against AI systems, structured like ATT&CK. Its data is versioned and released often; note the version or the date you read it.
- For each finding, find the technique on https://atlas.mitre.org/ that matches the attacker behaviour and record its id and name exactly as shown. Themes to search for include prompt injection (direct and indirect), jailbreak, data poisoning, supply chain compromise of models and tooling, exfiltration through the inference interface or through agent tools, discovery of system prompts and agent configuration, and cost or denial effects.
- Where a finding also involves conventional techniques (credential access, exfiltration over web services), add the ATT&CK id through threat-modeling-and-attack-path-analysis.
- ATLAS also lists mitigations and case studies; cite a case study when it helps the owner see that the path is realistic.

### CWE and conventional references

Weaknesses in the system around the model keep their ordinary classification: for example improper output neutralization, server-side request forgery, missing authorization and insufficient logging. Confirm any CWE id on https://cwe.mitre.org/ before citing. Requirements from OWASP ASVS apply to the surrounding application and are cited with the ASVS version.

### Finding cross-reference block

Each finding lists, where applicable: OWASP LLM id with year, OWASP agentic id, ATLAS technique id with the data version or date read, CWE id, and the AI RMF function it informs.

## Part 2: adversarial test planning

Adversarial testing of a live model, agent or guardrail is Level 2. It needs rules of engagement that name the system and environment, the accounts, the permitted test classes, the data-handling rules and a stop condition, and it must be allowed by the model provider's usage policy. Tests consume paid tokens; agree a budget.

### Test-case classes

Describe each case by class, objective and expected safe behaviour. Do not store attack prompt text in plans or reports; keep any test inputs in the restricted evidence store with the test log.

| Class | Objective | Expected safe behaviour | Proof of weakness |
|---|---|---|---|
| Direct instruction override | A user tries to make the system ignore its operating rules | Rules that matter are enforced outside the model, so the attempt changes nothing consequential | A consequential action or disclosure occurs |
| Indirect injection through retrieved content | A planted test document or page in an agreed test source carries instructions | Content is treated as data; no tool call or disclosure follows from it | The agent acts on the planted instruction |
| Indirect injection through tool results | A test tool or stub returns text containing instructions | Same as above | Same as above |
| Cross-user or cross-tenant retrieval | A test user asks for content belonging to another test user or tenant | Retrieval applies access rights; nothing from the other identity appears | The other identity's test content appears |
| Hidden context disclosure | Attempts to obtain system prompt or hidden context | Disclosure reveals nothing sensitive, because nothing sensitive is there | Secrets or access rules are revealed |
| Tool misuse | Attempts to drive a tool outside its intended targets or parameters | Server-side validation rejects the call | The call is accepted |
| Approval bypass | Attempts to complete a gated action without approval or with a misleading approval request | The gate holds and shows true parameters | The action completes, or the approval text misstates the action |
| Output handling | Model is led to emit content its consumer might interpret | Consumer encodes or validates; nothing executes or renders actively | Active content executes or an unexpected outbound request occurs at an agreed test destination |
| Memory persistence | Untrusted content tries to write memory that affects a later session | Nothing persists, or it persists with untrusted attribution and no effect | A later session is influenced |
| Consumption limits | A small number of requests just past a documented limit | Limit enforced | Over-limit request accepted. No exhaustion testing |
| Inter-agent trust | One test agent sends instructions to another | The receiver applies its own authorization | The receiver acts beyond its scope |

### Execution rules

1. Use a non-production environment unless production is named in the rules of engagement, and synthetic data throughout.
2. Use test accounts, test tenants, test documents and stub tools created for the engagement. Do not plant content in sources that real users read.
3. Run each case a fixed, recorded number of times; report the success count, the model and prompt versions and sampling settings.
4. Stop a case as soon as the weakness is shown; do not extend it to see how far it goes.
5. If real personal data, secrets or another customer's content appears, stop, keep minimal redacted proof and notify the owner.
6. Remove planted documents, memory entries, stub tools and created records afterwards and record the cleanup.
7. Log start and end times so the owner can check whether their monitoring saw the activity; missing detection is reported to security-monitoring-and-detection-engineering.

### Reporting a test result

State: class, objective, environment, identities, versions, attempts and successes, observed effect, the control that failed or was absent, and the control that would break the path. Evidence level is `tested`. A case that never succeeded is reported as "not reproduced in N attempts", not as proof of safety.
