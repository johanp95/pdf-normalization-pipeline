@echo off
REM ============================================================
REM One-Click Setup and Run Script for Windows
REM This is the FIRST file to run after copying the repository
REM ============================================================

color 0A
cls

echo ============================================================
echo     PDF NORMALIZATION PIPELINE - WINDOWS SETUP
echo ============================================================
echo.
echo This script will:
echo   1. Check Python installation
echo   2. Create virtual environment
echo   3. Install all dependencies
echo   4. Check for Tesseract and Poppler
echo   5. Run setup verification
echo   6. Start the pipeline
echo.
echo ============================================================
pause

REM Check if Python is installed
echo.
echo [STEP 1] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo.
    echo ERROR: Python is not installed or not in PATH!
    echo.
    echo Please install Python first:
    echo   1. Download from: https://www.python.org/downloads/
    echo   2. IMPORTANT: Check "Add Python to PATH" during installation
    echo   3. Restart this script after installation
    echo.
    pause
    exit /b 1
)

python --version
echo Python found successfully!

REM Create virtual environment if it doesn't exist
echo.
echo [STEP 2] Setting up virtual environment...
if not exist "venv" (
    echo Creating new virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully!
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
echo.
echo [STEP 3] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated!

REM Upgrade pip first
echo.
echo [STEP 4] Upgrading pip...
python -m pip install --upgrade pip --quiet

REM Install Python dependencies
echo.
echo [STEP 5] Installing Python dependencies...
echo This may take a few minutes...
pip install -r requirements_windows.txt
if errorlevel 1 (
    echo.
    echo WARNING: Some packages may have failed to install.
    echo Trying alternative installation method...
    pip install PyMuPDF pdfplumber pytesseract pdf2image Pillow tqdm pandas python-dotenv
)

REM Run the setup verification
echo.
echo [STEP 6] Running setup verification...
python setup_windows.py
if errorlevel 1 (
    echo.
    echo ============================================================
    echo IMPORTANT: Additional software needed!
    echo ============================================================
    echo.
    echo Please install the following:
    echo.
    echo 1. TESSERACT OCR (for text extraction from scanned pages):
    echo    Download: https://github.com/UB-Mannheim/tesseract/wiki
    echo    Direct link: https://digi.bib.uni-mannheim.de/tesseract/
    echo    - Run the installer
    echo    - Note the installation path (usually C:\Program Files\Tesseract-OCR)
    echo.
    echo 2. POPPLER (for PDF to image conversion):
    echo    Download: https://github.com/oschwartz10612/poppler-windows/releases/
    echo    - Download the latest Release-xx.zip
    echo    - Extract to C:\Program Files\poppler\
    echo    - Add C:\Program Files\poppler\Library\bin to PATH
    echo.
    echo After installing, run this script again.
    echo.
    choice /C YN /M "Do you want to continue anyway (Y) or exit to install requirements (N)?"
    if errorlevel 2 (
        echo.
        echo Please install the requirements and run this script again.
        pause
        exit /b 1
    )
)

REM Check if PDF exists
echo.
echo [STEP 7] Checking for input PDF...
if not exist "input\original.pdf" (
    echo.
    echo ============================================================
    echo IMPORTANT: No PDF found!
    echo ============================================================
    echo.
    echo Please copy your PDF file to: input\original.pdf
    echo.
    echo The input folder has been created for you.
    if not exist "input" mkdir input
    echo.
    echo After copying your PDF, run this script again or use:
    echo   run_windows.bat --sample  (for first 10 pages)
    echo   run_windows.bat --full    (for entire PDF)
    echo.
    pause
    exit /b 0
)

REM PDF exists, ask user how to proceed
echo.
echo ============================================================
echo SETUP COMPLETE! PDF found at input\original.pdf
echo ============================================================
echo.
echo How would you like to process the PDF?
echo.
echo   1. SAMPLE mode (first 10 pages only - recommended for testing)
echo   2. FULL mode (entire PDF - may take longer)
echo   3. Exit (run manually later)
echo.
choice /C 123 /M "Select an option"

if errorlevel 3 (
    echo.
    echo Setup complete! You can run the pipeline anytime using:
    echo   run_windows.bat --sample  (for first 10 pages)
    echo   run_windows.bat --full    (for entire PDF)
    echo.
    pause
    exit /b 0
)

if errorlevel 2 (
    echo.
    echo Starting FULL pipeline (processing entire PDF)...
    echo.
    python run_pipeline.py --full
    goto :end
)

if errorlevel 1 (
    echo.
    echo Starting SAMPLE pipeline (first 10 pages)...
    echo.
    python run_pipeline.py --sample
    goto :end
)

:end
echo.
echo ============================================================
echo PROCESSING COMPLETE!
echo ============================================================
echo.
echo Check the 'output' folder for results:
echo   - normalized.json       : Structured data
echo   - gutenberg_galaxy.md   : Markdown format
echo   - sentences.csv         : Individual sentences
echo   - citations.json        : Citation index
echo   - validation_report.json: Quality check results
echo.
echo To run again:
echo   run_windows.bat --sample  (for first 10 pages)
echo   run_windows.bat --full    (for entire PDF)
echo.
pause