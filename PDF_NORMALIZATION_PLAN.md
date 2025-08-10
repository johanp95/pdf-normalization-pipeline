# PDF Normalization Plan for "The Gutenberg Galaxy"

## Overview
Normalize Marshall McLuhan's "The Gutenberg Galaxy" PDF (299 pages) for full-text ingestion and accurate citation support.

## Key Challenges Identified
1. **Mixed text extraction**: Most pages have extractable text, but some require OCR
2. **Sentence splits**: Sentences break across page boundaries
3. **Page numbers**: Embedded in text, need extraction to metadata
4. **Headers/footers**: Need removal from main text
5. **Layout complexity**: Potential multi-column layout
6. **Citation requirements**: Must preserve page numbers for academic citation

## Technical Stack

### Required Python Libraries
```bash
# Core PDF processing
PyMuPDF (fitz)      # PDF manipulation and text extraction
pdfplumber          # Advanced layout analysis
pypdf2              # Alternative PDF operations

# OCR capabilities
pytesseract         # OCR engine wrapper
pdf2image           # Convert PDF pages to images
Pillow              # Image processing

# Text processing
nltk                # Natural language processing
spacy               # Advanced NLP (optional)
regex               # Advanced pattern matching

# Data handling
pandas              # Data structuring
json                # Metadata storage
```

## Normalization Pipeline

### Phase 1: PDF Analysis & Extraction
1. **Page-by-page extraction**
   - Extract text using PyMuPDF
   - Fall back to OCR for pages without extractable text
   - Preserve page boundaries and numbers

2. **Layout detection**
   - Identify headers/footers patterns
   - Detect page numbers (typically at bottom)
   - Identify column layouts
   - Mark potential sentence splits

### Phase 2: Text Processing
1. **Page number extraction**
   - Regex patterns to identify page numbers
   - Remove from text body
   - Store in metadata structure

2. **Sentence reconstruction**
   - Detect incomplete sentences at page ends
   - Merge with beginning of next page
   - Maintain mapping to original pages

3. **Header/footer removal**
   - Identify repeating patterns
   - Remove while preserving chapter titles

### Phase 3: Structure Creation
1. **Metadata schema**
   ```json
   {
     "book": {
       "title": "The Gutenberg Galaxy",
       "author": "Marshall McLuhan",
       "year": 1962,
       "publisher": "University of Toronto Press"
     },
     "pages": [
       {
         "page_number": 1,
         "text": "normalized text content",
         "original_text": "raw extracted text",
         "ocr_used": false,
         "sentences": [
           {
             "text": "complete sentence",
             "start_page": 1,
             "end_page": 1,
             "spans_pages": false
           }
         ]
       }
     ]
   }
   ```

2. **Output formats**
   - JSON: Full structured data with metadata
   - Markdown: Human-readable with page markers
   - Plain text: Continuous text with citation markers
   - SQLite: Searchable database format

### Phase 4: Quality Assurance
1. **Validation checks**
   - Sentence completeness
   - Page number sequence
   - Character encoding consistency
   - OCR confidence scores

2. **Manual review points**
   - First/last sentences of each page
   - OCR'd pages
   - Complex layouts (tables, figures)

## Implementation Steps

### Step 1: Setup Environment
```python
# Create project structure
project/
├── venv/                   # Virtual environment
├── input/
│   └── original.pdf       # Source PDF
├── output/
│   ├── normalized.json    # Main output
│   ├── normalized.md      # Markdown version
│   └── citations.json     # Citation index
├── temp/                  # Working directory
│   ├── pages/            # Individual page extracts
│   └── ocr/              # OCR outputs
└── scripts/
    ├── extract.py        # Text extraction
    ├── normalize.py      # Text normalization
    ├── validate.py       # Quality checks
    └── export.py         # Format conversion
```

### Step 2: Core Processing Script Structure
```python
# Main pipeline
1. extract.py
   - Load PDF
   - Extract text per page
   - Apply OCR where needed
   - Save raw extracts

2. normalize.py
   - Load raw extracts
   - Remove page numbers
   - Join split sentences
   - Remove headers/footers
   - Create structured output

3. validate.py
   - Check sentence integrity
   - Verify page sequence
   - Flag potential issues

4. export.py
   - Generate multiple formats
   - Create citation index
   - Build searchable database
```

### Step 3: Special Handling

#### OCR Configuration
- Use Tesseract with English language model
- Apply preprocessing: deskew, denoise, contrast enhancement
- Set confidence threshold (e.g., 80%)
- Manual review for low-confidence pages

#### Sentence Joining Algorithm
```python
def join_sentences(page1_text, page2_text):
    # Check if page1 ends mid-sentence
    if not ends_with_punctuation(page1_text):
        # Find first sentence end on page2
        first_sentence_end = find_first_sentence_end(page2_text)
        # Join and create complete sentence
        complete = page1_text + " " + page2_text[:first_sentence_end]
        # Update both pages
        return complete, page2_text[first_sentence_end:]
```

#### Citation Preservation
```python
citation_format = {
    "quote": "actual text quote",
    "page": 42,
    "location": {
        "start": {"page": 42, "char": 150},
        "end": {"page": 42, "char": 250}
    }
}
```

## Expected Outcomes

1. **Clean, continuous text** suitable for NLP processing
2. **Preserved page boundaries** for accurate citation
3. **Structured metadata** for search and retrieval
4. **Multiple output formats** for different use cases
5. **Quality metrics** and validation report

## Timeline Estimate

- **Setup & Testing**: 2-3 hours
- **Core Implementation**: 4-6 hours
- **Validation & Refinement**: 2-3 hours
- **Total**: 8-12 hours for complete pipeline

## Next Steps

1. Set up the project structure
2. Implement basic extraction script
3. Test on sample pages (1-10)
4. Refine based on results
5. Process full document
6. Validate and export

## Potential Issues & Mitigations

| Issue | Mitigation |
|-------|------------|
| Poor OCR quality | Manual review, alternative OCR engines |
| Complex layouts | Custom extraction rules per section |
| Missing page numbers | Infer from sequence, manual annotation |
| Encoding issues | UTF-8 normalization, character mapping |
| Large file size | Process in chunks, streaming approach |