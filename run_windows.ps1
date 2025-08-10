# PowerShell script to run the PDF normalization pipeline on Windows

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "PDF Normalization Pipeline for Windows" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-not (Test-Path "venv\Scripts\Activate.ps1")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "Virtual environment created." -ForegroundColor Green
    Write-Host ""
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Check if requirements are installed
$checkInstall = python -c "import fitz" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing required packages..." -ForegroundColor Yellow
    pip install -r requirements_windows.txt
    Write-Host ""
}

# Check for Tesseract
$tesseractPath = Get-Command tesseract -ErrorAction SilentlyContinue
if (-not $tesseractPath) {
    Write-Host "WARNING: Tesseract not found in PATH!" -ForegroundColor Red
    Write-Host "Please install from: https://github.com/UB-Mannheim/tesseract/wiki" -ForegroundColor Yellow
    Write-Host "Or set TESSERACT_CMD in .env file" -ForegroundColor Yellow
    Write-Host ""
}

# Check for Poppler
$popplerCheck = python -c "from pdf2image import convert_from_path" 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "WARNING: pdf2image may not work without Poppler!" -ForegroundColor Red
    Write-Host "Download from: https://github.com/oschwartz10612/poppler-windows/releases/" -ForegroundColor Yellow
    Write-Host ""
}

# Run the pipeline with arguments
if ($args.Count -eq 0) {
    Write-Host "Usage: .\run_windows.ps1 [-sample or -full]" -ForegroundColor Cyan
    Write-Host "  -sample : Process first 10 pages only" -ForegroundColor White
    Write-Host "  -full   : Process entire PDF" -ForegroundColor White
    Write-Host ""
    Write-Host "Running in SAMPLE mode by default..." -ForegroundColor Yellow
    python run_pipeline.py --sample
} else {
    # Convert PowerShell style arguments to Python style
    $pythonArgs = $args -replace '^-', '--'
    python run_pipeline.py $pythonArgs
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Pipeline execution complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Press any key to continue..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")