"""
preprocessing.py
Tahap awal olah teks (versi purwarupa):
1. Normalisasi teks (ubah ke huruf kecil semua).
2. Pecah jadi kalimat + kasih ID tiap kalimat.
3. Bikin shingles unigram dulu.
"""

import re


def normalize_text(text: str) -> str:
    """Biar teksnya seragam: ubah ke huruf kecil semua terus rapihin spasi yg berlebih."""
    # ubah semua huruf jadi lowercase sesuai aturan Tugas A
    text = text.lower()
    # spasi ganda / tab / enter beruntun dijadiin 1 spasi aja
    text = re.sub(r"\s+", " ", text).strip()
    return text


def segment_sentences(text: str, doc_prefix: str) -> list[dict]:
    """Pecah teks jadi daftar kalimat, terus tiap kalimat dikasih ID unik (misal A-1, A-2, dst)."""
    # normalisasi dulu sebelum dipecah
    normalized = normalize_text(text)
    if not normalized:
        return []

    # potong kalimat tiap ketemu tanda titik, seru, atau tanya yg diikuti spasi
    raw_sentences = re.split(r"(?<=[.!?])\s+", normalized)
    sentences = []
    idx = 1

    # loop tiap kalimat yg ga kosong buat dikasih ID berurutan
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
    """Ambil token kata (huruf & angka aja) dari 1 kalimat, tanda baca dibuang."""
    # pake regex biar cuma ngambil kata alfanumerik aja
    return re.findall(r"\b\w+\b", sentence)


def make_shingles(sentence: str) -> list[str]:
    """
    Bikin shingles unigram (1 kata) dari 1 kalimat buat bahan SimHash.
    # TODO (versi final): tambahin opsi bigram & unigram+bigram
    """
    # buat purwarupa pake unigram dulu sesuai poin 6 Tugas A
    return tokenize(sentence)
