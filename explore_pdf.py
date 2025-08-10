#!/usr/bin/env python3
"""
Initial PDF exploration script to understand the structure of the Gutenberg Galaxy PDF
"""

import sys
import os

# Check what PDF libraries are available
pdf_libs = []
try:
    import PyPDF2
    pdf_libs.append("PyPDF2")
except ImportError:
    pass

try:
    import pdfplumber
    pdf_libs.append("pdfplumber")
except ImportError:
    pass

try:
    import fitz  # PyMuPDF
    pdf_libs.append("PyMuPDF")
except ImportError:
    pass

try:
    import pytesseract
    pdf_libs.append("pytesseract")
except ImportError:
    pass

try:
    from pdf2image import convert_from_path
    pdf_libs.append("pdf2image")
except ImportError:
    pass

print("Available PDF libraries:", pdf_libs if pdf_libs else "None")
print("\nRecommended libraries to install:")
print("- PyMuPDF (fitz): PDF manipulation and text extraction")
print("- pdfplumber: Advanced PDF parsing with layout preservation")
print("- pytesseract: OCR for scanned pages")
print("- pdf2image: Convert PDF pages to images for OCR")
print("- Pillow: Image processing")

# If we have any PDF library, try to get basic info
if "PyMuPDF" in pdf_libs:
    import fitz
    pdf_path = "mcluhan-marshall_the-gutenberg-galaxy-the-making-of-typographic-man.pdf"
    
    if os.path.exists(pdf_path):
        doc = fitz.open(pdf_path)
        print(f"\n=== PDF Basic Info ===")
        print(f"Total pages: {len(doc)}")
        print(f"Metadata: {doc.metadata}")
        
        # Sample first few pages to understand structure
        print(f"\n=== Sample Page Analysis (First 3 pages) ===")
        for i in range(min(3, len(doc))):
            page = doc[i]
            text = page.get_text()
            print(f"\nPage {i+1}:")
            print(f"  Text length: {len(text)} characters")
            print(f"  First 200 chars: {text[:200].replace(chr(10), ' ')}")
            print(f"  Last 200 chars: {text[-200:].replace(chr(10), ' ')}")
        
        doc.close()