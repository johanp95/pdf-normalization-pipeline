#!/usr/bin/env python3
"""
Validation script for quality checks
Ensures text integrity, proper sentence joining, and data consistency
"""

import json
import re
from pathlib import Path
from collections import Counter
import statistics

class DataValidator:
    def __init__(self, normalized_file="output/normalized.json"):
        with open(normalized_file, 'r', encoding='utf-8') as f:
            self.data = json.load(f)
        
        self.issues = []
        self.warnings = []
        self.stats = {}
    
    def check_sentence_completeness(self):
        """Check if sentences are properly formed"""
        print("Checking sentence completeness...")
        
        incomplete_sentences = []
        malformed_sentences = []
        
        for sentence in self.data['sentences']:
            text = sentence['text'].strip()
            
            # Check for sentence endings
            if not re.search(r'[.!?]["\'»]*$', text):
                incomplete_sentences.append({
                    'id': sentence['id'],
                    'page': sentence['page'],
                    'text': text[:50] + '...' if len(text) > 50 else text
                })
            
            # Check for malformed sentences (too short, all caps, etc.)
            if len(text) < 10:
                malformed_sentences.append({
                    'id': sentence['id'],
                    'page': sentence['page'],
                    'text': text
                })
            elif text.isupper() and len(text) > 20:
                self.warnings.append(f"All caps sentence on page {sentence['page']}: {text[:30]}...")
        
        if incomplete_sentences:
            self.issues.append(f"Found {len(incomplete_sentences)} incomplete sentences")
            for s in incomplete_sentences[:3]:  # Show first 3
                print(f"  - Page {s['page']}: '{s['text']}'")
        
        if malformed_sentences:
            self.warnings.append(f"Found {len(malformed_sentences)} possibly malformed sentences")
        
        self.stats['incomplete_sentences'] = len(incomplete_sentences)
        self.stats['malformed_sentences'] = len(malformed_sentences)
        
        return len(incomplete_sentences) == 0
    
    def check_page_sequence(self):
        """Verify page numbers are in sequence"""
        print("Checking page sequence...")
        
        page_numbers = [p['page_number'] for p in self.data['pages']]
        expected = list(range(1, len(page_numbers) + 1))
        
        if page_numbers != expected:
            missing = set(expected) - set(page_numbers)
            duplicate = [p for p in page_numbers if page_numbers.count(p) > 1]
            
            if missing:
                self.issues.append(f"Missing pages: {sorted(missing)}")
            if duplicate:
                self.issues.append(f"Duplicate pages: {sorted(set(duplicate))}")
            
            return False
        
        print(f"  ✓ All {len(page_numbers)} pages in sequence")
        return True
    
    def check_encoding_issues(self):
        """Check for character encoding problems"""
        print("Checking for encoding issues...")
        
        encoding_issues = []
        
        # Common encoding problem patterns
        problem_patterns = [
            (r'â€™', "Smart quote encoding issue"),
            (r'â€œ', "Smart quote encoding issue"),
            (r'â€', "General UTF-8 encoding issue"),
            (r'Ã¢', "Double-encoded UTF-8"),
            (r'ï¿½', "Replacement character"),
            (r'\\x[0-9a-f]{2}', "Hex escape sequence"),
            (r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', "Control characters")
        ]
        
        for page in self.data['pages']:
            text = page['text']
            for pattern, description in problem_patterns:
                if re.search(pattern, text):
                    encoding_issues.append({
                        'page': page['page_number'],
                        'issue': description,
                        'sample': re.search(pattern, text).group()[:20]
                    })
        
        if encoding_issues:
            self.warnings.append(f"Found {len(encoding_issues)} potential encoding issues")
            for issue in encoding_issues[:3]:
                print(f"  - Page {issue['page']}: {issue['issue']}")
        else:
            print("  ✓ No encoding issues detected")
        
        self.stats['encoding_issues'] = len(encoding_issues)
        return len(encoding_issues) == 0
    
    def check_ocr_quality(self):
        """Assess OCR quality for pages that used it"""
        print("Checking OCR quality...")
        
        ocr_pages = [p for p in self.data['pages'] if p['ocr_used']]
        
        if not ocr_pages:
            print("  No pages used OCR")
            return True
        
        ocr_issues = []
        
        for page in ocr_pages:
            text = page['text']
            
            # Check for common OCR problems
            # Excessive special characters
            special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s.,!?;:\'"()-]', text)) / max(len(text), 1)
            if special_char_ratio > 0.1:
                ocr_issues.append({
                    'page': page['page_number'],
                    'issue': 'High special character ratio',
                    'ratio': special_char_ratio
                })
            
            # Check for gibberish patterns
            if re.search(r'[^\s]{20,}', text):  # Very long "words"
                ocr_issues.append({
                    'page': page['page_number'],
                    'issue': 'Possible gibberish (very long words)'
                })
        
        if ocr_issues:
            self.issues.append(f"OCR quality issues on {len(ocr_issues)} pages")
            for issue in ocr_issues[:3]:
                print(f"  - Page {issue['page']}: {issue['issue']}")
        
        self.stats['ocr_issues'] = len(ocr_issues)
        self.stats['ocr_pages'] = len(ocr_pages)
        
        return len(ocr_issues) == 0
    
    def check_joined_sentences(self):
        """Validate that joined sentences make sense"""
        print("Checking joined sentences...")
        
        joined = self.data.get('joined_sentences', [])
        
        if not joined:
            print("  No joined sentences to check")
            return True
        
        issues = []
        
        for item in joined:
            sentence = item['sentence']
            
            # Check if the joined sentence is reasonable
            if len(sentence) < 20:
                issues.append({
                    'pages': item['pages'],
                    'issue': 'Very short joined sentence',
                    'text': sentence
                })
            elif len(sentence) > 500:
                issues.append({
                    'pages': item['pages'],
                    'issue': 'Very long joined sentence',
                    'text': sentence[:100] + '...'
                })
            
            # Check for proper sentence structure
            if not re.search(r'[.!?]$', sentence.strip()):
                issues.append({
                    'pages': item['pages'],
                    'issue': 'Joined sentence does not end properly',
                    'text': sentence[-50:] if len(sentence) > 50 else sentence
                })
        
        if issues:
            self.warnings.append(f"Found {len(issues)} potential issues with joined sentences")
            for issue in issues[:3]:
                print(f"  - Pages {issue['pages']}: {issue['issue']}")
        else:
            print(f"  ✓ All {len(joined)} joined sentences appear valid")
        
        self.stats['joined_sentence_issues'] = len(issues)
        return len(issues) == 0
    
    def calculate_statistics(self):
        """Calculate overall statistics"""
        print("\nCalculating statistics...")
        
        # Page statistics
        page_lengths = [len(p['text']) for p in self.data['pages']]
        
        self.stats.update({
            'total_pages': len(self.data['pages']),
            'total_sentences': len(self.data['sentences']),
            'total_characters': len(self.data['continuous_text']),
            'avg_page_length': statistics.mean(page_lengths) if page_lengths else 0,
            'min_page_length': min(page_lengths) if page_lengths else 0,
            'max_page_length': max(page_lengths) if page_lengths else 0,
            'pages_with_ocr': sum(1 for p in self.data['pages'] if p['ocr_used']),
            'joined_sentences': len(self.data.get('joined_sentences', []))
        })
        
        # Sentence statistics
        if self.data['sentences']:
            sentence_lengths = [s['length'] for s in self.data['sentences']]
            self.stats.update({
                'avg_sentence_length': statistics.mean(sentence_lengths),
                'min_sentence_length': min(sentence_lengths),
                'max_sentence_length': max(sentence_lengths)
            })
        
        return self.stats
    
    def generate_report(self):
        """Generate validation report"""
        print("\n" + "=" * 50)
        print("VALIDATION REPORT")
        print("=" * 50)
        
        # Run all checks
        checks = [
            ("Page Sequence", self.check_page_sequence()),
            ("Sentence Completeness", self.check_sentence_completeness()),
            ("Encoding", self.check_encoding_issues()),
            ("OCR Quality", self.check_ocr_quality()),
            ("Joined Sentences", self.check_joined_sentences())
        ]
        
        # Calculate statistics
        stats = self.calculate_statistics()
        
        # Summary
        print("\n### Check Results ###")
        passed = sum(1 for _, result in checks if result)
        print(f"Passed: {passed}/{len(checks)} checks")
        
        for check_name, result in checks:
            status = "✓ PASS" if result else "✗ FAIL"
            print(f"  {check_name}: {status}")
        
        # Issues and Warnings
        if self.issues:
            print(f"\n### Issues ({len(self.issues)}) ###")
            for issue in self.issues:
                print(f"  - {issue}")
        
        if self.warnings:
            print(f"\n### Warnings ({len(self.warnings)}) ###")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        # Statistics
        print("\n### Statistics ###")
        print(f"  Total Pages: {stats['total_pages']}")
        print(f"  Total Sentences: {stats['total_sentences']}")
        print(f"  Total Characters: {stats['total_characters']:,}")
        print(f"  Pages with OCR: {stats['pages_with_ocr']}")
        print(f"  Joined Sentences: {stats['joined_sentences']}")
        print(f"  Avg Page Length: {stats['avg_page_length']:.0f} chars")
        print(f"  Avg Sentence Length: {stats.get('avg_sentence_length', 0):.0f} chars")
        
        # Save report
        report = {
            'checks': {name: result for name, result in checks},
            'issues': self.issues,
            'warnings': self.warnings,
            'statistics': stats,
            'summary': {
                'passed_checks': passed,
                'total_checks': len(checks),
                'has_issues': len(self.issues) > 0,
                'has_warnings': len(self.warnings) > 0
            }
        }
        
        report_path = Path("output") / "validation_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n✓ Report saved to: {report_path}")
        
        return report

def main():
    """Main validation function"""
    validator = DataValidator()
    report = validator.generate_report()
    
    # Return success if no critical issues
    return len(validator.issues) == 0

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)