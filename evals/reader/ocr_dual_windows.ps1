# DR-09.05 experimental WinRT bridge, not used by production.
param(
    [Parameter(Mandatory=$true)][string]$InputPng,
    [Parameter(Mandatory=$true)][ValidateSet("ru-RU","en-US")][string]$LanguageTag,
    [Parameter(Mandatory=$true)][string]$ResultPath
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType=WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.IsGenericMethod -and $_.GetParameters().Count -eq 1 } | Select-Object -First 1
function AwaitResult($operation, $type) {
    $task = $asTask.MakeGenericMethod($type).Invoke($null, @($operation))
    $task.Wait()
    $task.Result
}
function WriteResult($payload) {
    [IO.File]::WriteAllText($ResultPath, ($payload | ConvertTo-Json -Depth 4 -Compress), [Text.Encoding]::UTF8)
}
$language = [Windows.Globalization.Language]::new($LanguageTag)
if (-not [Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($language)) {
    WriteResult @{status='BLOCKED';reason='WINDOWS_OCR_LANGUAGE_UNAVAILABLE';requested_language=$LanguageTag}
    exit 0
}
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($language)
if ($null -eq $engine) {
    WriteResult @{status='BLOCKED';reason='WINDOWS_OCR_LANGUAGE_UNAVAILABLE';requested_language=$LanguageTag}
    exit 0
}
$storage = AwaitResult ([Windows.Storage.StorageFile]::GetFileFromPathAsync($InputPng)) ([Windows.Storage.StorageFile])
$stream = AwaitResult ($storage.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
try {
    $decoder = AwaitResult ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $limit = [Windows.Media.Ocr.OcrEngine]::MaxImageDimension
    if ($decoder.PixelWidth -gt $limit -or $decoder.PixelHeight -gt $limit) {
        WriteResult @{status='BLOCKED';reason='WINDOWS_OCR_DIMENSION_LIMIT';requested_language=$LanguageTag}
        exit 0
    }
    $bitmap = AwaitResult ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    try {
        $result = AwaitResult ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        # Line order is retained; no language-dependent repair or join of alternatives.
        $lines = @($result.Lines | ForEach-Object { $_.Text })
        WriteResult @{status='OK';requested_language=$LanguageTag;actual_language=$engine.RecognizerLanguage.LanguageTag;lines=$lines}
    } finally { $bitmap.Dispose() }
} finally { $stream.Dispose() }
