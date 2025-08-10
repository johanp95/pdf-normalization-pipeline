#!/usr/bin/env python3
"""
Detailed PDF structure analysis for the Gutenberg Galaxy
"""

import fitz  # PyMuPDF
import pdfplumber
import re
from collections import Counter

def analyze_pdf_structure(pdf_path):
    """Analyze the structure and challenges of the PDF"""
    
    print("=== PDF STRUCTURE ANALYSIS ===\n")
    
    # Open with PyMuPDF for basic analysis
    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    print(f"Total pages: {total_pages}")
    print(f"PDF metadata: {doc.metadata}\n")
    
    # Analyze text extraction quality and patterns
    page_number_patterns = []
    sentence_splits = []
    text_samples = []
    
    print("=== SAMPLING PAGES FOR PATTERNS ===\n")
    
    # Sample pages at different points
    sample_pages = [0, 1, 2, 10, 50, 100, 150, 200, total_pages-1] if total_pages > 200 else range(min(10, total_pages))
    
    for page_num in sample_pages:
        if page_num >= total_pages:
            continue
            
        page = doc[page_num]
        text = page.get_text()
        
        print(f"Page {page_num + 1}:")
        
        # Check for page numbers
        lines = text.split('\n')
        
        # Look for page numbers (usually at bottom)
        if lines:
            last_lines = ' '.join(lines[-3:])
            # Common page number patterns
            page_num_match = re.search(r'\b(\d{1,3})\b\s*$', last_lines)
            if page_num_match:
                page_number_patterns.append(page_num_match.group())
                print(f"  - Found page number pattern: '{page_num_match.group().strip()}'")
        
        # Check for sentence splits (sentences ending without period, continuing on next page)
        if lines:
            last_line = lines[-1] if lines[-1].strip() else (lines[-2] if len(lines) > 1 else "")
            if last_line and not last_line.strip().endswith(('.', '!', '?', '"', ')', ']')):
                if re.search(r'[a-z]\s*$', last_line.strip()):  # Ends with lowercase letter
                    sentence_splits.append((page_num + 1, last_line.strip()[-50:]))
                    print(f"  - Potential sentence split at end: '...{last_line.strip()[-50:]}'")
        
        # Store text sample
        text_samples.append({
            'page': page_num + 1,
            'text_length': len(text),
            'is_text_extractable': len(text.strip()) > 100,
            'first_100': text[:100].replace('\n', ' '),
            'last_100': text[-100:].replace('\n', ' ')
        })
    
    doc.close()
    
    # Now analyze with pdfplumber for layout information
    print("\n=== LAYOUT ANALYSIS WITH PDFPLUMBER ===\n")
    
    with pdfplumber.open(pdf_path) as pdf:
        # Sample a few pages for layout
        for i in [0, 1, 10, 50]:
            if i >= len(pdf.pages):
                continue
                
            page = pdf.pages[i]
            print(f"Page {i + 1} layout:")
            
            # Check if page has extractable text
            text = page.extract_text()
            if text:
                print(f"  - Text extractable: Yes ({len(text)} chars)")
                
                # Check for tables
                tables = page.extract_tables()
                if tables:
                    print(f"  - Tables found: {len(tables)}")
                
                # Get bounding boxes to understand layout
                chars = page.chars[:10] if hasattr(page, 'chars') else []
                if chars:
                    print(f"  - Sample character positions available for layout analysis")
            else:
                print(f"  - Text extractable: No (may need OCR)")
    
    print("\n=== ANALYSIS SUMMARY ===\n")
    
    # Summarize findings
    print(f"1. Text Extraction:")
    extractable = sum(1 for s in text_samples if s['is_text_extractable'])
    print(f"   - {extractable}/{len(text_samples)} sampled pages have extractable text")
    
    if not all(s['is_text_extractable'] for s in text_samples):
        print(f"   - Some pages may be scanned images requiring OCR")
    
    print(f"\n2. Page Numbers:")
    if page_number_patterns:
        print(f"   - Found {len(page_number_patterns)} page number patterns")
        print(f"   - Sample patterns: {page_number_patterns[:3]}")
    else:
        print(f"   - No clear page number patterns found (may need OCR or different extraction)")
    
    print(f"\n3. Sentence Splits:")
    if sentence_splits:
        print(f"   - Found {len(sentence_splits)} potential sentence splits across pages")
        print(f"   - Sample splits:")
        for page, text in sentence_splits[:3]:
            print(f"     Page {page}: '...{text}'")
    
    print(f"\n4. Challenges Identified:")
    challenges = []
    
    if sentence_splits:
        challenges.append("- Sentences split across page boundaries")
    if page_number_patterns or not page_number_patterns:
        challenges.append("- Page numbers embedded in text that need extraction to metadata")
    if not all(s['is_text_extractable'] for s in text_samples):
        challenges.append("- Some pages may require OCR")
    challenges.append("- Need to preserve citation metadata (page numbers)")
    challenges.append("- Need to handle headers/footers")
    challenges.append("- May have multi-column layout")
    
    for challenge in challenges:
        print(f"   {challenge}")
    
    return {
        'total_pages': total_pages,
        'text_extractable': extractable == len(text_samples),
        'has_sentence_splits': len(sentence_splits) > 0,
        'has_page_numbers': len(page_number_patterns) > 0
    }

if __name__ == "__main__":
    pdf_path = "mcluhan-marshall_the-gutenberg-galaxy-the-making-of-typographic-man.pdf"
    results = analyze_pdf_structure(pdf_path)