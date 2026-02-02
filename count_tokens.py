#!/usr/bin/env python3
"""
Token counter for Gemini models.

Usage:
    python count_tokens.py <file_path> [model_name]
    
Examples:
    python count_tokens.py prompt.md
    python count_tokens.py prompt.md gemini-2.0-flash-exp
"""

import sys
import os
from pathlib import Path


def count_tokens_exact(file_path: str, model_name: str = "gemini-2.0-flash-exp") -> int:
    """Count tokens using Google's official API (requires API key).""" 
    try:
        import google.generativeai as genai 
        # Try to get API key from environment
        api_key = os.environ.get("GOOGLE_AI_API_KEY") or os.environ.get("GEMINI_API_KEY")
        
        if not api_key:
            return None
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        response = model.count_tokens(text)
        return response.total_tokens
        
    except ImportError:
        return None
    except Exception as e:
        print(f"Warning: Could not get exact count: {e}", file=sys.stderr)
        return None


def count_tokens_estimate(file_path: str) -> dict:
    """Estimate token count using character/word ratios."""
    with open(file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    chars = len(text)
    words = len(text.split())
    lines = len(text.splitlines())
    
    # Gemini tokenization estimates (SentencePiece-based)
    est_tokens_chars = chars / 4.5  # ~4.5 chars per token for mixed content
    est_tokens_words = words * 1.3  # ~1.3 tokens per word
    avg_estimate = (est_tokens_chars + est_tokens_words) / 2
    
    return {
        'characters': chars,
        'words': words,
        'lines': lines,
        'tokens_char_based': int(est_tokens_chars),
        'tokens_word_based': int(est_tokens_words),
        'tokens_average': int(avg_estimate)
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        sys.exit(1)
    
    file_path = sys.argv[1]
    model_name = sys.argv[2] if len(sys.argv) > 2 else "gemini-2.0-flash-exp"
    
    if not os.path.exists(file_path):
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    
    # Try exact count first
    exact_count = count_tokens_exact(file_path, model_name)
    
    # Always get estimate
    estimate = count_tokens_estimate(file_path)
    
    print(f"\n📄 File: {file_path}")
    print(f"📊 Statistics:")
    print(f"   Characters: {estimate['characters']:,}")
    print(f"   Words: {estimate['words']:,}")
    print(f"   Lines: {estimate['lines']:,}")
    print(f"\n🔢 Token Count:")
    
    if exact_count:
        print(f"   ✅ Exact count: {exact_count:,} tokens")
        print(f"   📈 Estimate was: {estimate['tokens_average']:,} tokens")
        print(f"   Difference: {abs(exact_count - estimate['tokens_average']):,} tokens ({abs(exact_count - estimate['tokens_average']) / exact_count * 100:.1f}%)")
    else:
        print(f"   📊 Estimated tokens: ~{estimate['tokens_average']:,}")
        print(f"      (char-based: {estimate['tokens_char_based']:,}, word-based: {estimate['tokens_word_based']:,})")
        print(f"\n💡 For exact count, install google-generativeai and set GOOGLE_AI_API_KEY:")
        print(f"   pip install google-generativeai")
        print(f"   export GOOGLE_AI_API_KEY='your-api-key'")


if __name__ == "__main__":
    main()
