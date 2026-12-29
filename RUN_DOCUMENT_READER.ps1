[CmdletBinding()]
param(
    [string]$PythonPath = "",
    [int]$Port = 18782,
    [switch]$NoBrowser,
    [switch]$Test,
    [switch]$Load,
    [switch]$Preflight,
    [switch]$OcrAB,
    [switch]$OcrModelAB,
    [switch]$OcrLineAB,
    [switch]$OcrGlyph,
    [switch]$OcrDual,
    [switch]$OcrLang,
    [switch]$OcrDict,
    [switch]$OcrVision,
    [switch]$OcrVisionRepeat,
    [switch]$Formats,
    [switch]$PdfReview,
    [switch]$PdfReviewDemo,
    [switch]$PdfMixedReviewDemo,
    [switch]$PdfRegionReviewDemo
)
$ErrorActionPreference = "Continue"
Push-Location $PSScriptRoot
try {
    $prefix = @()
    if ($PythonPath) {
        $python = (Resolve-Path -LiteralPath $PythonPath -ErrorAction Stop).Path
    } else {
        $managed = Join-Path $PSScriptRoot ".venv-alina-reader\Scripts\python.exe"
        if (Test-Path -LiteralPath $managed) {
            $python = $managed
        } else {
            $local = @()
            foreach ($dir in (Get-ChildItem -Directory -Force | Where-Object { $_.Name -like ".venv*" -or $_.Name -like "venv*" })) {
                $candidate = Join-Path $dir.FullName "Scripts\python.exe"
                if (Test-Path -LiteralPath $candidate) {
                    $local += $candidate
                }
            }
            if ($local.Count -eq 1) {
                $python = $local[0]
            } elseif ($local.Count -gt 1) {
                $local | ForEach-Object { Write-Host $_ }
                throw "Multiple project Python environments. Specify -PythonPath."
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
        }
    }
    & $python @prefix -c "import sys; print(sys.version); sys.exit(0 if sys.version_info >= (3,11) else 1)"
    if ($LASTEXITCODE -ne 0) { throw "Select Python 3.11+ with -PythonPath (Python 3.12 preferred)." }
    if ($PdfReview -or $PdfReviewDemo -or $PdfMixedReviewDemo -or $PdfRegionReviewDemo) {
        if ((@($PdfReviewDemo, $PdfMixedReviewDemo, $PdfRegionReviewDemo) | Where-Object { $_ }).Count -gt 1) { throw "Select one review demo." }
        if ($Preflight -or $OcrVisionRepeat -or $OcrVision -or $OcrDict -or $OcrLang -or $OcrDual -or $OcrGlyph -or $OcrLineAB -or $OcrModelAB -or $OcrAB -or $Test -or $Load -or $Formats) {
            throw "Select PDF review or QA, not both."
        }
        $reviewArgs = @("-B", "-m", "src.alina_reader.pdf_review_ui")
        if ($PdfRegionReviewDemo) { $reviewArgs += "--region-demo" }
        elseif ($PdfMixedReviewDemo) { $reviewArgs += "--mixed-demo" }
        elseif ($PdfReviewDemo) { $reviewArgs += "--demo" }
        & $python @prefix @reviewArgs
        $code = $LASTEXITCODE
        Write-Host "PDF REVIEW EXIT CODE: $code (not an OCR accuracy result)"
        $reviewRoot = Join-Path $PSScriptRoot "data\pdf-review-ui"
        if (Test-Path -LiteralPath $reviewRoot) {
            Start-Process explorer.exe -ArgumentList ('"' + $reviewRoot + '"')
        }
        exit $code
    }
    if ($Preflight) {
        & $python @prefix -B -m src.alina_reader.preflight
        exit $LASTEXITCODE
    }
    if ($OcrVisionRepeat -or $OcrVision -or $OcrDict -or $OcrLang -or $OcrDual -or $OcrGlyph -or $OcrLineAB -or $OcrModelAB -or $OcrAB -or $Test -or $Load -or $Formats) {
        $runId = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ") + "-" + [guid]::NewGuid().ToString("N").Substring(0,8)
        $out = Join-Path $PSScriptRoot ("data\reader-test-evidence\" + $runId)
        if ($OcrVisionRepeat) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_vision_repeat_probe", "--run-id", $runId)
        } elseif ($OcrVision) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_vision_probe", "--run-id", $runId)
        } elseif ($OcrDict) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_dict_probe", "--run-id", $runId)
        } elseif ($OcrLang) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_lang_probe", "--run-id", $runId)
        } elseif ($OcrDual) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_dual_probe", "--run-id", $runId)
        } elseif ($OcrGlyph) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_glyph_probe", "--run-id", $runId)
        } elseif ($OcrLineAB) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_line_probe", "--run-id", $runId)
        } elseif ($OcrModelAB) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_model_probe", "--run-id", $runId)
        } elseif ($OcrAB) {
            $qaArgs = @("-B", "-m", "evals.reader.ocr_ab_probe", "--run-id", $runId)
        } else {
            $qaArgs = @("-B", "-m", "evals.reader.run_report", "--run-id", $runId)
            if ($Load) { $qaArgs += "--load" }
            if ($Formats) { $qaArgs += "--formats" }
        }
        & $python @prefix @qaArgs
        $code = $LASTEXITCODE
        Write-Host "READER AUTOMATED REPORT EXIT CODE: $code"
        if (Test-Path -LiteralPath $out) {
            $reportHtml = Join-Path $out "REPORT.html"
            if (Test-Path -LiteralPath $reportHtml) {
                Start-Process -FilePath $reportHtml
            }
            Start-Process explorer.exe -ArgumentList ('"' + $out + '"')
        }
        exit $code
    }
    $arguments = @("-B", "-m", "src.alina_reader", "--port", "$Port")
    if ($NoBrowser) { $arguments += "--no-browser" }
    & $python @prefix @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
