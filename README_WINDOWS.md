# Windows Setup Guide for PDF Normalization Pipeline

## Windows-Specific Requirements

### 1. Python Installation
- Download Python 3.8+ from [python.org](https://www.python.org/downloads/)
- **IMPORTANT**: Check "Add Python to PATH" during installation
- Verify installation:
  ```cmd
  python --version
  ```

### 2. Tesseract OCR Installation (Required for OCR)
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Direct link: https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-v5.3.3.20231005.exe
- **During installation**: Note the installation path (typically `C:\Program Files\Tesseract-OCR`)
- **Add to PATH**:
  1. Open System Properties → Advanced → Environment Variables
  2. Edit System PATH variable
  3. Add: `C:\Program Files\Tesseract-OCR`
  4. Restart Command Prompt

### 3. Poppler Installation (Required for pdf2image)
- Download from: https://github.com/oschwartz10612/poppler-windows/releases/
- Extract to `C:\Program Files\poppler-xx\`
- Add to PATH: `C:\Program Files\poppler-xx\Library\bin`

## Setup Instructions

### Step 1: Create Virtual Environment

**Command Prompt:**
```cmd
# Navigate to project directory
cd path\to\project

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

**PowerShell:**
```powershell
# If you get execution policy error, run as Administrator:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Navigate to project directory
cd path\to\project

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1
```

### Step 2: Install Dependencies

```cmd
# With virtual environment activated
pip install -r requirements_windows.txt
```

### Step 3: Configure Tesseract Path (if not in PATH)

Create a `.env` file in the project root:
```
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
POPPLER_PATH=C:\Program Files\poppler-23.11.0\Library\bin
```

## Running the Pipeline

### Command Prompt:
```cmd
# Activate virtual environment
venv\Scripts\activate

# Test on sample (first 10 pages)
python run_pipeline.py --sample

# Process entire PDF
python run_pipeline.py --full
```

### PowerShell:
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Test on sample
python run_pipeline.py --sample

# Process entire PDF
python run_pipeline.py --full
```

## Common Windows Issues & Solutions

### Issue 1: "tesseract is not recognized"
**Solution:**
- Ensure Tesseract is installed
- Add to PATH or use .env file
- Restart Command Prompt after PATH changes

### Issue 2: "pdf2image.exceptions.PDFInfoNotInstalledError"
**Solution:**
- Install Poppler (see step 3 above)
- Add poppler/bin to PATH
- Restart Command Prompt

### Issue 3: "Permission denied" errors
**Solution:**
- Run Command Prompt as Administrator
- Check file isn't open in another program
- Ensure write permissions on output directory

### Issue 4: Unicode/Encoding errors
**Solution:**
- Use `chcp 65001` in Command Prompt for UTF-8
- Or add to scripts: `sys.stdout.reconfigure(encoding='utf-8')`

## Batch File for Easy Running

Create `run_windows.bat`:
```batch
@echo off
echo Starting PDF Normalization Pipeline...
call venv\Scripts\activate
python run_pipeline.py %*
pause
```

Then double-click `run_windows.bat` or run:
```cmd
run_windows.bat --sample
run_windows.bat --full
```

## PowerShell Script Alternative

Create `run_windows.ps1`:
```powershell
Write-Host "Starting PDF Normalization Pipeline..." -ForegroundColor Green
& ".\venv\Scripts\Activate.ps1"
python run_pipeline.py $args
Read-Host "Press Enter to continue..."
```

Run with:
```powershell
.\run_windows.ps1 -sample
.\run_windows.ps1 -full
```

## Verification Checklist

Run these commands to verify setup:

```cmd
# Check Python
python --version

# Check pip
pip --version

# Check Tesseract
tesseract --version

# Check Python packages (after activating venv)
python -c "import fitz; print('PyMuPDF OK')"
python -c "import pdfplumber; print('pdfplumber OK')"
python -c "import pytesseract; print('pytesseract OK')"
python -c "from pdf2image import convert_from_path; print('pdf2image OK')"
```

## Windows-Specific File Path Notes

The scripts handle Windows paths automatically, but if you need to modify:

**Original (Unix):**
```python
path = "temp/pages/file.json"
```

**Windows-compatible:**
```python
from pathlib import Path
path = Path("temp") / "pages" / "file.json"
# or
import os
path = os.path.join("temp", "pages", "file.json")
```

## Performance Tips for Windows

1. **Disable Windows Defender scanning** for project folder (temporary)
2. **Use SSD** for temp directory if available
3. **Close unnecessary programs** to free RAM
4. **Run from local drive**, not network drive
5. **Disable real-time antivirus** during processing (re-enable after)

## Alternative: Windows Subsystem for Linux (WSL)

If you encounter issues, consider using WSL:

1. Install WSL2: `wsl --install` (in PowerShell as Admin)
2. Install Ubuntu from Microsoft Store
3. Follow Linux instructions within WSL
4. Access files from Windows at `\\wsl$\Ubuntu\home\...`

## Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| `Module not found` | Activate venv: `venv\Scripts\activate` |
| Tesseract not found | Install Tesseract, add to PATH |
| PDF2Image fails | Install Poppler, add to PATH |
| Permission denied | Run as Administrator |
| Encoding errors | Use `chcp 65001` for UTF-8 |
| Slow performance | Disable antivirus temporarily |