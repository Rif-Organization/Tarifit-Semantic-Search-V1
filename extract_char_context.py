#!/usr/bin/env python3
"""
Extract context around unusual characters to help with font-based character mapping.
"""

import sys
import re
from pathlib import Path
from collections import defaultdict

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is not installed.")
    sys.exit(1)


def find_character_context(pdf_path: str, target_char: str, context_chars: int = 50) -> list:
    """
    Find all occurrences of a character with surrounding context.
    
    Args:
        pdf_path: Path to PDF
        target_char: Character to search for
        context_chars: Number of characters before and after to show
        
    Returns:
        List of (context, page_number) tuples
    """
    occurrences = []
    
    with open(pdf_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text()
            if text and target_char in text:
                # Find all positions of the character
                pos = 0
                while True:
                    pos = text.find(target_char, pos)
                    if pos == -1:
                        break
                    
                    # Extract context
                    start = max(0, pos - context_chars)
                    end = min(len(text), pos + context_chars + 1)
                    context = text[start:end]
                    
                    # Clean up context (remove excessive newlines)
                    context = context.replace('\n', ' ')
                    
                    occurrences.append((context, page_num, pos))
                    pos += 1
    
    return occurrences


def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_char_context.py <pdf_path> [character]")
        print("\nExample:")
        print("  python extract_char_context.py pdf/book.pdf")
        print("  python extract_char_context.py pdf/book.pdf 'Ä'")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    if not Path(pdf_path).exists():
        print(f"❌ PDF not found: {pdf_path}")
        sys.exit(1)
    
    # Characters found in the "wi d-yudfen" PDF that might be substitutes
    suspicious_chars = ['Ä', 'Ï', 'ä', 'Ç', 'ç', 'Г', 'Ԑ']
    
    if len(sys.argv) > 2:
        suspicious_chars = [sys.argv[2]]
    
    print(f"📖 Extracting context from: {pdf_path}\n")
    
    for char in suspicious_chars:
        print("=" * 80)
        print(f"CHARACTER: '{char}' (U+{ord(char):04X})")
        print("=" * 80)
        
        occurrences = find_character_context(pdf_path, char, context_chars=40)
        
        if not occurrences:
            print(f"No occurrences found.")
        else:
            print(f"Found {len(occurrences)} occurrences:\n")
            
            # Show first 5 occurrences
            for i, (context, page_num, pos) in enumerate(occurrences[:5], 1):
                print(f"  [{page_num:3d}] ...{context}...")
                print()
        
        print()


if __name__ == "__main__":
    main()
