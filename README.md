# PDF Normalization Pipeline for "The Gutenberg Galaxy"

A comprehensive Python pipeline for normalizing PDF books for full-text ingestion and academic citation, specifically designed for Marshall McLuhan's "The Gutenberg Galaxy".

## Features

- **Hybrid Text Extraction**: PyMuPDF with OCR fallback for scanned pages
- **Sentence Reconstruction**: Automatically joins sentences split across pages
- **Page Number Extraction**: Moves page numbers from text to metadata
- **Header/Footer Removal**: Detects and removes repeating elements
- **Multiple Export Formats**: JSON, Markdown, CSV, and plain text
- **Citation Support**: Preserves page boundaries for accurate academic citations
- **Quality Validation**: Comprehensive checks for data integrity

## Quick Start

### 1. Setup Environment

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Place Your PDF

Copy your PDF to the input directory:
```bash
cp your-pdf.pdf input/original.pdf
```

### 3. Run Pipeline

**Test on first 10 pages:**
```bash
python run_pipeline.py --sample
```

**Process entire PDF:**
```bash
python run_pipeline.py --full
```

## Pipeline Components

### 1. `scripts/extract.py`
- Extracts text from each PDF page
- Falls back to OCR for scanned pages
- Detects page numbers and sentence splits
- Outputs: Individual page JSON files in `temp/pages/`

### 2. `scripts/normalize.py`
- Joins sentences split across pages
- Removes page numbers from text body
- Removes headers and footers
- Creates continuous text and sentence index
- Outputs: `output/normalized.json`

### 3. `scripts/export.py`
- Generates multiple output formats:
  - **normalized.json**: Complete structured data
  - **gutenberg_galaxy.md**: Markdown with page markers
  - **gutenberg_galaxy_cited.txt**: Plain text with citation markers
  - **sentences.csv**: Individual sentences for analysis
  - **citations.json**: Citation index
  - **citation_example.md**: How to cite examples

### 4. `scripts/validate.py`
- Checks page sequence integrity
- Validates sentence completeness
- Detects encoding issues
- Assesses OCR quality
- Outputs: `output/validation_report.json`

## Output Files

All outputs are saved to the `output/` directory:

| File | Description |
|------|-------------|
| `normalized.json` | Complete normalized data with all metadata |
| `continuous_text.txt` | Clean continuous text |
| `gutenberg_galaxy.md` | Formatted Markdown version |
| `gutenberg_galaxy_cited.txt` | Text with page markers for citation |
| `sentences.csv` | All sentences with page references |
| `citations.json` | Citation index and metadata |
| `validation_report.json` | Quality check results |

## Citation Format

The normalized data preserves page boundaries for accurate citation:

```json
{
  "quote": "The Gutenberg Galaxy develops...",
  "page": 42,
  "sentence_id": 156
}
```

**Academic Citation Example:**
> McLuhan, Marshall. *The Gutenberg Galaxy*. University of Toronto Press, 1962. Page 42.

## OCR Support

For pages without extractable text, the pipeline uses OCR. To improve OCR quality:

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## Project Structure

```
.
├── input/              # Source PDF
│   └── original.pdf
├── output/             # All output files
├── temp/               # Temporary processing files
│   ├── pages/         # Individual page extracts
│   └── ocr/           # OCR outputs
├── scripts/            # Pipeline components
│   ├── extract.py     # Text extraction
│   ├── normalize.py   # Text normalization
│   ├── export.py      # Format conversion
│   └── validate.py    # Quality checks
├── run_pipeline.py     # Master pipeline script
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Troubleshooting

### OCR Not Working
- Install tesseract (see OCR Support section)
- Check PATH includes tesseract binary
- Use `--skip-ocr` flag to skip OCR pages

### Memory Issues with Large PDFs
- Process in batches using `--sample` first
- Increase Python memory limit if needed
- Consider processing on a machine with more RAM

### Encoding Issues
- Ensure UTF-8 encoding throughout
- Check validation report for specific issues
- May need manual correction for some special characters

## Advanced Usage

### Custom Processing

Modify individual scripts for specific needs:

```python
# Custom page range
extractor = PDFExtractor("input/original.pdf")
results = extractor.extract_pages(start=50, end=100)

# Custom sentence joining rules
normalizer = TextNormalizer()
normalizer.sentence_end_pattern = r'[.!?]["\'»]*\s'
```

### Batch Processing

Process multiple PDFs:

```bash
for pdf in *.pdf; do
    cp "$pdf" input/original.pdf
    python run_pipeline.py --full
    mv output "output_${pdf%.pdf}"
done
```

## Performance

- **Sample (10 pages)**: ~30 seconds
- **Full book (299 pages)**: ~10-15 minutes
- **With OCR**: Add ~2-5 seconds per page

## License

This pipeline is provided as-is for academic and research purposes.

## Contributing

Improvements welcome! Key areas:
- Better OCR preprocessing
- Improved sentence boundary detection
- Support for multi-column layouts
- Additional export formats