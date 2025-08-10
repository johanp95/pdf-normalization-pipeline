#!/usr/bin/env python3
"""
PDF text extraction with OCR fallback - Windows Compatible Version
"""

import os
import sys
import json
import fitz  # PyMuPDF
from pathlib import Path
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import re
from tqdm import tqdm
import io
from dotenv import load_dotenv

# Load environment variables for Windows paths
load_dotenv()

# Configure Tesseract path for Windows if set in .env
if os.getenv('TESSERACT_CMD'):
    pytesseract.pytesseract.tesseract_cmd = os.getenv('TESSERACT_CMD')

# Configure Poppler path for Windows if set in .env
POPPLER_PATH = os.getenv('POPPLER_PATH')

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class PDFExtractor:
    def __init__(self, pdf_path, output_dir="temp/pages"):
        self.pdf_path = Path(pdf_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.doc = fitz.open(str(self.pdf_path))  # Convert Path to string for Windows
        self.total_pages = len(self.doc)
        
    def extract_text_from_page(self, page_num):
        """Extract text from a single page, with OCR fallback"""
        page = self.doc[page_num]
        
        # First try direct text extraction
        text = page.get_text()
        
        # Check if we got meaningful text
        clean_text = text.strip()
        if len(clean_text) < 50:  # Threshold for "no meaningful text"
            print(f"  Page {page_num + 1}: Using OCR (extracted text too short)")
            text = self.ocr_page(page_num)
            ocr_used = True
        else:
            ocr_used = False
            
        return {
            "page_number": page_num + 1,
            "text": text,
            "ocr_used": ocr_used,
            "char_count": len(text),
            "clean_char_count": len(clean_text)
        }
    
    def ocr_page(self, page_num):
        """Perform OCR on a page - Windows compatible"""
        try:
            # Convert page to image
            page = self.doc[page_num]
            
            # Get page as pixmap (image)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x scale for better OCR
            
            # Convert to PIL Image
            img_data = pix.pil_tobytes(format="PNG")
            img = Image.open(io.BytesIO(img_data))
            
            # Perform OCR
            try:
                # Windows-specific: Use configured tesseract path
                text = pytesseract.image_to_string(img, lang='eng')
                return text
            except pytesseract.TesseractNotFoundError:
                print(f"    ERROR: Tesseract not found. Please install from:")
                print(f"    https://github.com/UB-Mannheim/tesseract/wiki")
                return ""
            except Exception as e:
                print(f"    OCR failed for page {page_num + 1}: {e}")
                return ""
                
        except Exception as e:
            print(f"    Error converting page to image: {e}")
            return ""
    
    def detect_page_number(self, text, page_num):
        """Try to detect page number in the text"""
        lines = text.split('\n')
        
        # Check last few lines for page numbers
        last_lines = '\n'.join(lines[-5:]) if len(lines) > 5 else '\n'.join(lines)
        
        # Common page number patterns
        patterns = [
            r'\b(\d{1,3})\s*$',  # Just a number at the end
            r'^\s*(\d{1,3})\s*$',  # Just a number on its own line
            r'[Pp]age\s+(\d{1,3})',  # "Page 123"
            r'[-–—]\s*(\d{1,3})\s*[-–—]',  # - 123 -
        ]
        
        for pattern in patterns:
            match = re.search(pattern, last_lines, re.MULTILINE)
            if match:
                detected_num = int(match.group(1))
                # Sanity check - should be close to actual page number
                if abs(detected_num - (page_num + 1)) <= 5:  # Allow some offset
                    return {
                        "detected": True,
                        "number": detected_num,
                        "pattern": match.group(0),
                        "position": "bottom"
                    }
        
        # Check first few lines too (some books have numbers at top)
        first_lines = '\n'.join(lines[:5]) if len(lines) > 5 else '\n'.join(lines)
        for pattern in patterns:
            match = re.search(pattern, first_lines, re.MULTILINE)
            if match:
                detected_num = int(match.group(1))
                if abs(detected_num - (page_num + 1)) <= 5:
                    return {
                        "detected": True,
                        "number": detected_num,
                        "pattern": match.group(0),
                        "position": "top"
                    }
        
        return {"detected": False}
    
    def detect_sentence_split(self, text):
        """Detect if the page ends with an incomplete sentence"""
        lines = text.strip().split('\n')
        if not lines:
            return {"has_split": False}
        
        # Get the last non-empty line
        last_line = ""
        for line in reversed(lines):
            if line.strip():
                last_line = line.strip()
                break
        
        if not last_line:
            return {"has_split": False}
        
        # Check if it ends with sentence-ending punctuation
        sentence_endings = '.!?"\'")]\n'
        
        # Remove page numbers if detected at the end
        last_line_clean = re.sub(r'\s*\d{1,3}\s*$', '', last_line)
        
        if last_line_clean and last_line_clean[-1] not in sentence_endings:
            # Additional check: does it end with a lowercase letter (likely mid-word)?
            if re.search(r'[a-z]$', last_line_clean):
                return {
                    "has_split": True,
                    "last_text": last_line_clean[-100:],  # Last 100 chars
                    "confidence": "high"
                }
            else:
                return {
                    "has_split": True,
                    "last_text": last_line_clean[-100:],
                    "confidence": "medium"
                }
        
        return {"has_split": False}
    
    def extract_all_pages(self, sample_only=False):
        """Extract text from all pages"""
        results = []
        
        # For testing, optionally process only first 10 pages
        pages_to_process = 10 if sample_only else self.total_pages
        
        print(f"Extracting text from {pages_to_process} pages...")
        
        # Use tqdm for progress bar
        for page_num in tqdm(range(pages_to_process), desc="Processing pages"):
            # Extract text
            page_data = self.extract_text_from_page(page_num)
            
            # Detect page numbers
            page_data["page_number_info"] = self.detect_page_number(
                page_data["text"], page_num
            )
            
            # Detect sentence splits
            page_data["sentence_split_info"] = self.detect_sentence_split(
                page_data["text"]
            )
            
            results.append(page_data)
            
            # Save individual page data - Windows compatible path
            page_file = self.output_dir / f"page_{page_num + 1:03d}.json"
            with open(page_file, 'w', encoding='utf-8') as f:
                json.dump(page_data, f, indent=2, ensure_ascii=False)
        
        # Save summary
        summary = {
            "total_pages": pages_to_process,
            "pages_with_ocr": sum(1 for p in results if p["ocr_used"]),
            "pages_with_page_numbers": sum(1 for p in results if p["page_number_info"]["detected"]),
            "pages_with_sentence_splits": sum(1 for p in results if p["sentence_split_info"]["has_split"]),
            "extraction_complete": True
        }
        
        summary_file = self.output_dir / "extraction_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nExtraction Summary:")
        print(f"  Total pages processed: {summary['total_pages']}")
        print(f"  Pages requiring OCR: {summary['pages_with_ocr']}")
        print(f"  Pages with detected page numbers: {summary['pages_with_page_numbers']}")
        print(f"  Pages with sentence splits: {summary['pages_with_sentence_splits']}")
        
        return results
    
    def close(self):
        """Close the PDF document"""
        self.doc.close()

def main():
    """Main extraction function"""
    # Use Path for Windows compatibility
    pdf_path = Path("input") / "original.pdf"
    
    if not pdf_path.exists():
        print(f"Error: PDF not found at {pdf_path}")
        print(f"Please place the PDF at: {pdf_path}")
        return
    
    extractor = PDFExtractor(pdf_path)
    
    # For initial testing, extract only first 10 pages
    # Change to sample_only=False for full extraction
    sample_only = "--sample" in sys.argv
    
    try:
        results = extractor.extract_all_pages(sample_only=sample_only)
        print(f"\nExtraction complete! Results saved to {Path('temp/pages/')}")
    finally:
        extractor.close()

if __name__ == "__main__":
    main()