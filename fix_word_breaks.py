#!/usr/bin/env python3
"""
Post-processing script to fix common word breaks and font-related issues in extracted text.
"""

import re
import sys
from pathlib import Path


def fix_common_breaks(text: str) -> str:
    """
    Fix common word breaks where double consonants get split.
    """
    # Fix "tew wurt" → "tewwurt"
    text = re.sub(r'\btew\s+wurt\b', 'tewwurt', text)
    
    # Add more patterns as you discover them
    # Examples:
    # text = re.sub(r'\bword\s+split\b', 'wordsplit', text)
    # text = re.sub(r'\bsome\s+thing\b', 'something', text)
    
    return text


def fix_font_character_breaks(text: str) -> str:
    """
    Fix spaces that appear around certain font-specific characters.
    """
    # Remove spaces around certain special characters that shouldn't have them
    text = re.sub(r'\s+([ḍḥṭẓ])\s+', r'\1 ', text)
    
    return text


def main():
    if len(sys.argv) < 2:
        print("Usage: python fix_word_breaks.py <input_file> [output_file]")
        print("\nExample:")
        print("  python fix_word_breaks.py out.txt out_fixed.txt")
        print("  python fix_word_breaks.py out.txt  # Print to stdout")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not Path(input_file).exists():
        print(f"❌ File not found: {input_file}")
        sys.exit(1)
    
    # Read file
    with open(input_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    print(f"📖 Processing: {input_file}")
    print(f"   Original length: {len(text)} characters")
    
    # Apply fixes
    text = fix_common_breaks(text)
    print("   ✓ Fixed common word breaks")
    
    text = fix_font_character_breaks(text)
    print("   ✓ Fixed font character spacing")
    
    print(f"   Final length: {len(text)} characters")
    
    # Output
    if output_file:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"\n✅ Fixed text saved to: {output_file}")
    else:
        print("\n" + "="*60)
        print("FIXED TEXT (first 1000 characters):")
        print("="*60)
        print(text[:1000])
        if len(text) > 1000:
            print(f"\n... (total {len(text)} characters)")


if __name__ == "__main__":
    main()
