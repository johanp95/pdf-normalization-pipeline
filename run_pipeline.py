#!/usr/bin/env python3
"""
Master pipeline script for PDF normalization
Run this to process the entire Gutenberg Galaxy PDF
"""

import sys
import os
import argparse
from pathlib import Path

# Add scripts directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'scripts'))

def run_pipeline(sample_only=False, skip_ocr=False):
    """Run the complete normalization pipeline"""
    
    print("=" * 60)
    print("PDF NORMALIZATION PIPELINE")
    print("=" * 60)
    
    # Step 1: Extract text from PDF
    print("\n[1/4] EXTRACTING TEXT FROM PDF...")
    print("-" * 40)
    
    from scripts.extract import PDFExtractor
    
    pdf_path = "input/original.pdf"
    if not os.path.exists(pdf_path):
        print(f"Error: PDF not found at {pdf_path}")
        print("Please place the PDF at: input/original.pdf")
        return False
    
    extractor = PDFExtractor(pdf_path)
    try:
        results = extractor.extract_all_pages(sample_only=sample_only)
    finally:
        extractor.close()
    
    # Step 2: Normalize text
    print("\n[2/4] NORMALIZING TEXT...")
    print("-" * 40)
    
    from scripts.normalize import TextNormalizer
    
    normalizer = TextNormalizer()
    normalized_data = normalizer.normalize_all_pages()
    summary = normalizer.save_normalized_data()
    
    # Step 3: Export to multiple formats
    print("\n[3/4] EXPORTING TO MULTIPLE FORMATS...")
    print("-" * 40)
    
    from scripts.export import DataExporter
    
    exporter = DataExporter()
    export_results = exporter.export_all()
    
    # Step 4: Validate results
    print("\n[4/4] VALIDATING RESULTS...")
    print("-" * 40)
    
    from scripts.validate import DataValidator
    
    validator = DataValidator()
    report = validator.generate_report()
    
    # Final summary
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE!")
    print("=" * 60)
    
    print("\n### Summary ###")
    print(f"Pages Processed: {summary['total_pages']}")
    print(f"Total Sentences: {summary['total_sentences']}")
    print(f"Joined Sentences: {summary['joined_sentences']}")
    print(f"Pages with OCR: {summary['pages_with_ocr']}")
    
    print("\n### Output Files ###")
    output_dir = Path("output")
    for file in sorted(output_dir.glob("*")):
        size = file.stat().st_size
        print(f"  - {file.name}: {size:,} bytes")
    
    print("\n### Next Steps ###")
    if sample_only:
        print("1. Review the sample output in the 'output' directory")
        print("2. If satisfied, run the full pipeline with:")
        print("   python run_pipeline.py --full")
    else:
        print("1. Review the output files in the 'output' directory")
        print("2. Check validation_report.json for any issues")
        print("3. Use the normalized data for your NLP/citation needs")
    
    if summary['pages_with_ocr'] > 0:
        print(f"\nNote: {summary['pages_with_ocr']} pages required OCR.")
        print("To improve OCR quality, install tesseract:")
        print("  brew install tesseract  # macOS")
        print("  sudo apt-get install tesseract-ocr  # Linux")
    
    return True

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="PDF Normalization Pipeline for Gutenberg Galaxy"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Process only first 10 pages (for testing)"
    )
    parser.add_argument(
        "--full",
        action="store_true",
        help="Process the entire PDF (all 299 pages)"
    )
    parser.add_argument(
        "--skip-ocr",
        action="store_true",
        help="Skip OCR for pages without extractable text"
    )
    
    args = parser.parse_args()
    
    # Determine mode
    if args.full:
        sample_only = False
        print("Running FULL pipeline (all pages)...")
    else:
        sample_only = True
        print("Running SAMPLE pipeline (first 10 pages)...")
        print("Use --full flag to process entire PDF")
    
    # Run pipeline
    success = run_pipeline(sample_only=sample_only, skip_ocr=args.skip_ocr)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())