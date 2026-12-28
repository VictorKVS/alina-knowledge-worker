# DR-09.06 experimental WinRT geometry bridge, not used by production.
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
        # BoundingRect is only interpreted on unrotated input.
        $angle = $result.TextAngle
        if ($null -eq $angle -or [Math]::Abs([double]$angle) -gt 0.001) {
            WriteResult @{status='BLOCKED';reason='WINDOWS_OCR_ROTATION_UNSUPPORTED';requested_language=$LanguageTag}
            exit 0
        }
        $lines = @(
            foreach ($line in $result.Lines) {
                $words = @($line.Words)
                if ($words.Count -eq 0) { throw 'Empty OCR line geometry' }
                $left = [double]::PositiveInfinity; $top = [double]::PositiveInfinity
                $right = [double]::NegativeInfinity; $bottom = [double]::NegativeInfinity
                foreach ($word in $words) {
                    $r = $word.BoundingRect
                    $left = [Math]::Min($left, [double]$r.X)
                    $top = [Math]::Min($top, [double]$r.Y)
                    $right = [Math]::Max($right, [double]($r.X + $r.Width))
                    $bottom = [Math]::Max($bottom, [double]($r.Y + $r.Height))
                }
                @{text=$line.Text;box=@($left,$top,$right,$bottom)}
            }
        )
        WriteResult @{status='OK';requested_language=$LanguageTag;actual_language=$engine.RecognizerLanguage.LanguageTag;lines=$lines;angle=[double]$angle}
    } finally { $bitmap.Dispose() }
} finally { $stream.Dispose() }
