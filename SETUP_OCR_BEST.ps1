[CmdletBinding()]
param([switch]$Test)
# Explicit operator action. Does not touch the production tessdata.
$ErrorActionPreference = "Stop"
Push-Location $PSScriptRoot
try {
    $fast = Join-Path $PSScriptRoot "data\ocr-tessdata"
    $best = Join-Path $PSScriptRoot "data\ocr-tessdata-best"
    if (-not (Test-Path (Join-Path $fast "configs\tsv"))) {
        throw "The existing FAST tessdata configs/tsv is missing. Do not modify the source installation."
    }
    New-Item -ItemType Directory -Path (Join-Path $best "configs") -Force | Out-Null
    Copy-Item (Join-Path $fast "configs\tsv") (Join-Path $best "configs\tsv") -Force
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $base = "https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/4.1.0"
    foreach ($lang in @("rus", "eng")) {
        $dest = Join-Path $best "$lang.traineddata"
        if (-not (Test-Path -LiteralPath $dest)) {
            $tmp = "$dest.download"
            Write-Host "Downloading BEST model: $lang"
            Invoke-WebRequest -Uri "$base/$lang.traineddata" -OutFile $tmp -UseBasicParsing
            $size = (Get-Item -LiteralPath $tmp).Length
            if ($size -lt 1000000 -or $size -gt 100000000) { throw "Unexpected model size." }
            Move-Item -LiteralPath $tmp -Destination $dest
        }
    }
    foreach ($family in @($fast, $best)) {
        Write-Host "Model family: $(Split-Path $family -Leaf)"
        Get-FileHash (Join-Path $family "*.traineddata") -Algorithm SHA256 |
            Select-Object @{Name="File";Expression={Split-Path $_.Path -Leaf}}, Hash |
            Format-Table -AutoSize
    }
    if ($Test) {
        powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -OcrModelAB
        exit $LASTEXITCODE
    }
    exit 0
} finally {
    Pop-Location
}
