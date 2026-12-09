# Hook helpers

This folder holds portable helper scripts and one reviewed sample configuration. Nothing here is a native hook definition, and APM does not deploy this folder: the pack installs agents, skills, instructions and prompts only. A person who wants the guardrails enforced by the client copies this folder and the `tooling` folder side by side, reviews the scripts, and wires them into the client by hand.

The scripts are a second line of defence. The first line is the pack's contract and the `security-engagement-scoping-and-authorization` skill, which tell the agent to stop before active testing without approved rules of engagement. A helper wired as a hook enforces part of that in code outside the model.

## Helpers

| Helper | Purpose and activation | Input and dependencies | Behaviour and output | Failure handling and guardrail |
|---|---|---|---|---|
| `pre-security-command.sh`, `pre-security-command.ps1` | Classify a proposed shell command before it runs. Run by hand, from a wrapper, or from a client hook that fires before a shell tool call. | The command as arguments, as one quoted argument, or on standard input. Needs Python 3.10 or later and `tooling/security_command_guard.py` beside this folder. Reads `SECURITY_ROE_FILE`, `SECURITY_SCOPE_GUARD` and `SECURITY_ROE_AT` from the environment. | Prints the classification (not security related, read-only inspection, active testing, change, or never permitted), the reasons and the decision. Exit 0 lets the command pass. Exit 2 blocks it. The command is never executed. | Exit 3 when Python, the classifier or the input is unusable: treat that as blocked. Anything the classifier cannot parse with confidence is classed as a change. |
| `post-security-report.sh`, `post-security-report.ps1` | Check a completion report against the pack's report contract before the work is declared done. Run by hand or from a hook that fires when a session ends. | One argument: a JSON report, a Markdown file whose last fenced `json` block is the report, or `-` for standard input. Needs Python 3.10 or later and `tooling/completion_contract.py` beside this folder. | Prints `{"conforms": true or false, "problems": [...]}`. Exit 0 when the report conforms, exit 1 when it does not. | Exit 2 for a usage error, an unreadable report or no usable Python: the report was not checked, which is not the same as conforming. |

## How the pre-command classifier decides

1. Read-only inspection, such as `aws ec2 describe-instances`, `az network nsg list`, `gcloud projects get-iam-policy`, `kubectl get pods` or `terraform plan`, passes with exit 0.
2. A command that is not a security or cloud tool at all, such as `ls` or `git status`, passes with exit 0.
3. Active testing (scanners, fuzzers, credential testing, exploitation frameworks) and changes (create, update, delete, apply, attach, put, session-opening commands, reads of secret values) exit 2 unless `SECURITY_ROE_FILE` names an approved rules-of-engagement file. When it does, the helper runs the scoping skill's `scope_guard.py` logic: the file must validate, its `status` must be `signed` (a draft unlocks nothing), the current time must be inside the testing window, and every address, network or URL written in an active-testing command must be in scope and not excluded.
4. Denial-of-service and load tools, flood options and payload generators are never unlocked by any file. They exit 2 every time.
5. Command substitution, backticks, here-documents, unbalanced quotes, a variable as the program name, an inline interpreter, a pipe into a shell and `sudo` are classed as a change, because the helper cannot see what would run.

Environment variables:

- `SECURITY_ROE_FILE`: path to the approved rules-of-engagement JSON file for the current engagement. A person sets it after approval. The agent must not set it for itself.
- `SECURITY_SCOPE_GUARD`: path to the installed `scope_guard.py` when it is not at the pack-relative default. Without a usable scope guard the helper blocks.
- `SECURITY_ROE_AT`: a time with a UTC offset, used in place of the clock. It exists for tests and reviews; do not set it in real use.

## Native hook versus portable script

A native hook is a configuration entry that a client reads and runs at a lifecycle event. Its file name, location, event names, payload and the meaning of exit codes differ between clients and between versions of one client. The scripts here make no assumption about any of that. They take arguments or standard input, print text, and return an exit code.

`samples/cloud-cybersecurity-engineer.copilot-hooks.sample.json` shows one way to wire the classifier as a pre-tool-use hook. It is a reviewed example, not a tested integration: replace `<PACK_HOME>` with the folder that holds the copied `hooks` and `tooling` folders, then confirm the event name, the payload fields and the effect of a non-zero exit code against the client's current documentation before relying on it.

## Hook mode contract

`tooling/security_command_guard.py hook` is the entry point for a native hook. It reads one JSON payload on standard input and looks for the proposed command in `tool_input.command`, in `toolArgs` (a JSON string holding `command`), or in a top-level `command`. It prints one JSON object with `decision` (`allow`, `ask` or `deny`), `classification` and `reasons`, and it never echoes the command back. Exit 0 means allow, exit 2 means blocked, exit 3 means the payload could not be read or holds no command. Wire the hook to shell tool calls only: a payload for another tool, such as a file read, has no command and returns exit 3.

The post-report helper has no hook mode. Call it with the path of the report file the session produced.

## Trying the helpers

```text
hooks/pre-security-command.sh aws ec2 describe-instances --region us-east-1     exit 0
hooks/pre-security-command.sh "nmap -sV 192.0.2.10"                             exit 2
SECURITY_ROE_FILE=engagement/rules-of-engagement.json \
  hooks/pre-security-command.sh "nmap -sV 192.0.2.10"                           exit 0 only inside the window and scope
hooks/post-security-report.sh engagement/completion.json                        exit 0 when the report conforms
```

The PowerShell helpers take the same input: `hooks\pre-security-command.ps1 "nmap -sV 192.0.2.10"` and `hooks\post-security-report.ps1 -Report engagement\completion.json`.

## Limits

- The classifier matches command text. It does not understand every tool, alias, shell function, script file or wrapper. A script that runs a scanner looks like a script. Treat a pass as "nothing recognised as active testing or a change", never as proof that a command is safe.
- Scope checking covers addresses, networks and URLs written in the command. Hostnames, target lists in files, cloud account selection by profile, and the technique in use are not checked here. Check each with `scope_guard.py check` and the rules of engagement.
- A rules-of-engagement file that validates is not proof of approval, and neither is `status: signed`: the helper reads the field and cannot check a signature. Approval comes from the named human approver; the file records it.
- A hook only sees the tool calls its client sends to it. Commands run through another tool, a remote session or a different client are not seen.
- The post-report check reads structure and wording. It cannot tell whether the evidence in a report is true, and it does not replace the human who accepts a risk, signs an attestation or decides that a control is satisfied.
- These helpers were exercised on Windows with Git Bash and PowerShell 7 through the pack's own tests. Behaviour inside any client's hook runner was not tested.
