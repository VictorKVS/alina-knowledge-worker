[CmdletBinding()]
param(
    [string]$PythonPath = "",
    [int]$Port = 18782,
    [switch]$NoBrowser,
    [switch]$Test
)
$ErrorActionPreference = "Continue"
Push-Location $PSScriptRoot
try {
    $prefix = @()
    if ($PythonPath) {
        $python = (Resolve-Path -LiteralPath $PythonPath -ErrorAction Stop).Path
    } else {
        $launcher = Get-Command py.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($launcher) {
            $python = $launcher.Source
            $prefix = @("-3.12")
        } else {
            $cmd = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if (-not $cmd) { throw "Python 3.11+ is required." }
            $python = $cmd.Source
        }
    }
    & $python @prefix -c "import sys; print(sys.version); sys.exit(0 if sys.version_info >= (3,11) else 1)"
    if ($LASTEXITCODE -ne 0) { throw "Select Python 3.11+ with -PythonPath (Python 3.12 preferred)." }
    if ($Test) {
        $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
        $out = Join-Path $PSScriptRoot "data\reader-test-evidence\$stamp"
        New-Item -ItemType Directory -Path $out -Force | Out-Null
        git rev-parse HEAD | Set-Content -Encoding UTF8 (Join-Path $out "COMMIT.txt")
        & $python @prefix --version | Set-Content -Encoding UTF8 (Join-Path $out "PYTHON.txt")
        $testArgs = $prefix + @("-B", "-m", "unittest", "discover", "-s", "tests/reader", "-v")
        $proc = Start-Process -FilePath $python -ArgumentList $testArgs -WorkingDirectory $PSScriptRoot -NoNewWindow -Wait -PassThru `
            -RedirectStandardOutput (Join-Path $out "stdout.txt") -RedirectStandardError (Join-Path $out "TEST_REPORT.txt")
        Get-Content (Join-Path $out "stdout.txt")
        Get-Content (Join-Path $out "TEST_REPORT.txt")
        $code = $proc.ExitCode
        $code | Set-Content (Join-Path $out "EXIT_CODE.txt")
        Write-Host "READER TEST EXIT CODE: $code"
        Start-Process explorer.exe -ArgumentList ('"' + $out + '"')
        exit $code
    }
    $arguments = @("-B", "-m", "src.alina_reader", "--port", "$Port")
    if ($NoBrowser) { $arguments += "--no-browser" }
    & $python @prefix @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
