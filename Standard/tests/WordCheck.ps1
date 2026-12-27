$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$env:TEMP = $env:TMP = Join-Path $root '.runtime'
[void][IO.Directory]::CreateDirectory($env:TEMP)
$out = Join-Path $PSScriptRoot ('Word-' + [guid]::NewGuid().ToString('N').Substring(0,8))
[void][IO.Directory]::CreateDirectory($out)
$files = Get-ChildItem -LiteralPath $PSScriptRoot -File | Where-Object { $_.Extension -in '.svg','.emf' }
if (!$files) { throw 'No SVG or EMF samples in tests.' }
$word = New-Object -ComObject Word.Application
try {
    $word.Visible = $false
    $word.DisplayAlerts = 0
    foreach ($file in $files) {
        $doc = $word.Documents.Add()
        try {
            $shape = $doc.InlineShapes.AddPicture($file.FullName,$false,$true)
            $shape.LockAspectRatio = -1
            $shape.Width = 360
            $base = Join-Path $out $file.Name
            $doc.SaveAs2("$base.docx",16)
            $doc.ExportAsFixedFormat("$base.pdf",17)
            Write-Output "$base.pdf"
            if (Get-Command pdfimages.exe -ErrorAction SilentlyContinue) {
                & pdfimages.exe -list "$base.pdf"
            }
        } finally { $doc.Close(0) }
    }
} finally { $word.Quit(0) }
