#!/usr/bin/env python3
"""
Text normalization script
Handles sentence joining, page number extraction, and header/footer removal
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Tuple
import sys

class TextNormalizer:
    def __init__(self, pages_dir="temp/pages", output_dir="output"):
        self.pages_dir = Path(pages_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.pages = []
        self.normalized_data = {
            "book": {
                "title": "The Gutenberg Galaxy: The Making of Typographic Man",
                "author": "Marshall McLuhan",
                "year": 1962,
                "publisher": "University of Toronto Press"
            },
            "pages": [],
            "continuous_text": "",
            "sentences": []
        }
    
    def load_pages(self):
        """Load all extracted page data"""
        page_files = sorted(self.pages_dir.glob("page_*.json"))
        
        for page_file in page_files:
            with open(page_file, 'r', encoding='utf-8') as f:
                page_data = json.load(f)
                self.pages.append(page_data)
        
        print(f"Loaded {len(self.pages)} pages")
        return self.pages
    
    def remove_page_numbers(self, text, page_info):
        """Remove page numbers from text"""
        if page_info.get("detected"):
            pattern = re.escape(page_info["pattern"])
            # Remove the page number pattern
            if page_info["position"] == "bottom":
                # Remove from end
                text = re.sub(pattern + r'\s*$', '', text)
            else:
                # Remove from beginning
                text = re.sub(r'^\s*' + pattern, '', text)
        
        # Also try generic page number removal patterns
        # Remove standalone numbers at the end of text
        text = re.sub(r'\n\s*\d{1,3}\s*$', '', text)
        # Remove page numbers with dashes
        text = re.sub(r'\n\s*[-–—]\s*\d{1,3}\s*[-–—]\s*$', '', text)
        
        return text
    
    def detect_headers_footers(self):
        """Detect repeating headers and footers across pages"""
        # Look for patterns that repeat across multiple pages
        first_lines = []
        last_lines = []
        
        for page in self.pages:
            lines = page["text"].strip().split('\n')
            if lines:
                # Get first non-empty line
                for line in lines:
                    if line.strip():
                        first_lines.append(line.strip())
                        break
                
                # Get last non-empty line (excluding page numbers)
                for line in reversed(lines):
                    clean_line = re.sub(r'\d{1,3}\s*$', '', line).strip()
                    if clean_line:
                        last_lines.append(clean_line)
                        break
        
        # Find common headers/footers (appear in >30% of pages)
        from collections import Counter
        threshold = len(self.pages) * 0.3
        
        header_counter = Counter(first_lines)
        footer_counter = Counter(last_lines)
        
        common_headers = [h for h, count in header_counter.items() if count > threshold]
        common_footers = [f for f, count in footer_counter.items() if count > threshold]
        
        return common_headers, common_footers
    
    def remove_headers_footers(self, text, headers, footers):
        """Remove detected headers and footers from text"""
        lines = text.split('\n')
        
        # Remove headers
        if lines and headers:
            for header in headers:
                if lines[0].strip() == header:
                    lines = lines[1:]
                    break
        
        # Remove footers
        if lines and footers:
            for footer in footers:
                # Check last few lines
                for i in range(min(3, len(lines))):
                    if lines[-(i+1)].strip() == footer:
                        lines = lines[:-(i+1)] + lines[-i:] if i > 0 else lines[:-(i+1)]
                        break
        
        return '\n'.join(lines)
    
    def join_split_sentences(self, page1_text, page2_text, page1_info, page2_info):
        """Join sentences that are split across pages"""
        if not page1_info.get("has_split"):
            return page1_text, page2_text, None
        
        # Clean up page 1 ending
        page1_lines = page1_text.strip().split('\n')
        if not page1_lines:
            return page1_text, page2_text, None
        
        # Get the incomplete sentence at the end of page 1
        last_line_p1 = ""
        for line in reversed(page1_lines):
            if line.strip():
                last_line_p1 = line.strip()
                break
        
        # Get the beginning of page 2
        page2_lines = page2_text.strip().split('\n')
        if not page2_lines:
            return page1_text, page2_text, None
        
        first_line_p2 = ""
        first_line_idx = 0
        for idx, line in enumerate(page2_lines):
            if line.strip():
                first_line_p2 = line.strip()
                first_line_idx = idx
                break
        
        # Find where the sentence ends on page 2
        sentence_end_pattern = r'[.!?]["\'»]*\s'
        match = re.search(sentence_end_pattern, first_line_p2)
        
        if match:
            # Join the sentence
            complete_sentence = last_line_p1 + " " + first_line_p2[:match.end()].strip()
            
            # Update page 1 - replace last line with complete sentence
            for i in range(len(page1_lines) - 1, -1, -1):
                if page1_lines[i].strip():
                    page1_lines[i] = complete_sentence
                    break
            
            # Update page 2 - remove the joined part
            page2_lines[first_line_idx] = first_line_p2[match.end():].strip()
            if not page2_lines[first_line_idx]:
                page2_lines = page2_lines[:first_line_idx] + page2_lines[first_line_idx + 1:]
            
            return '\n'.join(page1_lines), '\n'.join(page2_lines), complete_sentence
        
        # If no clear sentence end found, join the whole first line
        complete_sentence = last_line_p1 + " " + first_line_p2
        
        # Update texts
        for i in range(len(page1_lines) - 1, -1, -1):
            if page1_lines[i].strip():
                page1_lines[i] = complete_sentence
                break
        
        page2_lines = page2_lines[first_line_idx + 1:]
        
        return '\n'.join(page1_lines), '\n'.join(page2_lines), complete_sentence
    
    def normalize_all_pages(self):
        """Main normalization process"""
        print("Starting normalization process...")
        
        # Load pages
        self.load_pages()
        
        # Detect headers and footers
        print("Detecting headers and footers...")
        headers, footers = self.detect_headers_footers()
        print(f"  Found {len(headers)} common headers, {len(footers)} common footers")
        
        # Process each page
        normalized_pages = []
        joined_sentences = []
        
        for i, page in enumerate(self.pages):
            print(f"Processing page {i + 1}/{len(self.pages)}...", end='\r')
            
            # Start with original text
            text = page["text"]
            
            # Remove page numbers
            text = self.remove_page_numbers(text, page["page_number_info"])
            
            # Remove headers and footers
            text = self.remove_headers_footers(text, headers, footers)
            
            # Store for sentence joining
            normalized_pages.append({
                "page_number": page["page_number"],
                "text": text,
                "original_text": page["text"],
                "ocr_used": page["ocr_used"],
                "sentence_split_info": page["sentence_split_info"]
            })
        
        print(f"\nJoining split sentences...")
        
        # Join split sentences
        for i in range(len(normalized_pages) - 1):
            current_page = normalized_pages[i]
            next_page = normalized_pages[i + 1]
            
            if current_page["sentence_split_info"].get("has_split"):
                new_current, new_next, joined = self.join_split_sentences(
                    current_page["text"],
                    next_page["text"],
                    current_page["sentence_split_info"],
                    next_page.get("sentence_split_info", {})
                )
                
                if joined:
                    current_page["text"] = new_current
                    next_page["text"] = new_next
                    joined_sentences.append({
                        "pages": [current_page["page_number"], next_page["page_number"]],
                        "sentence": joined
                    })
        
        print(f"  Joined {len(joined_sentences)} split sentences")
        
        # Build final normalized data
        self.normalized_data["pages"] = normalized_pages
        self.normalized_data["joined_sentences"] = joined_sentences
        
        # Create continuous text
        continuous_text = "\n\n".join([p["text"] for p in normalized_pages])
        self.normalized_data["continuous_text"] = continuous_text
        
        # Extract sentences with page references
        print("Extracting sentences with page references...")
        sentences = self.extract_sentences_with_pages(normalized_pages)
        self.normalized_data["sentences"] = sentences
        
        print(f"  Extracted {len(sentences)} complete sentences")
        
        return self.normalized_data
    
    def extract_sentences_with_pages(self, pages):
        """Extract individual sentences with page number references"""
        sentences = []
        sentence_id = 0
        
        for page in pages:
            # Split into sentences
            # Simple sentence splitter - can be improved with NLTK
            text = page["text"]
            sentence_pattern = r'[.!?]["\'»]*\s+'
            
            parts = re.split(sentence_pattern, text)
            
            for part in parts:
                part = part.strip()
                if len(part) > 10:  # Minimum sentence length
                    sentences.append({
                        "id": sentence_id,
                        "text": part,
                        "page": page["page_number"],
                        "length": len(part)
                    })
                    sentence_id += 1
        
        return sentences
    
    def save_normalized_data(self):
        """Save normalized data to files"""
        # Save full JSON
        json_path = self.output_dir / "normalized.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.normalized_data, f, indent=2, ensure_ascii=False)
        
        # Save continuous text
        text_path = self.output_dir / "continuous_text.txt"
        with open(text_path, 'w', encoding='utf-8') as f:
            f.write(self.normalized_data["continuous_text"])
        
        # Save summary
        summary = {
            "total_pages": len(self.normalized_data["pages"]),
            "total_sentences": len(self.normalized_data["sentences"]),
            "joined_sentences": len(self.normalized_data["joined_sentences"]),
            "total_characters": len(self.normalized_data["continuous_text"]),
            "pages_with_ocr": sum(1 for p in self.normalized_data["pages"] if p["ocr_used"])
        }
        
        summary_path = self.output_dir / "normalization_summary.json"
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nNormalization complete!")
        print(f"  Output saved to: {self.output_dir}")
        print(f"  Total pages: {summary['total_pages']}")
        print(f"  Total sentences: {summary['total_sentences']}")
        print(f"  Joined sentences: {summary['joined_sentences']}")
        
        return summary

def main():
    """Main normalization function"""
    normalizer = TextNormalizer()
    
    # Run normalization
    normalized_data = normalizer.normalize_all_pages()
    
    # Save results
    summary = normalizer.save_normalized_data()
    
    return summary

if __name__ == "__main__":
    main()