"""
preprocessing.py
Tahap awal pengolahan teks:
1. Normalisasi teks (lowercase).
2. Segmentasi kalimat dan pemberian ID unik tiap kalimat.
3. Pembentukan shingles (unigram atau bigram).
"""

import re


def normalize_text(text: str) -> str:
    """Mengubah seluruh teks menjadi huruf kecil dan merapikan spasi."""
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    return text


def segment_sentences(text: str, doc_prefix: str) -> list[dict]:
    """
    Memecah teks menjadi daftar kalimat dan memberi ID unik.
    Contoh ID: 'A-1', 'A-2', dst.
    """
    normalized = normalize_text(text)
    if not normalized:
        return []

    raw_sentences = re.split(r"(?<=[.!?])\s+", normalized)
    sentences = []
    idx = 1
    for s in raw_sentences:
        s = s.strip()
        if s:
            sentences.append({
                "id": f"{doc_prefix}-{idx}",
                "text": s,
            })
            idx += 1
    return sentences


def tokenize(sentence: str) -> list[str]:
    """Mengambil token kata (huruf/angka) dari sebuah kalimat."""
    return re.findall(r"\b\w+\b", sentence)


def make_shingles(sentence: str, mode: str = "unigram") -> list[str]:
    """
    Membentuk shingles dari sebuah kalimat.
    mode:
      - 'unigram'      : 1 token (default sesuai tugas)
      - 'bigram'       : 2 token berurutan
      - 'unigram+bigram': gabungan unigram dan bigram
    """
    tokens = tokenize(sentence)
    if mode == "unigram":
        return tokens
    if mode == "bigram":
        return [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
    if mode == "unigram+bigram":
        bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
        return tokens + bigrams
    raise ValueError(f"Mode shingle tidak dikenal: {mode}")
