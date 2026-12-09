#!/usr/bin/env python3
"""Advisory command guard: a best-effort blocklist of known consequential command forms.

It is an aid for an agent or a reviewer, not a sandbox, a permission system or complete protection.
A command it does not recognise passes, so a pass is never approval; the real limits come from the
host's permission settings, sandbox and credentials, and from the repository's approval policy.

How it reads a command:
  - the line is split into segments at `;`, `&&`, `||`, `|` and newlines that are outside quotes, and a
    rule only matches a command at the start of a segment (after `sudo`, `env`, `VAR=value`, the
    `npx`, `bunx`, `pnpm exec`, `pnpm dlx` and `yarn dlx` launchers, an opening `(`, `{` or `!`, and
    the shell words `then`, `do` and `else`). Text that merely quotes a command,
    such as `echo 'git push is blocked'` or `grep -rn 'npm publish' docs`, does not match;
  - command names match in any letter case; single-letter flags match case-sensitively, because `-d`
    and `-D`, or `-f` and `-F`, mean different things;
  - verbs of az, aws, gcloud, kubectl, helm, the package managers, docker and the deploy tools are
    compared with whole unquoted words, so a verb inside a quoted query or a path does not match.

Forms it blocks:
  git      push, merge, reset --hard, clean with -f or --force, branch -D or delete with force
  gh       pr merge, pr approve, pr close, pr review --approve, release create, workflow run, api with a write
           method or with fields or an input file
  IaC      terraform or tofu apply or destroy; kubectl or helm apply, delete, upgrade, uninstall,
           rollout restart or rollout undo
  cloud    az or gcloud with the word apply, delete, create, update, set or remove, or a word starting
           with deploy (`deployment`); aws with one of those or put, terminate, rm or rb, also as the
           start of a hyphenated operation (`delete-bucket`), or a `--delete` flag
  publish  npm, pnpm or yarn publish or unpublish, with any flags in between; docker push or --push
  deploy   vercel, wrangler, firebase or netlify deploy or publish; npm, pnpm or yarn running a script
           named deploy, or one whose name continues after deploy with `:`, `-` or `.` (`deploy:prod`,
           and so also `deploy:check`)
  requests curl with a data, form, upload or JSON flag or a write method; wget with post or body data or
           a write method; Invoke-WebRequest and Invoke-RestMethod with a write method, -Body, -InFile
           or -Form
  rm       a recursive rm whose target is a root, a home directory, the current or parent directory, a
           bare wildcard or a top-level directory

Known limits, all of which pass: a command inside `bash -c "..."`, `$(...)`, backticks, `xargs`, `eval`
or a script file; a command after a wrapper it does not list, such as `time`, `command`, `exec` or
`nohup`; aliases; PowerShell `Remove-Item`; `rm -rf` on any deeper path; tools not named above.
It also blocks some harmless commands: curl and wget flags are matched inside quoted values too, so
`curl -H 'X-Note: -d'` is blocked, and az, gcloud and aws verbs are matched as words wherever they
stand, so the read-only `az deployment group list` is blocked.
Exit 3 when blocked, 0 otherwise, 2 on a usage error.
"""
from __future__ import annotations

import argparse
import re

VALUE = r"""(?:'[^']*'|"[^"]*"|\S+)"""  # an option value, possibly quoted
# `git`, then global options (only -C, -c, --git-dir, --work-tree and --namespace take a separate value),
# then the subcommand as a whole token: `merge-base` and `push-notes.md` are not `merge` and `push`.
GIT = (r"^(?i:git(?:\.exe)?)(?:\s+(?:-[Cc]\s+" + VALUE + r"|--(?:git-dir|work-tree|namespace)\s+" + VALUE + r"|-\S+))*\s+"
       r"(?i:{sub})(?![\w.-])")
FLAG = r".*\s"  # the rest of the segment, up to a flag in any position
# Short curl flags may be clustered after flags that take no value (`-sd x=1`) and may carry their
# value attached (`-dname=value`, `-XPOST`).
CLUSTER = r"(?<!\S)-[sSLkfiIvgGnNOqJRalp#0-9]*"
WRITE_METHOD = r"[\"']?(?i:PUT|POST|PATCH|DELETE)\b"

# (what was matched, pattern applied to one command segment)
SEGMENT_RULES = [
    ("git push or merge", GIT.format(sub="push|merge")),
    ("git reset --hard", GIT.format(sub="reset") + rf"(?={FLAG}--hard(?![\w-]))"),
    ("git clean with force", GIT.format(sub="clean") + rf"(?={FLAG}(?:-[a-zA-Z]*f[a-zA-Z]*|--force)(?![\w-]))"),
    ("git branch -D", GIT.format(sub="branch") + rf"(?={FLAG}-[a-zA-Z]*D[a-zA-Z]*(?![\w-]))"),
    ("git branch delete with force", GIT.format(sub="branch") + rf"(?={FLAG}(?:-[a-zA-Z]*d[a-zA-Z]*|--delete)(?![\w-]))"
     rf"(?={FLAG}(?:-[a-zA-Z]*f[a-zA-Z]*|--force)(?![\w-]))"),
    ("gh merge, approve, close, release or workflow run", r"^(?i:gh)\s+(?i:pr\s+(?:merge|approve|close)|release\s+create|workflow\s+run)\b"),
    ("deploy script", r"^(?i:npm|pnpm|yarn)(?:\.cmd)?(?:\s+-\S+)*\s+(?i:(?:run(?:-script)?\s+)?deploy)(?![\w])"),
    ("gh pr review --approve", r"^(?i:gh)\s+(?i:pr\s+review)\b.*\s(?:--approve|-a)(?![\w-])"),
    ("gh api write", r"^(?i:gh)\s+(?i:api)\b.*\s(?:(?:-X\s*|--method[=\s]\s*)" + WRITE_METHOD
     + r"|(?:-f|-F|--field|--raw-field|--input)(?![\w-]))"),
    ("terraform or tofu apply or destroy", r"^(?i:terraform|tofu)(?:\.exe)?(?:\s+-\S+)*\s+(?i:apply|destroy)\b"),
    ("curl write", r"^(?i:curl(?:\.exe)?)(?![\w-]).*(?:" + CLUSTER + r"[dFT]"
     + r"|(?<!\S)--(?:data[\w-]*|json|form[\w-]*|upload-file)(?![\w-])"
     + r"|" + CLUSTER + r"X\s*" + WRITE_METHOD + r"|(?<!\S)--request[=\s]\s*" + WRITE_METHOD + r")"),
    ("wget write", r"^(?i:wget(?:\.exe)?)(?![\w-]).*(?<!\S)--(?:(?:post|body)-(?:data|file)(?![\w-])|method[=\s]\s*" + WRITE_METHOD + r")"),
    ("PowerShell web write", r"^(?i:Invoke-WebRequest|Invoke-RestMethod|iwr|irm|curl|wget)\b.*(?<!\S)"
     r"(?i:-Method\s+[\"']?(?:PUT|POST|PATCH|DELETE)\b|-(?:Body|InFile|Form)(?![\w-]))"),
]
# (what was matched, command at the start of the segment, pattern for one whole unquoted word after it)
WORD_RULES = [
    ("cloud CLI mutation", r"az|gcloud", r"deploy\w*|apply|delete|create|update|set|remove"),
    ("cloud CLI mutation", r"aws", r"(?:deploy\w*|apply|delete|create|update|set|put|remove|terminate)(?:-[\w-]+)?|rm|rb|--delete"),
    ("kubectl or helm mutation", r"kubectl|helm", r"apply|delete|upgrade|uninstall"),
    ("package publish", r"npm|pnpm|yarn", r"publish|unpublish"),
    ("hosting deploy", r"vercel|wrangler|firebase|netlify", r"deploy\w*|publish"),
    ("docker push", r"docker|podman", r"push|--push"),
]
PREFIX = re.compile(r"^(?:(?:sudo|env|npx|bunx|pnpm\s+(?:exec|dlx)|yarn\s+dlx)\s+(?:-\S+\s+)*|\w+=\S*\s+"
                    r"|[({!]\s*|(?:then|do|else)\s+)+", re.I)
HOME = r"(?:~|\$HOME|\$\{HOME\})"
# A root, a home directory, the current or parent directory or a drive, alone or as `<that>/` or `<that>/*`;
# or a top-level directory such as `/etc`.
BROAD_TARGETS = (
    re.compile(r"^(?:/|" + HOME + r"|\.\.?|[A-Za-z]:)?[\\/]?\*?$"),
    re.compile(r"^/[^/*]+/?\*?$"),
    re.compile(r"^(?:" + HOME + r"|\.\.?)/\*?$"),
)


def segments(command: str) -> list[str]:
    """Split at `;`, `&&`, `||`, `|` and newlines that are outside single or double quotes.
    A quote character after a backslash, outside single quotes, is literal and opens or closes nothing."""
    parts, current, quote, previous = [], "", "", ""
    for char in command:
        escaped, previous = previous == "\\" and quote != "'", char
        if escaped and char in "'\"":
            current += char
        elif quote:
            quote = "" if char == quote else quote
            current += char
        elif char in "'\"":
            quote = char
            current += char
        elif char in ";|&\n":
            parts.append(current)
            current = ""
        else:
            current += char
    parts.append(current)
    return [PREFIX.sub("", part.strip()) for part in parts if part.strip()]


def words(segment: str) -> list[str]:
    """Unquoted words of a segment, without the command itself. Quoted arguments are left out."""
    return [w for w in re.findall(r"""'[^']*'|"[^"]*"|[^\s'"]+""", segment)[1:] if w[0] not in "'\""]


def broad_rm(segment: str) -> bool:
    if not re.match(r"^rm(?![\w-])", segment, re.I):
        return False
    args = [w.strip("'\"") for w in re.findall(r"""'[^']*'|"[^"]*"|\S+""", segment)[1:]]
    flags = [a for a in args if a.startswith("-")]
    recursive = any(a in ("--recursive",) or (not a.startswith("--") and re.search(r"[rR]", a)) for a in flags)
    return recursive and any(target.match(a) for target in BROAD_TARGETS for a in args if not a.startswith("-"))


def matches(command: str) -> list[str]:
    hits: list[str] = []
    for segment in segments(command):
        hits += [label for label, pattern in SEGMENT_RULES if re.search(pattern, segment)]
        rest = [w.lower() for w in words(segment)]
        for label, name, verb in WORD_RULES:
            if re.match(rf"^(?i:{name})(?:\.exe|\.cmd)?(?![\w-])", segment) and any(re.fullmatch(verb, w) for w in rest):
                hits.append(label)
        if re.match(r"^kubectl(?![\w-])", segment, re.I) and re.search(r"\brollout\s+(?:restart|undo)\b", " ".join(rest)):
            hits.append("kubectl rollout restart or undo")
        if broad_rm(segment):
            hits.append("recursive rm on a broad path")
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description="Advisory blocklist of known consequential command forms; a pass is not approval.")
    parser.add_argument("command")
    args = parser.parse_args()
    hits = matches(args.command)
    if hits:
        print("blocked by default command guard; approval is required")
        for hit in hits:
            print(f"matched: {hit}")
        return 3
    print("command is not in the default blocked set; still follow repository and host approval policy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
