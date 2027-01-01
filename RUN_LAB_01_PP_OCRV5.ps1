# ALINA LAB-01 / L01-EXP-001 — Пилот PP-OCRv5 Cyrillic.
# Только отдельная ветка LAB-01; без установки пакетов, без LLM.
[CmdletBinding()]
param(
    [string]$PythonPath = 'F:\ALINA-OCR-LAB\.venv\Scripts\python.exe',
    [string]$LabRoot = 'F:\ALINA-LAB-01',
    [string]$Parent = 'F:\ALINA-OCR-LAB\evidence\20261230T132139Z-9c829435\REPORT_BUNDLE.zip',
    [switch]$Acquire,
    [switch]$Test
)
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    Write-Host 'ALINA LAB-01 / L01-EXP-001: PP-OCRv5 Cyrillic (CPU)'
    if ((git branch --show-current) -ne 'feature/alina-lab-01-reader-classical') { throw 'LAB-01: wrong branch' }
    if (-not (Test-Path -LiteralPath $PythonPath -PathType Leaf)) { throw 'LAB-01: existing OCR Python not found; specify -PythonPath' }
    if ($Test) {
        & $PythonPath -B '.\TEST_LAB_01_PP_OCRV5.py'
        exit $LASTEXITCODE
    }
    $arguments = @('-B', '.\RUN_LAB_01_PP_OCRV5.py', '--lab-root', $LabRoot, '--parent', $Parent)
    if ($Acquire) { $arguments += '--acquire' }
    # Без автоматических загрузок: -Acquire есть только по явной команде владельца.
    & $PythonPath @arguments
    $code = $LASTEXITCODE
    $evidence = Join-Path $LabRoot 'evidence'
    if (Test-Path -LiteralPath $evidence) {
        $latest = Get-ChildItem -LiteralPath $evidence -Directory -Filter 'LAB-01-*' | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1
        if ($latest) { Start-Process explorer.exe -ArgumentList ('"' + $latest.FullName + '"') }
    }
    Write-Host "ALINA LAB-01: exit $code; 0 = full measurement, not OCR PASS."
    exit $code
} finally { Pop-Location }
