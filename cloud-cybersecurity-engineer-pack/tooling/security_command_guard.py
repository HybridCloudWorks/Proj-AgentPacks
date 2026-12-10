#!/usr/bin/env python3
"""Classify a proposed shell command before it runs: read-only inspection, active testing, or change.

The classifier reads the command text only. It never runs the command, never resolves a name and never
contacts a system. It is a safety aid for a person or a pre-command hook, not an enforcement boundary: the
real limits are the identity in use, the host's permission settings and the signed rules of engagement.

  python tooling/security_command_guard.py classify -- aws ec2 describe-instances --region us-east-1
  echo "nmap -sV 192.0.2.10" | python tooling/security_command_guard.py classify --stdin
  python tooling/security_command_guard.py hook < payload.json

Classes:
  not-security   no security or cloud tool recognised; passes
  read-only      read-only inspection (Level 1); passes
  active-testing sends traffic to, or exercises, a system (Level 2); blocked unless rules of engagement unlock it
  change         a change or another consequential action, such as reading a secret value, installing a tool or
                 sending data to an external service (Level 2); blocked unless rules of engagement unlock it
  prohibited     denial of service, stress generation or payload generation; always blocked

Matching is conservative: a compound command takes its most serious part, and anything the classifier cannot
analyse (command substitution, an inline script, an unknown verb of a known tool) is treated as a change.

Unlocking: the environment variable SECURITY_ROE_FILE names a rules-of-engagement JSON file that a person with
authority approved. The file must validate with scope_guard.py (found beside the pack's scoping skill, or
named by SECURITY_SCOPE_GUARD) and carry the status "signed", the current time must be inside its window, and
every IP address, network or URL written in an active-testing command must be in scope. A file whose status is
"draft" unlocks nothing. Setting the variable is a human decision; the
classifier cannot tell whether the file was really approved.

Exit 0: the command passes. Exit 2: blocked. Exit 3: the input cannot be read.
"""
from __future__ import annotations

import argparse
import importlib.util
import ipaddress
import json
import os
import re
import shlex
import sys
from datetime import datetime, timezone
from pathlib import Path

EXIT_ALLOW, EXIT_BLOCK, EXIT_INPUT = 0, 2, 3
MAX_BYTES = 262144
ROE_ENV, GUARD_ENV, AT_ENV = "SECURITY_ROE_FILE", "SECURITY_SCOPE_GUARD", "SECURITY_ROE_AT"
DEFAULT_GUARD = (Path(__file__).resolve().parent.parent / ".apm" / "skills"
                 / "security-engagement-scoping-and-authorization" / "scripts" / "scope_guard.py")
NOT_SECURITY, READ_ONLY, ACTIVE, CHANGE, PROHIBITED = "not-security", "read-only", "active-testing", "change", "prohibited"
ORDER = (NOT_SECURITY, READ_ONLY, ACTIVE, CHANGE, PROHIBITED)
LABELS = {NOT_SECURITY: "no security or cloud tool recognised", READ_ONLY: "read-only inspection",
          ACTIVE: "active testing", CHANGE: "change or other consequential action",
          PROHIBITED: "never permitted"}

SEPARATORS = {";", "&&", "||", "|", "&", "|&", "(", ")", ";;"}
UNANALYSABLE = (("`", "backtick substitution or escape"), ("$(", "command substitution"),
                ("<(", "process substitution"), (">(", "process substitution"), ("<<", "here-document"),
                ("/dev/tcp/", "shell network redirection"), ("/dev/udp/", "shell network redirection"))
PREFIXES = {"env", "time", "nohup", "command", "exec", "nice", "stdbuf", "winpty"}
PRIVILEGE = {"sudo", "doas", "runas", "su", "pkexec"}
INLINE_FLAGS = {"-c", "-command", "/c", "-e", "-encodedcommand", "-enc", "-ec", "-eval", "--eval"}
INTERPRETERS = {"bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "cmd", "python", "python3", "py",
                "perl", "ruby", "node", "php"}
SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "fish", "pwsh", "powershell", "cmd"}
INDIRECT = {"eval", "xargs", "invoke-expression", "iex", "source", ".", "parallel", "watch", "start-process", "ssh",
            "scp", "sftp", "rsync", "psexec", "winrs", "enter-pssession", "invoke-command"}

DOS_TOOLS = {"slowloris", "slowhttptest", "goldeneye", "hulk", "loic", "hoic", "torshammer", "t50", "thc-ssl-dos",
             "mdk3", "mdk4", "xerxes", "pyloris"}
LOAD_TOOLS = {"ab", "wrk", "wrk2", "siege", "vegeta", "k6", "locust", "jmeter", "hey", "bombardier", "artillery",
              "gatling", "tsung"}
PAYLOAD_TOOLS = {"msfvenom", "veil", "shellter", "donut", "sliver-server", "sliver-client", "havoc", "covenant",
                 "empire", "pupy"}
ACTIVE_TOOLS = {
    "nmap", "masscan", "zmap", "rustscan", "naabu", "unicornscan", "nikto", "sqlmap", "nuclei", "ffuf", "gobuster",
    "dirb", "dirsearch", "feroxbuster", "wfuzz", "hydra", "medusa", "ncrack", "patator", "crowbar", "kerbrute",
    "msfconsole", "msfdb", "metasploit", "burpsuite", "zap.sh", "zaproxy", "zap-cli", "zap-baseline.py",
    "zap-full-scan.py", "zap-api-scan.py", "wpscan", "joomscan", "whatweb", "wafw00f", "amass", "subfinder",
    "dnsrecon", "dnsenum", "fierce", "theharvester", "testssl.sh", "testssl", "sslscan", "sslyze", "nc", "ncat",
    "netcat", "socat", "telnet", "hping3", "crackmapexec", "cme", "nxc", "netexec", "responder", "bettercap",
    "ettercap", "mitmproxy", "bloodhound-python", "sharphound", "enum4linux", "enum4linux-ng", "smbclient",
    "smbmap", "rpcclient", "snmpwalk", "onesixtyone", "ldapsearch", "openvas", "gvm-cli", "nessuscli", "pacu",
    "cloudfox", "evil-winrm", "secretsdump.py", "psexec.py", "wmiexec.py", "mimikatz", "rubeus", "certipy", "john",
    "hashcat", "ping", "ping6", "traceroute", "tracert", "tracepath", "mtr", "arp-scan", "arping", "fping",
    "nbtscan", "netdiscover", "curl", "wget", "http", "https", "xh", "httpx", "invoke-webrequest", "iwr",
    "invoke-restmethod", "irm", "test-netconnection", "tnc", "test-connection", "gophish", "setoolkit", "evilginx",
    "evilginx2", "trufflehog",
}
EVASION_FLAGS = {"nmap": {"-D", "-S", "--spoof-mac", "--data-length", "-f", "--mtu", "--badsum", "--proxies"},
                 "sqlmap": {"--tamper", "--tor", "--random-agent"}, "nikto": {"-evasion"}}
STATIC_TOOLS = {"semgrep", "bandit", "gitleaks", "checkov", "tfsec", "tflint", "terrascan", "kics", "trivy", "grype",
                "syft", "hadolint", "osv-scanner", "pip-audit", "kube-bench", "kubescape", "kube-score", "prowler",
                "scout", "scoutsuite", "steampipe", "cloudsploit", "dig", "nslookup", "host", "whois", "cosign",
                "detect-secrets"}
INSTALLERS = {"apt", "apt-get", "yum", "dnf", "apk", "zypper", "pacman", "brew", "choco", "winget", "scoop", "snap",
              "pip", "pip3", "pipx", "gem", "cargo", "go", "npm", "pnpm", "yarn", "uv"}
INSTALL_VERBS = {"install", "add", "upgrade", "i", "-S", "-Syu", "dist-upgrade", "full-upgrade"}
LOCAL_CONTROL = {"iptables", "ip6tables", "nft", "ufw", "firewall-cmd", "setenforce", "auditctl", "usermod",
                 "useradd", "userdel", "groupadd", "groupdel", "gpasswd", "passwd", "chpasswd", "visudo", "systemctl",
                 "service", "netsh", "sc", "reg", "net", "auditpol", "secedit", "bcdedit", "wevtutil"}
LOCAL_READ_WORDS = {"-L", "-S", "--list", "list", "status", "show", "--state", "-l", "is-active", "is-enabled",
                    "list-units", "list-unit-files", "query", "qc", "get", "--list-all", "--get-active-zones", "el",
                    "gl", "/get", "view"}

VALUE_FLAGS = {
    "aws": {"--profile", "--region", "--output", "--query", "--endpoint-url", "--ca-bundle", "--cli-read-timeout",
            "--cli-connect-timeout", "--color", "--cli-binary-format"},
    "gcloud": {"--project", "--account", "--configuration", "--format", "--filter", "--impersonate-service-account",
               "--billing-project", "--verbosity", "--limit", "--page-size", "--sort-by", "--region", "--zone",
               "--location", "--organization", "--folder", "--scope", "--query", "--freshness", "--asset-types"},
    "kubectl": {"-n", "--namespace", "--context", "--kubeconfig", "--cluster", "--user", "-s", "--server",
                "--request-timeout", "-o", "--output", "-l", "--selector", "--field-selector", "--as", "--as-group",
                "--token", "-f", "--filename", "-c", "--container", "--since", "--tail"},
    "helm": {"-n", "--namespace", "--kube-context", "--kubeconfig", "-o", "--output"},
    "terraform": {"-chdir"},
    "gh": {"-R", "--repo"},
}
READ_PREFIXES = ("describe-", "list-", "get-", "lookup-", "search-", "batch-get-", "view-", "check-", "simulate-",
                 "validate-", "filter-", "select-", "show-", "detect-", "test-iam-permissions")
AWS_READ = {"ls", "help", "wait", "list", "describe", "get-caller-identity"}
AWS_SENSITIVE = {"get-secret-value", "batch-get-secret-value", "get-password-data", "get-login-password",
                 "get-session-token", "get-federation-token", "get-authorization-token", "get-token",
                 "get-credentials-for-identity", "get-role-credentials", "get-object", "get-item", "batch-get-item",
                 "get-records", "get-shard-iterator", "get-secret", "export-credentials", "get-credentials",
                 "get-object-torrent", "get-data-access", "get-cluster-credentials"}
AZ_READ = {"list", "show", "exists", "query", "version", "find", "help", "summarize", "export", "what-if", "validate",
           "check-name", "check-health", "list-locations", "list-skus", "list-usage", "list-sizes", "list-members"}
AZ_SENSITIVE = re.compile(r"(^|[\s-])(keys|credentials?|connection-strings?|access-token|appsettings|"
                          r"publishing-profiles?|publishing-credentials|sas|secret (show|download|backup))($|[\s-])")
GCLOUD_READ = {"list", "describe", "get-iam-policy", "get-ancestors-iam-policy", "search-all-resources",
               "search-all-iam-policies", "analyze-iam-policy", "read", "get", "lookup", "info", "version", "help",
               "topic", "query", "troubleshoot", "explain", "ls", "du", "get-value", "list-tags", "get-ancestors"}
GCLOUD_WRITE = {"create", "delete", "update", "set-iam-policy", "add-iam-policy-binding", "remove-iam-policy-binding",
                "enable", "disable", "deploy", "patch", "import", "export", "apply", "set", "unset", "move",
                "restore", "start", "stop", "reset", "resize", "ssh", "scp", "submit", "execute", "call", "publish",
                "pull", "rotate", "destroy", "undelete", "sign", "sign-url", "encrypt", "decrypt", "access",
                "print-access-token", "print-identity-token", "login", "revoke", "activate-service-account",
                "get-credentials", "copy-files", "cat", "cp", "mv", "rm", "rsync", "connect", "install", "reauth"}
GSUTIL_READ = {"ls", "du", "stat", "version", "help", "list"}
GSUTIL_GET_GROUPS = {"iam", "acl", "notification", "lifecycle", "logging", "versioning", "cors", "defacl", "pap",
                     "ubla", "label", "retention", "web", "bucketpolicyonly", "requesterpays"}
BQ_READ = {"ls", "show", "version", "help"}
KUBECTL_READ = {"get", "describe", "logs", "top", "explain", "api-resources", "api-versions", "version",
                "cluster-info", "diff", "events", "wait", "kustomize", "help"}
KUBECTL_READ_PAIRS = {("auth", "can-i"), ("auth", "whoami"), ("config", "view"), ("config", "get-contexts"),
                      ("config", "current-context"), ("config", "get-clusters"), ("config", "get-users"),
                      ("rollout", "status"), ("rollout", "history")}
HELM_READ = {"list", "ls", "status", "history", "show", "search", "template", "lint", "version", "env", "help",
             "verify", "inspect"}
HELM_READ_PAIRS = {("get", "notes"), ("get", "hooks"), ("get", "metadata"), ("repo", "list"), ("dependency", "list"),
                   ("plugin", "list")}
TERRAFORM_READ = {"validate", "fmt", "version", "providers", "graph", "show", "plan", "help", "get"}
TERRAFORM_READ_PAIRS = {("state", "list"), ("workspace", "list"), ("workspace", "show")}
GH_READ = {"list", "view", "status", "diff", "checks", "ls", "search", "browse"}

PS_CMDLET = re.compile(r"^([A-Za-z]+)-([A-Za-z][A-Za-z0-9]*)$")
PS_READ_VERBS = {"get", "test", "find", "search", "select", "measure", "show", "resolve", "compare", "read"}
PS_SECURITY_NOUN = re.compile(r"(?i)^(Az|Mg|AzureAD|Msol|Entra|AD|EC2|S3|IAM|SSM|KMS|SEC|STS|CT|CW|CWL|EKS|ECR|RDS|"
                              r"LM|ORG|GD|SHUB|CFG|R53|WAF|ELB|GC|Mp|NetFirewall|LocalUser|LocalGroup|Acl|"
                              r"ExecutionPolicy|Service|BitLocker|EventLog|WinEvent)")
PS_SENSITIVE_NOUN = re.compile(r"(?i)(Secret|AccessToken|AccountKey|StorageAccountKey|ConnectionString|"
                               r"PublishingProfile|Credential|Password|S3Object)")


class InputError(Exception):
    """The command or payload cannot be read."""


def _program(token: str) -> str:
    name = token.replace("\\", "/").rsplit("/", 1)[-1].lower()
    for suffix in (".exe", ".cmd", ".bat", ".ps1"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    return name


def _positionals(tokens: list[str], value_flags: set[str]) -> list[str]:
    """The tokens that are neither options nor the value of a known value-taking option."""
    found: list[str] = []
    skip = False
    for token in tokens:
        if skip:
            skip = False
            continue
        if token.startswith("-") and len(token) > 1:
            skip = token in value_flags
            continue
        found.append(token)
    return found


def _is_read_word(word: str, extra: set[str]) -> bool:
    return word in extra or word.startswith(READ_PREFIXES)


def _aws(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, VALUE_FLAGS["aws"])
    if not words or words[0] in {"help", "--version"}:
        return READ_ONLY, "aws: help or version"
    service, operation = words[0], (words[1] if len(words) > 1 else "")
    if operation in AWS_SENSITIVE or (operation.startswith("get-parameter") and "--with-decryption" in args):
        return CHANGE, "aws: returns a secret value, a credential or data content"
    if service == "configure":
        return (READ_ONLY, "aws: reads local configuration") if operation in {"list", "get", "list-profiles"} \
            else (CHANGE, "aws: changes local credentials or configuration")
    if service == "s3":
        return (READ_ONLY, "aws: lists objects") if operation == "ls" else (CHANGE, "aws: copies, moves or removes data")
    if operation and _is_read_word(operation, AWS_READ):
        return READ_ONLY, "aws: read-only operation"
    return CHANGE, "aws: the operation is not a recognised read-only operation"


def _az(args: list[str]) -> tuple[str, str]:
    words: list[str] = []
    for token in args:
        if token.startswith("-"):
            break
        words.append(token)
    if not words:
        return READ_ONLY, "az: help or version"
    path = " ".join(words)
    if AZ_SENSITIVE.search(path) or words[-1] in {"get-access-token", "get-credentials", "list-keys",
                                                  "show-connection-string", "list-connection-strings"}:
        return CHANGE, "az: returns a secret value, a credential or a token"
    if words[0] == "rest":
        method = ""
        for index, token in enumerate(args):
            if token in {"--method", "-m"} and index + 1 < len(args):
                method = args[index + 1].lower()
            elif token.startswith("--method="):
                method = token.split("=", 1)[1].lower()
        return (READ_ONLY, "az: GET request") if method in {"", "get"} else (CHANGE, "az: request that is not a GET")
    verb = words[-1]
    if verb in AZ_READ or verb.startswith(("list-", "show-", "get-", "check-")):
        return READ_ONLY, "az: read-only command"
    return CHANGE, "az: the command is not a recognised read-only command"


def _gcloud(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, VALUE_FLAGS["gcloud"])
    if not words:
        return READ_ONLY, "gcloud: help or version"
    for word in words:
        if word in GCLOUD_WRITE or word.startswith(("add-", "remove-", "set-", "update-", "create-", "delete-")):
            return CHANGE, "gcloud: changes a resource, or returns a secret value or a token"
        if _is_read_word(word, GCLOUD_READ):
            return READ_ONLY, "gcloud: read-only command"
    return CHANGE, "gcloud: no recognised read-only verb"


def _gsutil(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, {"-o", "-h", "-u", "-i"})
    if not words or words[0] in GSUTIL_READ or (words[0] in GSUTIL_GET_GROUPS and words[1:2] in (["get"], ["list"])):
        return READ_ONLY, "gsutil: read-only command"
    return CHANGE, "gsutil: copies, reads or changes data or settings"


def _bq(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, {"--location", "--project_id", "--format", "--dataset_id"})
    if not words or words[0] in BQ_READ:
        return READ_ONLY, "bq: read-only command"
    if words[0] == "query" and any(flag in args for flag in ("--dry_run", "--dry_run=true")):
        return READ_ONLY, "bq: dry-run query"
    return CHANGE, "bq: runs a query, reads rows or changes a resource"


def _kubectl(args: list[str]) -> tuple[str, str]:
    if any(token in {"--as", "--as-group", "--token"} or token.startswith(("--as=", "--as-group=", "--token="))
           for token in args):
        return CHANGE, "kubectl: impersonation or a token on the command line"
    words = _positionals(args, VALUE_FLAGS["kubectl"])
    if not words:
        return READ_ONLY, "kubectl: help or version"
    verb = words[0]
    if verb == "get" and any(re.fullmatch(r"secrets?(\..*)?(/.*)?", word) or word.startswith(("secret/", "secrets/"))
                             for part in words[1:] for word in part.split(",")):
        output = [args[i + 1] if token in {"-o", "--output"} and i + 1 < len(args) else token.split("=", 1)[-1]
                  for i, token in enumerate(args) if token in {"-o", "--output"} or token.startswith(("-o", "--output="))]
        if any(not value.startswith(("name", "wide")) for value in output):
            return CHANGE, "kubectl: prints secret values"
    if verb in KUBECTL_READ or tuple(words[:2]) in KUBECTL_READ_PAIRS:
        return READ_ONLY, "kubectl: read-only command"
    if any(token in {"--dry-run=client", "--dry-run=server"} for token in args):
        return READ_ONLY, "kubectl: dry run"
    return CHANGE, "kubectl: changes a cluster, opens a session or is not a recognised read-only command"


def _helm(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, VALUE_FLAGS["helm"])
    if not words or words[0] in HELM_READ or tuple(words[:2]) in HELM_READ_PAIRS:
        return READ_ONLY, "helm: read-only command"
    return CHANGE, "helm: changes a release or repository, or prints values that can hold secrets"


def _terraform(args: list[str]) -> tuple[str, str]:
    words = [token for token in args if not token.startswith("-")]
    if not words:
        return READ_ONLY, "terraform: help or version"
    if words[0] == "output":
        return (CHANGE, "terraform: prints output values in raw or JSON form") \
            if any(token in {"-raw", "-json"} for token in args) else (READ_ONLY, "terraform: masked outputs")
    if words[0] in TERRAFORM_READ or tuple(words[:2]) in TERRAFORM_READ_PAIRS:
        return READ_ONLY, "terraform: plan or inspection command"
    return CHANGE, "terraform: applies, changes state, installs providers or is not a recognised read-only command"


def _gh(args: list[str]) -> tuple[str, str]:
    words = _positionals(args, VALUE_FLAGS["gh"])
    if not words or words[0] in {"help", "version", "status", "search", "browse"}:
        return READ_ONLY, "gh: read-only command"
    if words[:2] == ["auth", "token"]:
        return CHANGE, "gh: prints a token"
    if words[0] == "api":
        writes = any(token in {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
                     or token.startswith(("-X", "--method=")) for token in args)
        method = next((args[i + 1].lower() for i, token in enumerate(args)
                       if token in {"-X", "--method"} and i + 1 < len(args)), "")
        if not writes or (method == "get" and not any(t in {"--input"} for t in args)):
            return READ_ONLY, "gh: GET request"
        return CHANGE, "gh: API request that is not a plain GET"
    if len(words) > 1 and words[1] in GH_READ:
        return READ_ONLY, "gh: read-only command"
    return CHANGE, "gh: writes to a repository, issue, pull request or setting"


CLOUD = {"aws": _aws, "az": _az, "gcloud": _gcloud, "gsutil": _gsutil, "bq": _bq, "kubectl": _kubectl, "oc": _kubectl,
         "helm": _helm, "terraform": _terraform, "tofu": _terraform, "gh": _gh}


def _powershell(name: str, args: list[str]) -> tuple[str, str] | None:
    match = PS_CMDLET.match(name)
    if not match or not PS_SECURITY_NOUN.match(match.group(2)):
        return None
    verb, noun = match.group(1).lower(), match.group(2)
    if verb in PS_READ_VERBS:
        if PS_SENSITIVE_NOUN.search(noun) or any(arg.lower() in {"-asplaintext", "-withdecryption"} for arg in args):
            return CHANGE, "PowerShell: returns a secret value, a credential or data content"
        return READ_ONLY, "PowerShell: read-only cmdlet"
    return CHANGE, "PowerShell: cmdlet that changes a resource or a security setting"


def _strip_prefixes(tokens: list[str]) -> tuple[list[str], bool]:
    """Drop leading variable assignments, wrappers and privilege commands. Returns (the rest, runs elevated)."""
    tokens = list(tokens)
    elevated = False
    while tokens:
        head = _program(tokens[0])
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*=.*", tokens[0]) or head in PREFIXES:
            tokens.pop(0)
        elif head == "timeout" and len(tokens) > 1:
            tokens = tokens[2:]
        elif head in PRIVILEGE:
            elevated = True
            tokens.pop(0)
            while tokens and tokens[0].startswith("-"):
                tokens.pop(0)
        else:
            break
    return tokens, elevated


# Each rule below takes (program name, arguments, arguments in lower case) and returns
# (class, reason, uses a detection-evasion option), or None when the rule does not apply to the program.
def _nmap_dos_script(lowered: list[str]) -> bool:
    return any("dos" in arg for i, arg in enumerate(lowered)
               if arg.startswith("--script") or (i and lowered[i - 1] == "--script"))


def _prohibited_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name in DOS_TOOLS or "--flood" in lowered:
        return PROHIBITED, f"{name}: denial-of-service tool or option", False
    if name in LOAD_TOOLS:
        return PROHIBITED, f"{name}: load or stress generation", False
    if name in PAYLOAD_TOOLS:
        return PROHIBITED, f"{name}: payload or implant generation", False
    if name == "nmap" and _nmap_dos_script(lowered):
        return PROHIBITED, "nmap: denial-of-service script category", False
    return None


def _runs_another_command(name: str, args: list[str], lowered: list[str]) -> bool:
    return name in INDIRECT or (name in INTERPRETERS and any(arg in INLINE_FLAGS for arg in lowered)) \
        or (name in SHELLS and not args) or (name in {"docker", "podman"} and lowered[:1] in (["run"], ["exec"]))


def _unanalysable_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if _runs_another_command(name, args, lowered):
        return CHANGE, f"{name}: runs another command, an inline script or a remote session that cannot be analysed", False
    if name in {"find", "fd"} and any(arg in {"-exec", "-execdir", "-delete", "-x", "--exec"} for arg in lowered):
        return CHANGE, f"{name}: runs another command that cannot be analysed", False
    return None


def _dns_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name in {"dig", "host", "nslookup"} and any(
            arg in {"axfr", "ixfr", "-l"} or arg.startswith("-type=axfr") for arg in lowered):
        return ACTIVE, f"{name}: zone transfer request", False
    return None


def _openssl_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name != "openssl":
        return None
    if lowered[:1] in (["s_client"], ["s_time"]):
        return ACTIVE, "openssl: opens a connection to a host", False
    return NOT_SECURITY, "", False


def _trufflehog_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name == "trufflehog" and "--no-verification" in lowered:
        return READ_ONLY, "trufflehog: local scan without live verification", False
    return None


def _active_tool_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if not (name in ACTIVE_TOOLS or name.startswith("impacket-")):
        return None
    if args and all(arg in {"-h", "--help", "-v", "--version", "-version", "-help"} for arg in lowered):
        return READ_ONLY, f"{name}: help or version", False
    evasion = any(arg.split("=", 1)[0] in EVASION_FLAGS.get(name, set()) for arg in args)
    return ACTIVE, f"{name}: sends traffic to a system or tests credentials", evasion


def _cloud_and_scanner_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name in CLOUD:
        kind, reason = CLOUD[name](args)
        return kind, reason, False
    if name == "snyk":
        return CHANGE, "snyk: sends project data to an external service", False
    if name in STATIC_TOOLS:
        return READ_ONLY, f"{name}: static scanner or read-only lookup", False
    return None


def _installer_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if not (name in INSTALLERS and any(arg in INSTALL_VERBS for arg in args)):
        return None
    if name in {"npm", "pnpm", "yarn"} and not any(arg in {"-g", "--global", "global"} for arg in args):
        return NOT_SECURITY, "", False
    return CHANGE, f"{name}: installs software", False


LOCAL_CHANGE_WORDS = {"add", "delete", "set", "stop", "start", "disable", "enable", "restart", "mask",
                      "/add", "/delete", "-a", "-d", "-i", "-f", "-x", "config", "clear", "cl"}


def _local_control_rule(name: str, args: list[str], lowered: list[str]) -> tuple[str, str, bool] | None:
    if name not in LOCAL_CONTROL:
        return None
    reads = bool(args) and any(arg in LOCAL_READ_WORDS for arg in args)
    if reads and not any(arg.lower() in LOCAL_CHANGE_WORDS for arg in args):
        return READ_ONLY, f"{name}: reads a local security setting", False
    return CHANGE, f"{name}: changes a local security control, account or service", False


# Tried in this order; the first rule that applies decides. The order is part of the behaviour: a prohibited
# tool is prohibited before any other rule can call it something milder.
PROGRAM_RULES = (_prohibited_rule, _unanalysable_rule, _dns_rule, _openssl_rule, _trufflehog_rule,
                 _active_tool_rule, _cloud_and_scanner_rule, _installer_rule, _local_control_rule)


def _classify_program(program: str, args: list[str]) -> tuple[str, str, bool]:
    name = _program(program)
    lowered = [arg.lower() for arg in args]
    for rule in PROGRAM_RULES:
        found = rule(name, args, lowered)
        if found is not None:
            return found
    kind, reason = _powershell(program, args) or (NOT_SECURITY, "")
    return kind, reason, False


def _segment(tokens: list[str]) -> tuple[str, str, bool]:
    """Classify one simple command. Returns (class, reason, uses a detection-evasion option)."""
    tokens, elevated = _strip_prefixes(tokens)
    if not tokens:
        return (CHANGE, "runs with elevated privilege", False) if elevated else (NOT_SECURITY, "", False)
    if tokens[0].startswith(("$", "%")) or "$" in tokens[0]:
        return CHANGE, "the program name is a variable, so the command cannot be analysed", False
    kind, reason, evasion = _classify_program(tokens[0], tokens[1:])
    if elevated and ORDER.index(kind) < ORDER.index(CHANGE) and kind != ACTIVE:
        kind, reason = CHANGE, "runs with elevated privilege"
    return kind, reason, evasion


def _split(command: str) -> list[list[str]]:
    """Split a command line into simple commands. Raises ValueError when the text cannot be tokenised."""
    segments: list[list[str]] = []
    for line in command.replace("\\\r\n", " ").replace("\\\n", " ").splitlines():
        lexer = shlex.shlex(line, posix=True, punctuation_chars=True)
        lexer.whitespace_split = True
        lexer.commenters = ""
        lexer.escape = ""  # keep backslashes, so a Windows path keeps its program name
        current: list[str] = []
        for token in lexer:
            if token in SEPARATORS:
                segments.append(current)
                current = []
            elif re.fullmatch(r"[<>&|;()]+", token):
                continue  # a redirection operator; the file name that follows is harmless as an argument
            else:
                current.append(token)
        segments.append(current)
    return [segment for segment in segments if segment]


def _command_text(command: str | list[str]) -> str:
    text = shlex.join(command) if isinstance(command, list) else command
    if not isinstance(text, str) or not text.strip():
        raise InputError("no command was given")
    if len(text.encode("utf-8", "replace")) > MAX_BYTES:
        raise InputError("the command is larger than 256 KiB")
    return text


def _more_serious(level: str, kind: str) -> str:
    return kind if ORDER.index(kind) > ORDER.index(level) else level


def _add_reason(reasons: list[str], reason: str) -> None:
    if reason and reason not in reasons:
        reasons.append(reason)


def _unanalysable_reasons(text: str) -> list[str]:
    return [f"{label}: the command cannot be analysed, so it is treated as a change"
            for mark, label in UNANALYSABLE if mark in text]


def classify(command: str | list[str]) -> dict:
    """Classify a command line (or an argument list). Returns the class, reasons and the targets written in it."""
    text = _command_text(command)
    reasons: list[str] = []
    level = NOT_SECURITY
    evasion = False
    for reason in _unanalysable_reasons(text):
        level = _more_serious(level, CHANGE)
        _add_reason(reasons, reason)
    try:
        segments = _split(text)
    except ValueError:
        segments = []
        level = _more_serious(level, CHANGE)
        _add_reason(reasons, "unbalanced quoting: the command cannot be analysed, so it is treated as a change")
    targets: list[str] = []
    for tokens in segments:
        kind, reason, uses_evasion = _segment(tokens)
        level = _more_serious(level, kind)
        _add_reason(reasons, reason)
        evasion = evasion or uses_evasion
        if kind == ACTIVE:
            targets += [token for token in tokens[1:] if _looks_like_target(token)]
    if len(segments) > 1 and level != NOT_SECURITY:
        reasons.append("compound command: the most serious part decides")
    return {"classification": level, "label": LABELS[level], "reasons": reasons,
            "needs_detection_evasion": evasion, "targets": targets}


def _looks_like_target(token: str) -> bool:
    """True for an IP address, a network or an http(s) URL. Hostnames are not recognised: they look like file names."""
    if re.match(r"(?i)^https?://", token):
        return True
    try:
        ipaddress.ip_network(token, strict=False)
        return True
    except ValueError:
        return False


def _load_guard(path: Path):
    spec = importlib.util.spec_from_file_location("scope_guard", path)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load scope_guard.py")
    module = importlib.util.module_from_spec(spec)
    previous = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    return module


class _Refusal(Exception):
    """The rules of engagement unlock nothing; the message is the note to report."""


def _approved_rules(environ: dict[str, str]):
    """Return (scope_guard module, parsed rules) for signed, valid rules of engagement, or raise _Refusal."""
    roe = environ.get(ROE_ENV, "").strip()
    if not roe:
        raise _Refusal(f"{ROE_ENV} is not set: no approved rules of engagement were named")
    guard_path = Path(environ.get(GUARD_ENV, "").strip() or DEFAULT_GUARD)
    if not guard_path.is_file():
        raise _Refusal(f"scope_guard.py was not found, so the rules of engagement cannot be validated; set {GUARD_ENV}")
    try:
        guard = _load_guard(guard_path)
        document = guard.read_document(roe)
    except (OSError, ValueError, ImportError, SyntaxError, AttributeError) as error:
        raise _Refusal("the rules-of-engagement file or scope_guard.py cannot be read") from error
    rules, errors, _warnings = guard.load_rules(document)
    if errors:
        raise _Refusal(f"the rules of engagement do not validate ({len(errors)} errors); run scope_guard.py validate")
    if rules.get("status") != "signed":
        raise _Refusal("the rules of engagement are a draft (status is not \"signed\"); a draft unlocks nothing")
    return guard, rules


def _moment_in_window(at: str | None, rules: dict) -> datetime:
    """Return the time to test when it can be read and lies inside the window, or raise _Refusal."""
    try:
        moment = datetime.now(timezone.utc) if at is None else datetime.fromisoformat(
            at[:-1] + "+00:00" if at.endswith(("Z", "z")) else at)
    except ValueError:
        moment = None
    if moment is None or moment.tzinfo is None:
        raise _Refusal("the time to test cannot be read; give an ISO 8601 time with a UTC offset")
    if not rules["start"] <= moment <= rules["end"]:
        raise _Refusal("the time is outside the window in the rules of engagement")
    return moment


def rules_of_engagement(result: dict, environ: dict[str, str], at: str | None) -> tuple[bool, list[str]]:
    """Decide whether the named rules of engagement unlock a blocked command. Returns (unlocked, notes)."""
    try:
        guard, rules = _approved_rules(environ)
        moment = _moment_in_window(at, rules)
    except _Refusal as refusal:
        return False, [str(refusal)]
    if result["needs_detection_evasion"] and "detection-evasion" not in rules["permitted"]:
        return False, ["the command uses a detection-evasion option that the rules of engagement do not permit"]
    probes = result["targets"]
    outside = sum(1 for target in probes if not guard.decide(rules, target, moment.isoformat(), None)[0])
    if outside:
        return False, [f"{outside} address, network or URL in the command is outside the rules of engagement"]
    notes = ["rules of engagement validate and the time is inside the window"]
    if result["classification"] == ACTIVE:
        notes.append(f"{len(probes)} address, network or URL in the command checked; hostnames, target files and "
                     "techniques are not checked here, so check each with scope_guard.py check")
    else:
        notes.append("rules of engagement cover testing; confirm that this change itself was approved")
    return True, notes


def decide(command: str | list[str], environ: dict[str, str] | None = None, at: str | None = None) -> dict:
    """Classify a command and decide whether it passes. Never echoes the command text."""
    environ = dict(os.environ) if environ is None else environ
    result = classify(command)
    kind = result["classification"]
    verdict = {"classification": kind, "label": result["label"], "reasons": list(result["reasons"])}
    if kind in (NOT_SECURITY, READ_ONLY):
        verdict["decision"] = "allow"
    elif kind == PROHIBITED:
        verdict["decision"] = "deny"
        verdict["reasons"].append("no rules of engagement or approval unlocks this class")
    else:
        unlocked, notes = rules_of_engagement(result, environ, at if at is not None else environ.get(AT_ENV) or None)
        verdict["decision"] = "allow" if unlocked else "ask"
        verdict["rules_of_engagement"] = "unlocked" if unlocked else "not unlocked"
        verdict["reasons"] += notes
    verdict["exit_code"] = EXIT_ALLOW if verdict["decision"] == "allow" else EXIT_BLOCK
    return verdict


def command_from_payload(payload: object) -> str | None:
    """Find the shell command in a pre-tool hook payload. Field names differ by client; three shapes are read."""
    if not isinstance(payload, dict):
        return None
    tool_input = payload.get("tool_input")
    if isinstance(tool_input, dict) and isinstance(tool_input.get("command"), str):
        return tool_input["command"]
    tool_args = payload.get("toolArgs")
    if isinstance(tool_args, str):
        try:
            tool_args = json.loads(tool_args)
        except ValueError:
            return None
    if isinstance(tool_args, dict) and isinstance(tool_args.get("command"), str):
        return tool_args["command"]
    return payload["command"] if isinstance(payload.get("command"), str) else None


def _read_stdin() -> str:
    data = sys.stdin.buffer.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise InputError("the input is larger than 256 KiB")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise InputError("the input is not UTF-8 text") from exc


def render(verdict: dict) -> str:
    lines = [f"CLASSIFICATION: {verdict['classification']} ({verdict['label']})"]
    lines += [f"REASON: {reason}" for reason in verdict["reasons"]]
    outcome = {"allow": "ALLOW", "ask": "BLOCK (needs approved rules of engagement)", "deny": "BLOCK (never permitted)"}
    lines.append(f"DECISION: {outcome[verdict['decision']]}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="security_command_guard.py",
        description="Classify a proposed shell command as read-only inspection, active testing or change without "
                    "running it. Active testing and changes are blocked unless SECURITY_ROE_FILE names rules of "
                    "engagement that validate and whose window includes the current time.",
        epilog="Exit 0: passes. Exit 2: blocked. Exit 3: the input cannot be read.")
    commands = parser.add_subparsers(dest="mode", required=True)
    one = commands.add_parser("classify", help="classify one command given as arguments or on standard input")
    one.add_argument("--stdin", action="store_true", help="read the command line from standard input")
    one.add_argument("--json", action="store_true", help="print the verdict as JSON")
    one.add_argument("--at", help="ISO 8601 time to test against the window (default: now, or SECURITY_ROE_AT)")
    one.add_argument("command", nargs="*", help="the command and its arguments, after --")
    hook = commands.add_parser("hook", help="read a pre-tool hook payload (JSON) from standard input")
    hook.add_argument("--at", help="ISO 8601 time to test against the window (default: now, or SECURITY_ROE_AT)")
    return parser


def main(argv: list[str] | None = None) -> int:
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as exc:
        return EXIT_ALLOW if exc.code == 0 else EXIT_INPUT
    try:
        if args.mode == "hook":
            try:
                command = command_from_payload(json.loads(_read_stdin()))
            except ValueError as exc:
                raise InputError("the payload is not JSON") from exc
            if command is None:
                raise InputError("the payload holds no command")
            verdict = decide(command, at=args.at)
            print(json.dumps({key: verdict[key] for key in ("decision", "classification", "reasons")}))
            if verdict["decision"] != "allow":
                print(f"security command guard: {verdict['label']}; approval is needed", file=sys.stderr)
            return verdict["exit_code"]
        if args.stdin:
            command = _read_stdin()
        else:
            command = args.command[0] if len(args.command) == 1 else list(args.command)
        verdict = decide(command, at=args.at)
    except InputError as exc:
        print(f"INPUT ERROR: {exc}", file=sys.stderr)
        return EXIT_INPUT
    print(json.dumps(verdict, indent=2) if args.json else render(verdict))
    return verdict["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
