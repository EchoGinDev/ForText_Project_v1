"""
preprocessing.py
Tahap awal olah teks:
1. Normalisasi teks (ubah ke huruf kecil semua).
2. Pecah jadi kalimat + kasih ID tiap kalimat.
3. Bikin shingles (unigram, bigram, atau unigram+bigram).
"""

import re


def normalize_text(text: str) -> str:
    """
    Kode ini: Tahap normalisasi teks (Poin 4 Tugas A).
    Fungsi  : Menyeragamkan teks mentah dengan mengubah seluruh huruf menjadi huruf kecil
              (lowercase) serta merapikan spasi/tab/baris baru yang berlebih menjadi 1 spasi.
    Param   : text (str) -> isi teks mentah dari dokumen.
    Return  : str -> teks yang sudah bersih dan seragam (lowercase).
    """
    # ubah semua huruf jadi lowercase sesuai aturan Tugas A
    text = text.lower()
    # spasi ganda / tab / enter beruntun dijadiin 1 spasi aja
    text = re.sub(r"\s+", " ", text).strip()
    return text


def segment_sentences(text: str, doc_prefix: str) -> list[dict]:
    """
    Kode ini: Tahap segmentasi kalimat + pemberian ID unik (Poin 5 Tugas A).
    Fungsi  : Memecah teks dokumen menjadi daftar kalimat berdasarkan tanda akhir kalimat
              (., !, ?) lalu memberi ID berurutan pada tiap kalimat (misal A-1, A-2, B-1).
    Param   : text (str) -> teks dokumen; doc_prefix (str) -> label dokumen ('A' atau 'B').
    Return  : list[dict] -> daftar kalimat berbentuk {'id': ..., 'text': ...}.
    """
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
    """
    Kode ini: Helper tokenisasi kata untuk pembentukan shingles.
    Fungsi  : Mengambil semua token kata alfanumerik (huruf & angka) dari 1 kalimat
              dan otomatis membuang tanda baca.
    Param   : sentence (str) -> 1 kalimat hasil segmentasi.
    Return  : list[str] -> daftar kata/token berurutan.
    """
    # pake regex biar cuma ngambil kata alfanumerik aja
    return re.findall(r"\b\w+\b", sentence)


def make_shingles(sentence: str, mode: str = "unigram") -> list[str]:
    """
    Kode ini: Tahap pembentukan shingles per kalimat (Poin 6 & 9 Tugas A).
    Fungsi  : Mengubah 1 kalimat menjadi potongan fitur (shingles) sebagai input SimHash:
              - 'unigram'        : 1 kata per shingle.
              - 'bigram'         : pasangan 2 kata berurutan (fallback ke unigram jika < 2 kata).
              - 'unigram+bigram' : gabungan unigram dan bigram.
    Param   : sentence (str) -> kalimat input; mode (str) -> jenis shingle.
    Return  : list[str] -> daftar shingles yang siap di-hash dan dihitung TF-nya.
    """
    tokens = tokenize(sentence)
    if mode == "unigram":
        return tokens

    bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]

    if mode == "bigram":
        return bigrams if bigrams else tokens
    if mode == "unigram+bigram":
        return tokens + bigrams

    raise ValueError(f"Mode shingle tidak dikenal: {mode}")
