[CmdletBinding()]
param(
    [switch]$Test,
    [switch]$InstallBrowser
)
# Explicit operator setup only. Normal launch / preflight never installs packages.
$ErrorActionPreference = "Continue"
Push-Location $PSScriptRoot
try {
    $venv = Join-Path $PSScriptRoot ".venv-alina-reader"
    $py = Join-Path $venv "Scripts\python.exe"
    if (-not (Test-Path -LiteralPath $py)) {
        if (Test-Path -LiteralPath $venv) {
            throw "Existing incomplete managed environment. Inspect it before repairing; no files deleted."
        }
        $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if (-not $launcher) { throw "Python launcher with Python 3.12 required." }
        & $launcher.Source -3.12 -m venv $venv
        if ($LASTEXITCODE -ne 0) { throw "Virtual environment creation failed." }
    }
    & $py -c "import sys; sys.exit(0 if sys.prefix != sys.base_prefix and sys.version_info[:2] == (3,12) else 1)"
    if ($LASTEXITCODE -ne 0) { throw "Managed Python 3.12 environment invalid." }
    & $py -m pip --disable-pip-version-check install -r requirements/reader-qa.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
    & $py -m pip check
    if ($LASTEXITCODE -ne 0) { throw "Dependency consistency check failed." }
    if ($InstallBrowser) {
        & $py -m playwright install chromium
        if ($LASTEXITCODE -ne 0) { throw "Chromium installation failed." }
    }
    & $py -B -m src.alina_reader.preflight
    $code = $LASTEXITCODE
    if ($code -ne 0) {
        Write-Host "Preflight not complete. Inspect data\reader-preflight\LATEST.json. No full QA started." -ForegroundColor Yellow
        if ($code -eq 2) {
            Write-Host "If only browser is missing, install Chromium explicitly with -InstallBrowser."
        }
        exit $code
    }
    if ($Test) {
        powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -PythonPath $py -Test -Formats -Load
        exit $LASTEXITCODE
    }
    exit 0
} finally {
    Pop-Location
}
