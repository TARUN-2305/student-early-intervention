param([string]$In, [string]$Out)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$doc = $w.Documents.Open((Resolve-Path $In).Path, $false, $true)
$doc.ExportAsFixedFormat($Out, 17)
$doc.Close($false)
$w.Quit()
