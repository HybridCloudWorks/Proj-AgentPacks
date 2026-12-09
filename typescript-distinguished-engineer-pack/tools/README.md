# Safe Helper Tools

The pack's helper tools are local and conservative:

- `tooling/repository_inventory.py` emits a bounded, read-only repository inventory.
- `tooling/command_guard.py` rejects common push, merge, deploy, apply, delete, publish, and external-write commands. It is a best-effort blocklist, not deny-by-default: an unrecognised command passes, and a pass is not approval.
- `tooling/validate_engineering_report.py` checks the evidence completion contract.
- `tooling/validate_evaluation_scenario.py` checks evaluation scenario shape.
- `tooling/check_skill_guidance.py` checks the improved skills and workflow prompts against `tests/skill-invariants.yml`: required sections, statements that must hold, and hazardous practices that must only appear as prohibitions. It is a lexical check of word order, not proof of how a model behaves; its docstring lists the known limits.

They do not replace host permissions, repository policy, security review, or human approval.
