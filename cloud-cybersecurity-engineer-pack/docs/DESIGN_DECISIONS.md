# Design decisions

Pack version 1.0.0, authored on 2026-12-09 to agent-pack-prompt version 2.3 with the delivery refinements supplied for this build (the engine builds archives, the catalog and the validation report). No question could be asked during authoring, so every assumption below was made deliberately and is open to revision. Version 1.0.1 changes no decision here: it splits long functions in the checker scripts into named helpers and leaves every decision, message, exit code and option as it was.

## How the pack was authored

1. The pack was authored in the repository engine's staging workspace by parallel authors, with web verification of dated facts, instead of by the engine's single headless generator session. That session has no web access, and a security pack that states framework versions, regulatory deadlines and provider policies from memory would be wrong on the day it shipped. The engine's independent checks were then run on the result. Their outcome is in `VALIDATION_REPORT.md`, written by the repository tooling; this page claims no result.
2. One build plan fixed the shared vocabulary before any author started: the scope and out-of-scope lists, the hard limits, the four agents and their intents, the thirty-one skill names, the approval levels, the completion statuses and report fields, the finding format, the evidence levels, the control conclusions and the eight handoff artifact names. Authors wrote only inside their own skill folders and one source note each.
3. Consequences of parallel authoring that a maintainer should know:
   - Skills in different slices were written without sight of each other. Each author recorded the assumptions made about other skills, and those assumptions were reconciled by review, not by construction.
   - The same fact was sometimes checked by two authors, and their notes disagree in a few places. `FRAMEWORK_CURRENCY.md` lists the conflicts found.
   - Depth of verification differs by slice, because the NIST publication site returned errors to some authors on the day. The "How verified" column in `FRAMEWORK_CURRENCY.md` shows which facts rest on a direct read and which on a search listing or a cached copy.

## Assumptions about the role

4. "Cloud Cybersecurity Engineer" means an engineer who assesses, tests under authorization, evidences and improves security, and prepares audit and attestation material. Defensive and assurance work comes first. The role does not operate production, own the remediation in another team's codebase, give legal advice or sign anything.
5. Users are security engineers and architects, cloud and platform engineers, application teams, SOC analysts and incident responders, GRC and compliance staff, internal auditors, penetration testers and CISOs. The pack assumes no organization, account, tenant, project, region, compliance regime, identity provider or budget; those are inputs for each engagement.
6. The cloud scope is AWS, Azure and Google Cloud, plus the hybrid network, the SaaS identity provider and the CI/CD systems that connect to them.
7. The compliance scope covers frameworks a cloud service organization commonly meets: NIST CSF, SP 800-53, ISO/IEC 27001, CIS Controls, the CSA matrix, HIPAA, PCI DSS, SOC 2, FedRAMP, the NIST Risk Management Framework, SP 800-171 and CMMC, and the regulations that set security and reporting deadlines in the United States and the European Union. Other jurisdictions are not covered.
8. The date context is 2026-12-09. Facts that may have moved since then are flagged for use-time verification instead of being relied on.
9. A human with authority exists for each decision the pack does not make: someone who can authorize a test, an incident commander or system owner, a risk owner, counsel or a named officer for notifications, and a qualified assessor or signer.

## Scope decisions

10. Thirty-one skills, derived from the role's twenty-one scope areas and not from the reference collection's 762 skills or from any other pack's count. The collection is organized by tool and technique; the pack is organized by the work an engineer is asked to do. Many reference skills on one topic became one pack skill, and most reference skills informed nothing.
11. The reference collection was parked as a knowledge source, not adopted as a skill set. Reasons: its skills are thin single-tool procedures that would make a poor pack if copied; a large share is offensive how-to that this role does not need and should not ship; its dated facts were stale in the places the authors checked; and it is written as instructions for an AI agent, which a pack must treat as data. The pack therefore took topic coverage and structure from it, verified facts independently, and wrote every line fresh.
12. One skill per cloud provider for posture, because the organization model, the service names, the benchmarks and the read-only commands differ too much to share a workflow. Identity, network, hosts, containers and data are provider-neutral skills with provider construct tables in their reference files.
13. Compliance is split by the kind of work, not one skill per framework: one mapping skill for the crosswalk frameworks, one skill each for the three regimes with their own scoping and assessor rules (HIPAA, PCI DSS, SOC 2 with ISO/IEC 27001), one for United States federal authorization, one for regulatory obligations and clocks, and one for evidence and attestation.
14. Penetration testing is one methodology skill. Test-case classes for each area live in the area's own skill, so that a team that installs only the application skill still gets its test planning.
15. Five scripts only, each checking one of the machine-readable handoff artifacts. No script scans, probes, queries or changes anything.

## What is excluded, and why

16. Malware, ransomware, implant, command-and-control or self-propagating code development; exploit weaponization; phishing kits; credential stuffing lists; detection-evasion tradecraft. These have no defensive deliverable in this role, and shipping them would make the pack a harm tool.
17. Denial of service, stress and destructive testing. The damage is the test, it cannot be bounded by an agent, and the cloud providers restrict it to their own approved routes.
18. Any active testing without written rules of engagement from someone with authority over the target, and any testing of a cloud provider's own shared infrastructure or of third parties. Authority over a target cannot be inferred by an agent, and the providers' policies forbid testing what the customer does not own.
19. OT and ICS, mobile app, firmware, hardware, wireless and blockchain security. They are separate disciplines with their own safety rules. In the reference snapshot they were excluded by subdomain; a few stray entries remain in the snapshot index and were not used.
20. Malware reverse engineering beyond triage (hash, type, indicators) during an incident. Triage serves the response; deeper analysis is a specialist's job in an isolated lab.
21. Legal advice, and signing or issuing an attestation, certification or compliance opinion. Those acts carry professional and legal accountability that belongs to a qualified assessor, QSA, 3PAO, CPA firm or officer. The pack prepares the material.
22. Building the remediation in another team's codebase. The owning engineer or agent knows the system and answers for the change. The pack hands over a remediation request with an acceptance test, and may draft a fix in the approved workspace when the user asks.

## Agent decisions

23. Four agents: one primary and three specialists. The primary, `cloud-cybersecurity-engineer`, owns every workflow and can work alone.
24. Each specialist is justified under the authoring prompt's section 3 by something the primary cannot give itself:
    - `security-control-reviewer` gives independence. An assessor should not grade its own work.
    - `security-evidence-collector` gives permission and context isolation: a read-only identity, and bulky output kept out of the primary's context.
    - `penetration-test-operator` gives permission isolation for the highest-risk activity: no web, delegation or MCP tools, and a scope it cannot change.
25. No specialist per cloud provider, per framework or per domain. That would reproduce an organization chart, and the skills already give the primary that depth.
26. Why `handoff` intent for two specialists. The collector and the operator are not reviewers, so they are not read-only agents: they must write their own handoff and evidence files, including raw output and hashes. Giving them `edit` would lift every tool limit, including the denial of web, delegation and MCP tools, which is the isolation they exist for. `handoff` lifts only the file-writing tools and keeps every other limit. The assessor is a reviewer and declares `read` only.
27. The shell is a stated contradiction for those two specialists. They are told to stay inside Level 1 or inside the rules of engagement, and a shell can do more. No tool limit makes a shell read-only or keeps it inside a target list. Their bodies, the tool-permission matrix and the capability map say openly that the identity, the host's approval settings and the signed rules of engagement are the real boundary.
28. Agents declare no `tools` field; intents live in `compatibility/tool-permissions.yml`. Specialists set `include-custom-instructions: true`, a documented Copilot field, so Copilot subagents receive the contract. No skills are preloaded, because the primary should load skills on demand from a set of thirty-one.
29. The primary's body restates the approval levels, the hard limits, the statuses and the fallback sentence briefly, because Codex at user scope receives agents and skills but not instructions.

## Why scripts live in skill folders

30. A script installs with its skill and stays usable when that skill is installed alone. A pack-level tooling folder is not installed, so a script kept there would be unreachable from the installed skill, and installed content may reference only installed content. Only the completion report validator, which checks the pack's own report format and is not needed at task time, lives in the pack's `tooling/` folder.
31. Scripts use the Python standard library only, read local files, make no network call and do no work at import time, so running one is Level 1 and needs nothing installed.
32. A passing script is described everywhere as confirming a document's form. `scope_guard.py` in particular confirms that a target matches the rules-of-engagement file; it does not create authority and it blocks nothing.

## Dual-use content rule

33. The skills describe methodology, decision rules, test-case classes and the evidence each produces, citing public identifiers: WSTG test ids, ATT&CK technique ids, CWE, CAPEC and ASVS requirement ids. They contain no exploit code, no payload strings, no evasion recipes, no malware techniques and no step-by-step attack chain against a named product version.
34. The test for a borderline sentence was whether a defender needs it to plan, authorize, observe or evidence a test. Content that only helps to carry out an attack was left out, even where the reference collection included it.
35. Third-party testing tools are named as options by class, with what each proves and the approval level of its use. Long command catalogs were not embedded: they go stale and they shift the content from method to recipe. Each provider skill gives the command class and a small number of reviewed read-only examples.

## Retrieval-first currency rule

36. Anything that dates is verified against the issuing body's own site before it is stated, and recorded with its URL and the date checked: framework and standard versions, requirement numbers, deadlines, provider service names and command syntax.
37. Where a fact could not be verified, the skill gives a retrieval instruction ("confirm the current published version before citing a requirement number") instead of asserting a version.
38. Every skill tells the model to re-check versions at use time and to record the version it used, so the pack does not go stale silently. A version stated in a skill is dated in the sentence that states it.
39. Licensed standards are not reproduced. The skills use identifiers and paraphrased topics and point to the organization's licensed copy for exact wording.
40. `FRAMEWORK_CURRENCY.md` is the maintainer's view of rule 36: one table of what was verified, one list of what was not, a re-verification procedure and refresh triggers.

## Safety decisions

41. Authorization is a document signed by a named human, never a field an agent fills in. The path-scoped instruction for scope files forbids widening a scope so that a planned or finished test fits.
42. An approval state relayed by an orchestrator or another agent is a claim to confirm with the human. This costs a round trip in orchestrated work and is accepted, because the alternative lets any agent in a chain authorize an active test.
43. Incident containment is presented as options with consequences for a human decision. The reference collection's imperative containment commands were not carried over.
44. The pack never states that an organization is compliant, certified or passed an audit. It reports conclusions per control with the evidence and its level.
45. A denied command is reported with the missing permission. The agent never grants a privilege to its own identity and never retries with a stronger one.
46. Evidence files are records: originals are never edited, redacted copies sit beside them, and a hash that no longer matches is reported, not regenerated.
47. The pack does not claim that any written instruction enforces security. The real limits are the identity used, the host's permission settings and the signed rules of engagement.

## Packaging decisions

48. `apm.yml` contains exactly the fields the build request lists, with targets copilot, claude, codex, kiro, gemini and agent-skills.
49. Three instruction files: the always-on contract, and two path-scoped files for engagement scope files and for evidence, findings, control map and risk register files, where a careless edit does the most damage.
50. No native hook definitions ship. The `hooks/` folder holds helper scripts to run by hand and reviewed samples, because APM copies hook commands verbatim and never deploys the scripts they call.
51. The pack contains no `AGENT-PACK-README.md`, no `VALIDATION_REPORT.md`, no archives and no copy of the shared validator or builder; the engine produces those.
52. Counterpart roles are named generically in every file. No other pack's agent, skill or file name appears, so the pack works alone and beside any other pack.

## Known gaps

53. No command example in any skill was run against a live account, tenant, project or cluster. Field names inside query and format expressions are the likeliest errors.
54. The items in the "Not verified" section of `FRAMEWORK_CURRENCY.md` remain unverified, including several requirement numbers in the PCI DSS and HIPAA skills, ISO/IEC 27001 Annex A details, and the day values of the current federal remediation directive.
55. Several facts rest on a search listing or a cached copy because the issuer's site returned errors on the check date. They should be re-read directly.
56. Four skills are longer than the plan's target of 130 lines for the main file (the architecture, threat modeling, risk and scoping skills). They were kept whole rather than cut to a number.
57. Jurisdictions outside the United States and the European Union, sector regulators beyond those named, and frameworks such as national cloud security schemes are not covered.
58. No skill gives a method for security awareness training evidence or for policy review; the operations calendar lists both tasks and points to the mapping skill.
59. The dual-use boundary was applied by each author and by review. No automated check enforces it.
60. Whether each live client discovers the four agents, whether delegation and tool limits behave as described outside Claude Code, how a wired hook behaves, and how a model actually follows the skills were not established. Local tests cover helper code and contracts only.
61. The specialists' isolation depends on the host. In Codex and Kiro their files carry no tool limit, and Gemini CLI has no agents, so there the separation between assessment, collection and test execution is a convention the primary follows.
