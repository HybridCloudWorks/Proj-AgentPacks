# Check a completion report against the pack's report contract before the work is declared done.
# Usage: hooks\post-security-report.ps1 -Report path\to\completion.json
# Exit 0: the report conforms. Exit 1: it does not. Exit 2: unreadable report or no usable Python.
param([Parameter(Mandatory = $true, Position = 0)][string]$Report)
$ErrorActionPreference = 'Stop'
$checker = Join-Path $PSScriptRoot '..\tooling\completion_contract.py'
$python = $null
foreach ($candidate in @($env:PYTHON, 'python', 'python3', 'py')) {
    if ($candidate -and (Get-Command $candidate -ErrorAction SilentlyContinue)) { $python = $candidate; break }
}
if (-not $python -or -not (Test-Path -LiteralPath $checker)) {
    [Console]::Error.WriteLine('post-security-report: Python 3.10 or later, or the checker beside this script, was not found; the report was not checked')
    exit 2
}
& $python -I -B $checker --report $Report
exit $LASTEXITCODE
