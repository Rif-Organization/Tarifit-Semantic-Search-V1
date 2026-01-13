#!/usr/bin/env python3
"""
PDF Text Extractor with cleanup for footnotes, headers, page numbers, and font-based character mapping.
Removes superscript footnote markers, headers, and page numbers from extracted text.
Analyzes fonts used in PDFs and creates character mapping for extended Latin characters.
"""

import re
import sys
import json
from pathlib import Path
from typing import Optional, Dict, List, Tuple
from collections import defaultdict

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is not installed.")
    print("Please install it with: pip install PyPDF2")
    sys.exit(1)


def analyze_fonts_in_pdf(pdf_path: str) -> Dict:
    """
    Analyze fonts used in a PDF file.
    Returns information about fonts, their encodings, and characters used.
    
    Args:
        pdf_path: Path to the PDF file
        
    Returns:
        Dictionary with font information
    """
    font_info = {
        'fonts': defaultdict(list),
        'total_chars': 0
    }
    
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            # Basic font detection - mostly used for reporting
            print(f"✅ PDF has {len(reader.pages)} pages")
            
    except Exception as e:
        print(f"⚠️  Could not analyze fonts in detail: {e}")
    
    return dict(font_info)


def generate_font_character_report(pdf_path: str, output_path: Optional[str] = None) -> str:
    """
    Generate a report of all unique characters and unusual patterns in the PDF.
    Helps identify characters that might be from different fonts.
    
    Args:
        pdf_path: Path to the PDF file
        output_path: Optional path to save the report
        
    Returns:
        The report as a string
    """
    print(f"📊 Analyzing characters and fonts in: {pdf_path}")
    
    unique_chars = set()
    char_frequency = defaultdict(int)
    unusual_chars = []
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text:
                for char in text:
                    unique_chars.add(char)
                    char_frequency[char] += 1
                    
                    # Flag unusual characters (non-ASCII, non-common Unicode)
                    if ord(char) > 127 and ord(char) not in range(0x0100, 0x0180):
                        unusual_chars.append((char, ord(char), hex(ord(char))))
    
    # Generate report
    report = []
    report.append("=" * 70)
    report.append("FONT AND CHARACTER ANALYSIS REPORT")
    report.append("=" * 70)
    report.append(f"\nTotal unique characters: {len(unique_chars)}")
    report.append(f"Total characters analyzed: {sum(char_frequency.values())}")
    
    # Unicode blocks present
    report.append("\n" + "-" * 70)
    report.append("UNICODE BLOCKS DETECTED:")
    report.append("-" * 70)
    
    blocks = defaultdict(list)
    for char in unique_chars:
        code = ord(char)
        if 0x0000 <= code <= 0x007F:
            block = "ASCII"
        elif 0x0080 <= code <= 0x00FF:
            block = "Latin Extended-A"
        elif 0x0100 <= code <= 0x017F:
            block = "Latin Extended-A"
        elif 0x0180 <= code <= 0x024F:
            block = "Latin Extended-B"
        elif 0x0250 <= code <= 0x02AF:
            block = "IPA Extensions"
        elif 0x0370 <= code <= 0x03FF:
            block = "Greek"
        else:
            block = f"Other (U+{code:04X})"
        blocks[block].append(char)
    
    for block, chars in sorted(blocks.items()):
        report.append(f"\n{block}: {len(chars)} unique characters")
        # Show sample characters
        sample = sorted(chars)[:10]
        report.append(f"  Sample: {' '.join(sample)}")
    
    # Show unusual characters (potentially from different fonts)
    if unusual_chars:
        report.append("\n" + "-" * 70)
        report.append("UNUSUAL/NON-STANDARD CHARACTERS (potentially from different fonts):")
        report.append("-" * 70)
        
        unusual_chars = sorted(set(unusual_chars), key=lambda x: x[1])
        for char, code, hex_code in unusual_chars[:30]:  # Show first 30
            freq = char_frequency[char]
            report.append(f"  '{char}' - U+{code:04X} ({hex_code}) - Frequency: {freq}")
    
    report_text = "\n".join(report)
    
    if output_path:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report_text)
        print(f"✅ Report saved to: {output_path}")
    
    return report_text


def apply_character_mapping(text: str, mapping: Dict[str, str]) -> str:
    """
    Apply character mapping to replace font-specific characters with standard ones.
    
    Args:
        text: The text to process
        mapping: Dictionary mapping old characters to new characters
                Example: {'Ϊ': 'í', 'ά': 'a'}
        
    Returns:
        Text with replacements applied
    """
    for old_char, new_char in mapping.items():
        text = text.replace(old_char.lower(), new_char.lower())
    return text


def load_character_mapping(mapping_path: str) -> Dict[str, str]:
    """
    Load character mapping from a JSON file.
    
    File format:
    {
      "Ϊ": "í",
      "ά": "a",
      "font_specific_char": "standard_char"
    }
    """
    if not Path(mapping_path).exists():
        print(f"⚠️  Mapping file not found: {mapping_path}")
        return {}
    
    with open(mapping_path, 'r', encoding='utf-8') as f:
        mapping = json.load(f)
    
    print(f"✅ Loaded character mapping with {len(mapping)} replacements")
    return mapping


def save_character_mapping(mapping: Dict[str, str], output_path: str) -> None:
    """
    Save character mapping to a JSON file for future use.
    """
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(mapping, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Character mapping saved to: {output_path}")


def remove_page_numbers(text: str) -> str:
    """
    Remove page numbers from text.
    Handles common patterns: single digits, multiple digits, roman numerals.
    """
    # Remove lines that are just numbers (common page number pattern)
    text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
    # Remove roman numerals (i, ii, iii, iv, v, etc.)
    text = re.sub(r'^\s*[ivxl]+\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
    return text


def remove_footnote_markers(text: str) -> str:
    """
    Remove superscript footnote markers from text.
    This removes:
    - Superscript numbers: ¹²³⁴⁵⁶⁷⁸⁹⁰
    - Common HTML entities: &#8304;-&#8313; (superscript 0-9)
    - LaTeX superscripts in extracted text: ^{1}, ^{2}, etc.
    """
    # Unicode superscript digits
    superscript_digits = '⁰¹²³⁴⁵⁶⁷⁸⁹'
    for digit in superscript_digits:
        text = text.replace(digit, '')
    
    # HTML superscript entities
    text = re.sub(r'&#830[0-9];', '', text)
    text = re.sub(r'&#8313;', '', text)
    
    # LaTeX-style superscripts: ^{1}, ^{2}, etc.
    text = re.sub(r'\^\{\d+\}', '', text)
    
    # Common bracket styles: [1], [2], etc. (often used in PDFs)
    text = re.sub(r'\[\d+\]', '', text)
    
    # Parentheses: (1), (2), etc.
    text = re.sub(r'\(\d+\)', '', text)
    
    # Caret notation: ^1, ^2, etc.
    text = re.sub(r'\^\d+', '', text)
    
    return text


def remove_headers_footers(text: str, top_lines_to_skip: int = 2, 
                           bottom_lines_to_skip: int = 2) -> str:
    """
    Remove headers and footers from each page.
    Assumes each page in the extracted text is separated by form feed characters or multiple newlines.
    
    Args:
        text: The extracted text
        top_lines_to_skip: Number of lines to remove from top of each page
        bottom_lines_to_skip: Number of lines to remove from bottom of each page
    """
    # Split by common page separators
    pages = re.split(r'\f|\n\s*\n\s*\n', text)
    
    cleaned_pages = []
    for page in pages:
        lines = page.split('\n')
        
        # Remove top lines (headers)
        if len(lines) > top_lines_to_skip:
            lines = lines[top_lines_to_skip:]
        
        # Remove bottom lines (footers)
        if len(lines) > bottom_lines_to_skip:
            lines = lines[:-bottom_lines_to_skip]
        
        # Rejoin and add to cleaned pages
        cleaned_page = '\n'.join(lines).strip()
        if cleaned_page:  # Only add non-empty pages
            cleaned_pages.append(cleaned_page)
    
    return '\n\n'.join(cleaned_pages)


def clean_whitespace(text: str) -> str:
    """
    Clean up excessive whitespace while preserving paragraph structure.
    """
    # Remove multiple consecutive blank lines
    text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
    # Remove trailing whitespace from each line
    text = '\n'.join(line.rstrip() for line in text.split('\n'))
    # Remove leading/trailing whitespace from entire text
    text = text.strip()
    return text


def extract_and_clean_pdf(pdf_path: str, output_path: Optional[str] = None,
                          remove_headers: bool = True,
                          skip_top_lines: int = 2,
                          skip_bottom_lines: int = 2,
                          character_mapping: Optional[Dict[str, str]] = None) -> str:
    """
    Extract text from PDF and clean it.
    
    Args:
        pdf_path: Path to the PDF file
        output_path: Optional path to save cleaned text. If None, text is only returned.
        remove_headers: Whether to remove headers/footers
        skip_top_lines: Number of lines to skip at top of each page
        skip_bottom_lines: Number of lines to skip at bottom of each page
        character_mapping: Optional dict to replace font-specific characters
        
    Returns:
        The cleaned text
    """
    pdf_file = Path(pdf_path)
    if not pdf_file.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    print(f"📄 Opening PDF: {pdf_path}")
    
    # Extract text from PDF
    extracted_text = ""
    with open(pdf_file, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        total_pages = len(reader.pages)
        print(f"📖 Total pages: {total_pages}")
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text().lower()
            if text:
                extracted_text += text + "\f"  # Form feed as page separator
            if page_num % 10 == 0 or page_num == total_pages:
                print(f"   ✓ Processed {page_num}/{total_pages} pages")
    
    print("\n🧹 Cleaning text...")
    
    # Apply character mapping if provided
    if character_mapping:
        text = apply_character_mapping(extracted_text, character_mapping)
        print("   ✓ Applied character mapping")
    else:
        text = extracted_text
    
    # Apply cleaning steps
    text = remove_page_numbers(text)
    print("   ✓ Removed page numbers")
    
    text = remove_footnote_markers(text)
    print("   ✓ Removed footnote markers")
    
    if remove_headers:
        text = remove_headers_footers(text, skip_top_lines, skip_bottom_lines)
        print("   ✓ Removed headers and footers")
    
    text = clean_whitespace(text)
    print("   ✓ Cleaned whitespace")

    # remove all numbers and slashes
    text = re.sub(r'[0-9/]', '', text)
    print("   ✓ Removed numbers and slashes")
    # remove space before punctuation
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)
    print("   ✓ Removed space before punctuation")
    text=text.replace(":", " ")
    text=text.replace("…", " ")
    text=text.replace("\n-", "")
    text=text.replace("  ", " ")
    text=text.replace("  ", " ")
    text=text.replace("- ", "-")
    text=text.replace(" -", " ")
    print("   ✓ Additional text cleanups")

    # Save to file if output path provided
    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"\n✅ Cleaned text saved to: {output_path}")
    
    return text


def main():
    # if sys.argv[1] == "analyze":
    #     # Generate character analysis report
    #     pdf_path = sys.argv[2]
    #     report_path = sys.argv[3] if len(sys.argv) > 3 else f"{Path(pdf_path).stem}_report.txt"
        
    #     try:
    #         report = generate_font_character_report(pdf_path, report_path)
    #         print("\n" + report[:2000])
    #         if len(report) > 2000:
    #             print(f"\n... (see full report at {report_path})")
    #     except Exception as e:
    #         print(f"❌ Error: {e}", file=sys.stderr)
    #         sys.exit(1)
    
    # Clean PDF with optional character mapping
    pdf_path = "pdf/Ighzar Ulili_unlocked.pdf"
    output_path = "out.txt"
    mapping_path = "char_mapping_template.json"  # Set to None if no mapping is used
    
    # Load character mapping if provided
    char_mapping = None
    if mapping_path:
        char_mapping = load_character_mapping(mapping_path)["_your_mappings"]
    
    cleaned_text = extract_and_clean_pdf(
        pdf_path, 
        output_path,
        character_mapping=char_mapping
    )

    
    # else:
    #     # Default: clean PDF
    #     pdf_path = sys.argv[1]
    #     output_path = sys.argv[2] if len(sys.argv) > 2 else None
        
    #     try:
    #         cleaned_text = extract_and_clean_pdf(pdf_path, output_path)
            
    #         if not output_path:
    #             print("\n" + "="*60)
    #             print("CLEANED TEXT (first 2000 characters):")
    #             print("="*60)
    #             print(cleaned_text[:2000])
    #             if len(cleaned_text) > 2000:
    #                 print(f"\n... (truncated, total length: {len(cleaned_text)} characters)")
            
    #     except FileNotFoundError as e:
    #         print(f"❌ Error: {e}", file=sys.stderr)
    #         sys.exit(1)
    #     except Exception as e:
    #         print(f"❌ Error processing PDF: {e}", file=sys.stderr)
    #         sys.exit(1)


if __name__ == "__main__":
    main()
