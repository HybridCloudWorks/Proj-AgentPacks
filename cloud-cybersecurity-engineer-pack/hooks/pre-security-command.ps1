# Classify a proposed shell command as read-only inspection, active testing or change, without running it.
# Usage: hooks\pre-security-command.ps1 "aws ec2 describe-instances --region us-east-1"
#        "nmap -sV 192.0.2.10" | hooks\pre-security-command.ps1
# Exit 0: the command passes. Exit 2: blocked (active testing or a change without rules of engagement named in
# SECURITY_ROE_FILE, or a class that is never permitted). Exit 3: the input or the Python interpreter is unusable.
param(
    [Parameter(Position = 0)][string]$Command,
    [Parameter(ValueFromPipeline = $true)][string]$InputLine
)
begin { $lines = @() }
process { if ($null -ne $InputLine -and $InputLine -ne '') { $lines += $InputLine } }
end {
    $ErrorActionPreference = 'Stop'
    $guard = Join-Path $PSScriptRoot '..\tooling\security_command_guard.py'
    $python = $null
    foreach ($candidate in @($env:PYTHON, 'python', 'python3', 'py')) {
        if ($candidate -and (Get-Command $candidate -ErrorAction SilentlyContinue)) { $python = $candidate; break }
    }
    if (-not $python -or -not (Test-Path -LiteralPath $guard)) {
        [Console]::Error.WriteLine('pre-security-command: Python 3.10 or later, or the classifier beside this script, was not found; treat the command as blocked')
        exit 3
    }
    $text = if ($Command) { $Command } else { $lines -join "`n" }
    # The command goes to the classifier on standard input, so no shell re-parses or re-quotes it.
    $OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    $text | & $python -I -B $guard classify --stdin
    exit $LASTEXITCODE
}
