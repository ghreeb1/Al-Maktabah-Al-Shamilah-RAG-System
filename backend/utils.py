import re
from typing import List


def clean_arabic_text(text: str) -> str:
    """
    Cleans Arabic text by removing diacritics, tatweel, normalizing characters,
    and removing extra whitespace.
    
    Args:
        text: Raw Arabic text
        
    Returns:
        Cleaned Arabic text
    """
    if not text:
        return ""

    # Remove repeated characters often used for decoration
    text = re.sub(r'(.)\1{3,}', r'\1', text)

    # Remove diacritics (Tashkeel) - \u064B-\u065F
    text = re.sub(r'[\u064B-\u065F\u0670]', '', text)
    
    # Normalize Alif variants (إ أ آ → ا)
    text = re.sub(r'[إأآ]', 'ا', text)
    
    # Remove Tatweel (Kashida) - ـ
    text = re.sub(r'ـ', '', text)
    
    # Remove common navigation/header noise
    noise_patterns = [
        r'الصفحة \d+',
        r'جزء \d+',
        r'ص : \d+',
        r'\|+',  # Tables borders
        r'[-=_]{3,}', # Separators
    ]
    for pattern in noise_patterns:
        text = re.sub(pattern, ' ', text)

    # Normalize multiple spaces to single space
    text = re.sub(r'\s+', ' ', text).strip()
    
    return text


def split_into_sentences(text: str) -> List[str]:
    """
    Splits Arabic text into sentences semantically.
    
    Arabic sentence boundaries are typically:
    - Period (.), question mark (?), exclamation (!)
    - Arabic question mark (؟)
    - Newlines
    
    Args:
        text: Input text
        
    Returns:
        List of sentences
    """
    if not text:
        return []
    
    # Split on common Arabic and English sentence terminators
    # Preserve the delimiter
    sentences = re.split(r'([.؟?!])\s+', text)
    
    # Recombine sentences with their delimiters
    result = []
    for i in range(0, len(sentences) - 1, 2):
        if i + 1 < len(sentences):
            result.append(sentences[i] + sentences[i + 1])
        else:
            result.append(sentences[i])
    
    # Add last sentence if odd number
    if len(sentences) % 2 == 1:
        result.append(sentences[-1])
    
    # Filter out empty sentences
    result = [s.strip() for s in result if s.strip()]
    
    return result


def chunk_text(text: str, max_tokens: int = 512, overlap_tokens: int = 50) -> List[str]:
    """
    Splits text into chunks semantically with token limits and overlap.
    
    Strategy:
    1. Split text into sentences
    2. Combine sentences into chunks up to max_tokens
    3. Add overlap by including last overlap_tokens from previous chunk
    
    Args:
        text: Input text to chunk
        max_tokens: Maximum tokens per chunk (approximated by word count)
        overlap_tokens: Number of tokens to overlap between chunks
        
    Returns:
        List of text chunks
    """
    if not text:
        return []
    
    sentences = split_into_sentences(text)
    if not sentences:
        # Fallback to word-based chunking
        words = text.split()
        return chunk_text_by_words(words, max_tokens, overlap_tokens)
    
    chunks = []
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        sentence_length = len(sentence.split())
        
        # If single sentence exceeds max_tokens, split it by words
        if sentence_length > max_tokens:
            if current_chunk:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_length = 0
            
            # Split long sentence
            words = sentence.split()
            for i in range(0, len(words), max_tokens - overlap_tokens):
                chunk_words = words[i:i + max_tokens]
                chunks.append(' '.join(chunk_words))
            continue
        
        # If adding this sentence would exceed max_tokens, start new chunk
        if current_length + sentence_length > max_tokens and current_chunk:
            chunks.append(' '.join(current_chunk))
            
            # Add overlap from previous chunk
            overlap_words = ' '.join(current_chunk).split()[-overlap_tokens:]
            current_chunk = overlap_words
            current_length = len(overlap_words)
        
        current_chunk.append(sentence)
        current_length += sentence_length
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


def chunk_text_by_words(words: List[str], max_tokens: int = 512, overlap_tokens: int = 50) -> List[str]:
    """
    Fallback word-based chunking when sentence splitting isn't available.
    
    Args:
        words: List of words
        max_tokens: Maximum tokens per chunk
        overlap_tokens: Number of tokens to overlap
        
    Returns:
        List of text chunks
    """
    chunks = []
    
    if not words:
        return chunks
    
    for i in range(0, len(words), max_tokens - overlap_tokens):
        chunk = " ".join(words[i:i + max_tokens])
        chunks.append(chunk)
    
    return chunks
