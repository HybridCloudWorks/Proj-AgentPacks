# Safe Helper Tools

The pack's helper tools are local aids:

- `tooling/repository_inventory.py` emits a bounded, read-only repository inventory.
- `tooling/command_guard.py` is an advisory, best-effort blocklist of known consequential command forms: git push, merge, hard reset and forced clean; GitHub CLI merges, approvals, releases and API writes; terraform or tofu apply and destroy; cloud CLI, kubectl and helm mutations; package publish; deploy commands; docker push; web requests that write; and a recursive `rm` on a broad path. It matches a command at the start of a command segment, so text that only quotes a command passes. It is not a sandbox, a permission system or complete protection: an unrecognised command passes, as does one wrapped in `bash -c`, a command substitution or a script, and a pass is not approval. Its docstring lists the forms and the limits.
- `tooling/validate_engineering_report.py` checks the evidence completion contract.
- `tooling/validate_evaluation_scenario.py` checks evaluation scenario shape.
- `tooling/check_skill_guidance.py` checks the improved skills and workflow prompts against `tests/skill-invariants.yml`: required sections, statements whose wording must stay, and a fixed list of unsafe word patterns that must only appear rejected. It is a lexical regression check for the listed patterns. It does not detect arbitrary unsafe instructions or paraphrases, the statement check pins wording and cannot see a contradiction elsewhere in a file, and a clean run says nothing about how a model behaves. Its docstring lists exactly which forms are matched, which are not, and the known wrong results.

They do not replace host permissions, repository policy, security review, or human approval.
