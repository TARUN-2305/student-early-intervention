param([string]$In, [string]$Out, [int]$Format)
$p = New-Object -ComObject PowerPoint.Application
$pres = $p.Presentations.Open((Resolve-Path $In).Path, $true, $false, $false)
$pres.SaveAs($Out, $Format)
$pres.Close()
$p.Quit()
