[CmdletBinding()]
param(
    [switch]$PullMissing,
    [ValidateRange(0,100)][double]$DownloadBudgetGB = 0,
    [string[]]$Models,
    [string]$Resume
)
$ErrorActionPreference = 'Stop'
$lab = 'F:\ALINA-OCR-LAB'
$python = Join-Path $lab '.venv\Scripts\python.exe'
$runner = Join-Path $PSScriptRoot 'RUN_ALINA_MODEL_BENCHMARK.py'
$want = '13a1e3a81fc15f50e0468ba2a41023315c4c59859ac1c4540b366ebffe59fe53'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'OCR laboratory Python not found' }
if (-not (Test-Path -LiteralPath $runner -PathType Leaf)) { throw 'Benchmark runner not found' }
if ($PullMissing -and $DownloadBudgetGB -le 0) { throw 'Specify positive -DownloadBudgetGB for optional downloads' }
$parent = Get-ChildItem -LiteralPath (Join-Path $lab 'evidence') -Filter 'REPORT_BUNDLE.zip' -Recurse -File |
    Where-Object { (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash -eq $want } |
    Select-Object -First 1
if (-not $parent) { throw 'Pinned DR-09.13B archive not found' }
$arguments = @($runner, '--mixed-run', $parent.DirectoryName)
if ($PullMissing) { $arguments += @('--pull-missing', '--download-budget-gb', $DownloadBudgetGB.ToString([Globalization.CultureInfo]::InvariantCulture)) }
if ($Models) { $arguments += '--models'; $arguments += $Models }
if ($Resume) { $arguments += @('--resume', $Resume) }
& $python @arguments
exit $LASTEXITCODE
