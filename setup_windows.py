#!/usr/bin/env python3
"""
Windows setup verification script
Checks all dependencies and configurations for Windows
"""

import sys
import os
import subprocess
from pathlib import Path

def check_python():
    """Check Python version"""
    print("Checking Python...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro} installed")
        return True
    else:
        print(f"  ✗ Python 3.8+ required (found {version.major}.{version.minor})")
        return False

def check_tesseract():
    """Check Tesseract OCR installation"""
    print("\nChecking Tesseract OCR...")
    
    # Check in PATH
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✓ Tesseract found in PATH")
            print(f"    Version: {result.stdout.split()[1] if result.stdout else 'unknown'}")
            return True
    except FileNotFoundError:
        pass
    
    # Check common Windows installation paths
    common_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe"
    ]
    
    for path in common_paths:
        if Path(path).exists():
            print(f"  ✓ Tesseract found at: {path}")
            print(f"    Add to .env file: TESSERACT_CMD={path}")
            return True
    
    print("  ✗ Tesseract not found!")
    print("    Install from: https://github.com/UB-Mannheim/tesseract/wiki")
    return False

def check_poppler():
    """Check Poppler installation"""
    print("\nChecking Poppler (for pdf2image)...")
    
    # Check if pdfinfo is in PATH
    try:
        result = subprocess.run(['pdfinfo', '-v'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print(f"  ✓ Poppler found in PATH")
            return True
    except FileNotFoundError:
        pass
    
    # Check common Windows installation paths
    common_paths = [
        r"C:\Program Files\poppler-23.11.0\Library\bin",
        r"C:\Program Files\poppler\Library\bin",
        r"C:\poppler\Library\bin",
        r"C:\tools\poppler\Library\bin"
    ]
    
    for path in common_paths:
        if Path(path).exists() and (Path(path) / "pdfinfo.exe").exists():
            print(f"  ✓ Poppler found at: {path}")
            print(f"    Add to .env file: POPPLER_PATH={path}")
            return True
    
    print("  ✗ Poppler not found!")
    print("    Download from: https://github.com/oschwartz10612/poppler-windows/releases/")
    return False

def check_python_packages():
    """Check required Python packages"""
    print("\nChecking Python packages...")
    
    required_packages = [
        'fitz',  # PyMuPDF
        'pdfplumber',
        'pytesseract',
        'pdf2image',
        'PIL',  # Pillow
        'tqdm',
        'pandas'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {package} installed")
        except ImportError:
            print(f"  ✗ {package} not installed")
            missing.append(package)
    
    if missing:
        print(f"\nTo install missing packages:")
        print(f"  pip install -r requirements_windows.txt")
        return False
    
    return True

def check_directories():
    """Check and create required directories"""
    print("\nChecking project directories...")
    
    dirs = ['input', 'output', 'temp', 'temp/pages', 'scripts']
    for dir_name in dirs:
        dir_path = Path(dir_name)
        if not dir_path.exists():
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"  ✓ Created: {dir_name}/")
        else:
            print(f"  ✓ Exists: {dir_name}/")
    
    return True

def create_env_file():
    """Create .env file if it doesn't exist"""
    print("\nChecking .env configuration...")
    
    if not Path('.env').exists():
        print("  Creating .env file...")
        
        # Try to find Tesseract
        tesseract_path = ""
        for path in [r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"]:
            if Path(path).exists():
                tesseract_path = path
                break
        
        # Try to find Poppler
        poppler_path = ""
        for path in [r"C:\Program Files\poppler-23.11.0\Library\bin",
                    r"C:\Program Files\poppler\Library\bin"]:
            if Path(path).exists():
                poppler_path = path
                break
        
        with open('.env', 'w') as f:
            f.write("# Windows paths configuration\n")
            if tesseract_path:
                f.write(f"TESSERACT_CMD={tesseract_path}\n")
            else:
                f.write("# TESSERACT_CMD=C:\\Program Files\\Tesseract-OCR\\tesseract.exe\n")
            
            if poppler_path:
                f.write(f"POPPLER_PATH={poppler_path}\n")
            else:
                f.write("# POPPLER_PATH=C:\\Program Files\\poppler-23.11.0\\Library\\bin\n")
        
        print("  ✓ Created .env file")
        print("    Please review and update paths if needed")
    else:
        print("  ✓ .env file exists")
    
    return True

def main():
    """Run all checks"""
    print("=" * 60)
    print("Windows Setup Verification for PDF Normalization Pipeline")
    print("=" * 60)
    
    checks = [
        ("Python", check_python()),
        ("Tesseract", check_tesseract()),
        ("Poppler", check_poppler()),
        ("Directories", check_directories()),
        (".env file", create_env_file()),
        ("Python packages", check_python_packages()),
    ]
    
    print("\n" + "=" * 60)
    print("Setup Summary:")
    print("=" * 60)
    
    all_passed = True
    for name, passed in checks:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n✓ All checks passed! You're ready to run the pipeline.")
        print("\nNext steps:")
        print("  1. Place your PDF at: input\\original.pdf")
        print("  2. Run: python run_pipeline.py --sample")
        print("     Or double-click: run_windows.bat")
    else:
        print("\n✗ Some checks failed. Please install missing components.")
        print("\nInstallation guides:")
        print("  - Tesseract: https://github.com/UB-Mannheim/tesseract/wiki")
        print("  - Poppler: https://github.com/oschwartz10612/poppler-windows/releases/")
        print("  - Python packages: pip install -r requirements_windows.txt")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())