# Export the generated CVs through Microsoft Word without showing a window.
# Only documents opened by this script are closed.
$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$draftDirectory = Join-Path $env:TEMP 'peibo-academic-cv'
$wordExport = $null
try {
    $wordExport = New-Object -ComObject Word.Application
    $wordExport.Visible = $false
    $wordExport.DisplayAlerts = 0
    foreach ($language in @('EN', 'ZH')) {
        $sourceFile = Join-Path $draftDirectory "Peibo_Sun_CV_$language.docx"
        $targetFile = Join-Path $repoRoot "resources\Peibo_Sun_CV_$language.pdf"
        $cvDocument = $null
        try {
            $cvDocument = $wordExport.Documents.Open($sourceFile, $false, $true)
            $cvDocument.Repaginate()
            $cvDocument.SaveAs2($targetFile, 17)
            Write-Output "$language PDF exported to $targetFile"
        } finally {
            if ($null -ne $cvDocument) {
                $cvDocument.Close(0)
                [void][Runtime.InteropServices.Marshal]::ReleaseComObject($cvDocument)
            }
        }
    }
} finally {
    if ($null -ne $wordExport) {
        $wordExport.Quit()
        [void][Runtime.InteropServices.Marshal]::ReleaseComObject($wordExport)
    }
}
