#!/usr/bin/env python3
"""
Export normalized data to multiple formats
Supports JSON, Markdown, Plain Text, and CSV formats
"""

import json
import csv
from pathlib import Path
import re

class DataExporter:
    def __init__(self, normalized_file="output/normalized.json", output_dir="output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load normalized data
        with open(normalized_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
    
    def export_markdown(self):
        """Export to Markdown format with page markers"""
        md_path = self.output_dir / "gutenberg_galaxy.md"
        
        with open(md_path, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"# {self.data['book']['title']}\n\n")
            f.write(f"**Author:** {self.data['book']['author']}\n")
            f.write(f"**Year:** {self.data['book']['year']}\n")
            f.write(f"**Publisher:** {self.data['book']['publisher']}\n\n")
            f.write("---\n\n")
            
            # Write content with page markers
            for page in self.data['pages']:
                f.write(f"<!-- Page {page['page_number']} -->\n\n")
                
                # Clean up text for markdown
                text = page['text'].strip()
                
                # Add paragraph breaks for better readability
                paragraphs = re.split(r'\n\s*\n', text)
                for para in paragraphs:
                    if para.strip():
                        f.write(f"{para.strip()}\n\n")
                
                f.write("\n---\n\n")
        
        print(f"  Exported Markdown to: {md_path}")
        return md_path
    
    def export_citations_json(self):
        """Export citation index for easy reference"""
        citations_path = self.output_dir / "citations.json"
        
        citations = {
            "book_info": self.data['book'],
            "pages": [],
            "sentences_by_page": {},
            "joined_sentences": self.data.get('joined_sentences', [])
        }
        
        # Create page index
        for page in self.data['pages']:
            page_num = page['page_number']
            citations['pages'].append({
                "page": page_num,
                "char_count": len(page['text']),
                "ocr_used": page['ocr_used']
            })
            
            # Group sentences by page
            citations['sentences_by_page'][str(page_num)] = [
                s for s in self.data['sentences'] if s['page'] == page_num
            ]
        
        with open(citations_path, 'w', encoding='utf-8') as f:
            json.dump(citations, f, indent=2, ensure_ascii=False)
        
        print(f"  Exported citations to: {citations_path}")
        return citations_path
    
    def export_plain_text_with_citations(self):
        """Export plain text with inline citation markers"""
        text_path = self.output_dir / "gutenberg_galaxy_cited.txt"
        
        with open(text_path, 'w', encoding='utf-8') as f:
            # Write header
            f.write(f"{self.data['book']['title']}\n")
            f.write(f"By {self.data['book']['author']}\n")
            f.write("=" * 50 + "\n\n")
            
            # Write text with page markers
            for page in self.data['pages']:
                # Add page marker
                f.write(f"\n[Page {page['page_number']}]\n\n")
                
                # Write page text
                f.write(page['text'].strip())
                f.write("\n\n")
        
        print(f"  Exported cited text to: {text_path}")
        return text_path
    
    def export_csv_sentences(self):
        """Export sentences to CSV for analysis"""
        csv_path = self.output_dir / "sentences.csv"
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['id', 'page', 'text', 'length'])
            writer.writeheader()
            
            for sentence in self.data['sentences']:
                writer.writerow({
                    'id': sentence['id'],
                    'page': sentence['page'],
                    'text': sentence['text'],
                    'length': sentence['length']
                })
        
        print(f"  Exported sentences CSV to: {csv_path}")
        return csv_path
    
    def export_reading_format(self):
        """Export clean reading format without technical markers"""
        reading_path = self.output_dir / "gutenberg_galaxy_reading.txt"
        
        with open(reading_path, 'w', encoding='utf-8') as f:
            # Simple header
            f.write(f"{self.data['book']['title']}\n")
            f.write(f"{self.data['book']['author']}\n")
            f.write("\n" + "=" * 60 + "\n\n")
            
            # Continuous text with subtle page breaks
            for i, page in enumerate(self.data['pages']):
                text = page['text'].strip()
                
                # Add text
                if text:
                    f.write(text)
                    
                    # Add subtle page break (except for last page)
                    if i < len(self.data['pages']) - 1:
                        f.write("\n\n")
        
        print(f"  Exported reading format to: {reading_path}")
        return reading_path
    
    def create_citation_example(self):
        """Create an example showing how to cite from the normalized text"""
        example_path = self.output_dir / "citation_example.md"
        
        with open(example_path, 'w', encoding='utf-8') as f:
            f.write("# Citation Examples\n\n")
            f.write("## How to Cite from the Normalized Text\n\n")
            
            # Get a sample sentence
            if self.data['sentences'] and len(self.data['sentences']) > 10:
                sample = self.data['sentences'][10]
                
                f.write("### Example Citation:\n\n")
                f.write(f"**Quote:** \"{sample['text'][:100]}...\"\n\n")
                f.write(f"**Citation:** McLuhan, Marshall. *The Gutenberg Galaxy*. ")
                f.write(f"University of Toronto Press, 1962. Page {sample['page']}.\n\n")
                
                f.write("### JSON Reference:\n```json\n")
                f.write(json.dumps({
                    "quote": sample['text'][:100] + "...",
                    "page": sample['page'],
                    "sentence_id": sample['id']
                }, indent=2))
                f.write("\n```\n\n")
            
            # Show joined sentence example if available
            if self.data.get('joined_sentences'):
                f.write("### Sentences Spanning Pages:\n\n")
                for joined in self.data['joined_sentences'][:2]:
                    f.write(f"- Pages {joined['pages'][0]}-{joined['pages'][1]}: ")
                    f.write(f"\"{joined['sentence'][:80]}...\"\n")
        
        print(f"  Created citation example: {example_path}")
        return example_path
    
    def export_all(self):
        """Export to all available formats"""
        print("\nExporting to multiple formats...")
        
        results = {
            "markdown": self.export_markdown(),
            "citations": self.export_citations_json(),
            "plain_text_cited": self.export_plain_text_with_citations(),
            "sentences_csv": self.export_csv_sentences(),
            "reading_format": self.export_reading_format(),
            "citation_example": self.create_citation_example()
        }
        
        print("\nAll exports complete!")
        return results

def main():
    """Main export function"""
    exporter = DataExporter()
    results = exporter.export_all()
    
    print("\nExported files:")
    for format_name, path in results.items():
        print(f"  - {format_name}: {path}")

if __name__ == "__main__":
    main()