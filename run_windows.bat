@echo off
REM Windows batch file to run the PDF normalization pipeline

echo ============================================================
echo PDF Normalization Pipeline for Windows
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    echo Virtual environment created.
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if requirements are installed
python -c "import fitz" 2>nul
if errorlevel 1 (
    echo Installing required packages...
    pip install -r requirements_windows.txt
    echo.
)

REM Check for Tesseract
where tesseract >nul 2>nul
if errorlevel 1 (
    echo WARNING: Tesseract not found in PATH!
    echo Please install from: https://github.com/UB-Mannheim/tesseract/wiki
    echo Or set TESSERACT_CMD in .env file
    echo.
)

REM Run the pipeline with arguments
if "%1"=="" (
    echo Usage: run_windows.bat [--sample or --full]
    echo   --sample : Process first 10 pages only
    echo   --full   : Process entire PDF
    echo.
    echo Running in SAMPLE mode by default...
    python run_pipeline.py --sample
) else (
    python run_pipeline.py %*
)

echo.
echo ============================================================
echo Pipeline execution complete!
echo ============================================================
pause