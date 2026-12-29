[CmdletBinding()]
param([string]$LabRoot = "F:\ALINA-OCR-LAB")
# DR-09.12A. Explicit online acquisition, then local verified wheel install.
# No production dependency changes, no model downloads, no document processing.
$ErrorActionPreference = "Stop"
$root = (Resolve-Path -LiteralPath $LabRoot).Path
$python = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Lab Python missing" }
$repoRoot = (Resolve-Path -LiteralPath $PSScriptRoot).Path
if ($root.TrimEnd('\').Equals($repoRoot.TrimEnd('\'), [StringComparison]::OrdinalIgnoreCase) -or
    $root.StartsWith($repoRoot.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) { throw "Lab must be outside Reader repository" }
function Run-Python {
    param([string[]]$Arguments)
    & $python @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Python step failed (exit $LASTEXITCODE)" }
}
Run-Python -Arguments @("-c","import sys,struct; assert sys.version_info[:2]==(3,12) and struct.calcsize('P')==8 and sys.prefix!=sys.base_prefix; print(sys.version)")
$packages = & $python -m pip --isolated list --format=json
if ($LASTEXITCODE -ne 0) { throw "pip inventory failed" }
$installed = @($packages | ConvertFrom-Json)
if (@($installed | Where-Object { $_.name -notin @("pip","setuptools") }).Count -gt 0) { throw "Lab venv is not fresh; inspect packages before retry" }
$runId = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ") + "-" + [guid]::NewGuid().ToString("N").Substring(0,8)
$out = Join-Path $root ("evidence\" + $runId)
$wheels = Join-Path $out "wheelhouse"
New-Item -ItemType Directory -Path $wheels -Force | Out-Null
$targets = @("rapidocr==3.10.1","onnxruntime==1.32.0")
try {
    Run-Python -Arguments (@("-m","pip","--isolated","download","--only-binary=:all:","--index-url","https://pypi.org/simple","--dest",$wheels) + $targets)
    $manifest = @()
    foreach ($wheel in @(Get-ChildItem -LiteralPath $wheels -File)) {
        if ($wheel.Name -notmatch '^([A-Za-z0-9_.]+)-([A-Za-z0-9_.+!]+)-.+\.whl$') { throw "Unexpected wheel filename" }
        $dist = $Matches[1] -replace '_','-'
        $ver = $Matches[2]
        $metadata = Invoke-RestMethod -Uri ("https://pypi.org/pypi/" + $dist + "/" + $ver + "/json") -TimeoutSec 30
        $expected = @($metadata.urls | Where-Object { $_.filename -ceq $wheel.Name })
        $actual = (Get-FileHash -LiteralPath $wheel.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        if ($expected.Count -ne 1 -or $expected[0].digests.sha256 -cne $actual -or $expected[0].yanked -eq $true) { throw "Unverified or yanked wheel: $($wheel.Name)" }
        $manifest += [pscustomobject]@{name=$dist;version=$ver;filename=$wheel.Name;sha256=$actual;bytes=$wheel.Length;source=$expected[0].url}
    }
    if ($manifest.Count -eq 0) { throw "Empty wheelhouse" }
    $manifest | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $out "WHEEL_MANIFEST.json") -Encoding UTF8
    $lock = @($manifest | Sort-Object name | ForEach-Object { "$($_.name)==$($_.version) --hash=sha256:$($_.sha256)" })
    $lock | Set-Content -LiteralPath (Join-Path $out "requirements.lock.txt") -Encoding ASCII
    Run-Python -Arguments @("-m","pip","--isolated","install","--no-index","--find-links",$wheels,"--only-binary=:all:","--require-hashes","-r",(Join-Path $out "requirements.lock.txt"))
    Run-Python -Arguments @("-m","pip","--isolated","check")
    $check = & $python -c "import json,importlib.metadata as m,onnxruntime as ort; import rapidocr; assert m.version('rapidocr')=='3.10.1' and m.version('onnxruntime')=='1.32.0'; assert 'CPUExecutionProvider' in ort.get_available_providers(); print(json.dumps({'rapidocr':m.version('rapidocr'),'onnxruntime':ort.__version__,'providers':ort.get_available_providers(),'status':'IMPORT_PASS','inference':'NOT_RUN'}))"
    if ($LASTEXITCODE -ne 0) { throw "Import check failed" }
    $check | Set-Content -LiteralPath (Join-Path $out "PREFLIGHT.json") -Encoding UTF8
    & $python -m pip --isolated freeze | Set-Content -LiteralPath (Join-Path $out "FREEZE.txt") -Encoding ASCII
    if ($LASTEXITCODE -ne 0) { throw "Freeze failed" }
    Write-Host $check
    Write-Host "DR-09.12A import PASS; model and inference NOT_RUN."
} finally {
    Write-Host "Evidence: $out"
    Start-Process explorer.exe -ArgumentList ('"' + $out + '"')
}
