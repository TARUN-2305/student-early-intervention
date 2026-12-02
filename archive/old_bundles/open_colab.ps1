# Interactive Launcher for OULAD Experiments on Google Colab

$Host.UI.RawUI.WindowTitle = "OULAD Colab Experiment Launcher"

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "  OULAD EARLY-WARNING EXPERIMENTS: GOOGLE COLAB LAUNCHER" -ForegroundColor Cyan
Write-Host "  RVCE-Boston Centre of Excellence in AI Research and Business Solutions" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$BundleZip = Join-Path $PSScriptRoot "oulad_experiments_colab.zip"
$BundleNotebook = Join-Path $PSScriptRoot "colab\oulad_experiments\colab_experiment.ipynb"
$ColabUrl = "https://colab.research.google.com/"

# 1. Check Bundle Existence
if (-not (Test-Path $BundleZip)) {
    Write-Host "[WARNING] oulad_experiments_colab.zip was not found in the root directory!" -ForegroundColor Yellow
    Write-Host "Please build the package bundle first." -ForegroundColor Yellow
} else {
    $ZipSize = (Get-Item $BundleZip).Length / 1MB
    Write-Host "[OK] Found Experiment Bundle: oulad_experiments_colab.zip ($([math]::Round($ZipSize, 2)) MB)" -ForegroundColor Green
}

if (-not (Test-Path $BundleNotebook)) {
    Write-Host "[WARNING] Master notebook not found at $BundleNotebook!" -ForegroundColor Yellow
} else {
    Write-Host "[OK] Found Master Notebook: colab_experiment.ipynb" -ForegroundColor Green
}

Write-Host ""
Write-Host "Next Steps to run on Google Colab:" -ForegroundColor White
Write-Host "  1. In the opened browser window, click 'Upload' and select:" -ForegroundColor Gray
Write-Host "     -> colab\oulad_experiments\colab_experiment.ipynb" -ForegroundColor Yellow
Write-Host "  2. Change Runtime to 'T4 GPU' (Runtime -> Change runtime type -> T4 GPU)." -ForegroundColor Gray
Write-Host "  3. In Colab's file explorer on the left, upload:" -ForegroundColor Gray
Write-Host "     -> oulad_experiments_colab.zip" -ForegroundColor Yellow
Write-Host "  4. Run the notebook cells sequentially or execute desired shards!" -ForegroundColor Gray
Write-Host ""

# 2. Open Explorer and Browser
Write-Host "Launching Google Colab in your default browser..." -ForegroundColor Cyan
Start-Process $ColabUrl

Write-Host "Opening local experiment folder in Explorer..." -ForegroundColor Cyan
Start-Process explorer.exe -ArgumentList "/select,`"$BundleNotebook`""

Write-Host ""
Write-Host "Launcher finished. Ready to run experiments on Colab." -ForegroundColor Green
