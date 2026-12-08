"""
main.py
Entry point CLI sederhana (versi purwarupa ~71%) buat deteksi duplikat /
hampir duplikat antara 2 dokumen teks (.txt) pake SimHash & Hamming Distance.

Contoh penggunaan:
    python main.py corpus/doc1.txt corpus/doc2.txt
    python main.py corpus/doc1.txt corpus/doc3.txt --bits 32 --threshold 6
"""

import argparse
from pathlib import Path

from preprocessing import make_shingles, segment_sentences
from simhash import (
    compute_simhash,
    hamming_distance,
    int_to_binary,
    sort_and_check_adjacent,
)


def load_text(filepath: str) -> str:
    """Baca isi file .txt pake encoding UTF-8, simple aja."""
    # pake pathlib biar path file aman di Windows maupun Linux/Mac
    return Path(filepath).read_text(encoding="utf-8")


def build_fingerprints(text: str, doc_prefix: str, bit_size: int) -> list[dict]:
    """Ubah 1 dokumen jadi list fingerprint SimHash buat tiap kalimatnya."""
    # pecah teks jadi kalimat ber-ID (udah sekalian di-lowercase di dalamnya)
    sentences = segment_sentences(text, doc_prefix)
    fingerprints = []

    # tiap kalimat dibikin shingles unigram-nya terus langsung dihitung SimHash-nya
    for s in sentences:
        shingles = make_shingles(s["text"])
        fp = compute_simhash(shingles, bit_size=bit_size)
        fingerprints.append({
            "doc": doc_prefix,
            "id": s["id"],
            "text": s["text"],
            "decimal": fp,
            "binary": int_to_binary(fp, bit_size),
        })
    return fingerprints


def compare_documents(
    file_a: str,
    file_b: str,
    bit_size: int = 32,
    threshold: int = 6,
) -> dict:
    """
    Function utama (versi purwarupa) buat bandingin 2 dokumen:
    1. Bikin fingerprint tiap kalimat di Dokumen A & B (unigram).
    2. Cari pasangan kalimat yg jarak Hamming-nya < threshold.
    3. Gabung semua fingerprint -> sort awal berdasarkan nilai desimal.
    # TODO (versi final):
    - Tambahin operasi 2-bit shift kanan (2 >> B) & sortir ulang.
    - Tambahin hitung persentase kemiripan (bonus 5%) & klasifikasi otomatis.
    """
    # bikin fingerprint dulu buat kedua dokumen
    fp_a = build_fingerprints(load_text(file_a), "A", bit_size)
    fp_b = build_fingerprints(load_text(file_b), "B", bit_size)

    # 1. Bandingin tiap kalimat di A sama semua kalimat di B, cari yg jarak Hamming-nya paling kecil
    similar_pairs = []

    for a in fp_a:
        best_match = None
        for b in fp_b:
            dist = hamming_distance(a["decimal"], b["decimal"])
            if best_match is None or dist < best_match["hamming"]:
                best_match = {
                    "id_a": a["id"],
                    "id_b": b["id"],
                    "hamming": dist,
                    "text_a": a["text"],
                    "text_b": b["text"],
                }
        # kalo jarak Hamming-nya di bawah threshold, tandai sebagai kalimat mirip
        if best_match and best_match["hamming"] < threshold:
            similar_pairs.append(best_match)

    # 2. Gabung fingerprint A + B terus sort awal berdasarkan nilai desimal
    combined = fp_a + fp_b
    sorted_initial = sort_and_check_adjacent(combined, key="decimal")

    # TODO (versi final): panggil rotate_right() buat 2-bit shift kanan (2 >> B) & sortir ulang
    # TODO (versi final): hitung persentase kemiripan (bonus 5%) dan status duplikat otomatis

    return {
        "file_a": file_a,
        "file_b": file_b,
        "bit_size": bit_size,
        "threshold": threshold,
        "fp_a": fp_a,
        "fp_b": fp_b,
        "similar_pairs": similar_pairs,
        "sorted_initial": sorted_initial,
    }


def print_report(result: dict) -> None:
    """Cetak hasil perbandingan purwarupa ke terminal biar rapi dan gampang dibaca."""
    # info umum dokumen + parameter yg dipake
    print("=" * 70)
    print("PURWARUPA DETEKSI DUPLIKAT / HAMPIR DUPLIKAT (SIMHASH)")
    print("=" * 70)
    print(f"Dokumen A     : {result['file_a']} ({len(result['fp_a'])} kalimat)")
    print(f"Dokumen B     : {result['file_b']} ({len(result['fp_b'])} kalimat)")
    print(f"Dimensi Bit   : {result['bit_size']}-bit | Shingle: unigram")
    print(f"Ambang Hamming: < {result['threshold']}")
    print("-" * 70)

    # list pasangan kalimat yg lolos ambang Hamming
    print("\n[1] PASANGAN KALIMAT MIRIP (Hamming < Ambang):")
    if not result["similar_pairs"]:
        print("    Tidak ada pasangan kalimat di bawah ambang.")
    else:
        for p in result["similar_pairs"]:
            print(f"    - {p['id_a']} <-> {p['id_b']} | Hamming = {p['hamming']}")
            print(f"      A: {p['text_a']}")
            print(f"      B: {p['text_b']}")

    # tabel hasil sort sebelum di-shift
    print("\n[2] TABEL SORTIR AWAL (Berdasarkan Desimal):")
    for row in result["sorted_initial"]:
        h_str = "-" if row["adj_hamming"] is None else str(row["adj_hamming"])
        print(
            f"    #{row['sorted_index']:<2} {row['id']:<5} | "
            f"Dec: {row['decimal']:<12} | Adj Hamming: {h_str}"
        )

    # catatan fitur yg masih dikerjakan buat versi final UAS
    print("\n" + "=" * 70)
    print(f"Kalimat Mirip Ditemukan : {len(result['similar_pairs'])} dari {len(result['fp_a'])} kalimat Dokumen A")
    print("Status Tahap Lanjutan   : [TODO] 2-bit shift kanan (2 >> B) & persentase kemiripan (bonus 5%)")
    print("=" * 70)


def main() -> None:
    """Entry point CLI buat ambil argumen dari terminal terus jalanin programnya."""
    # atur argumen CLI biar bisa ganti file, bit, atau threshold langsung dari terminal
    parser = argparse.ArgumentParser(
        description="Purwarupa deteksi duplikat / hampir duplikat 2 dokumen dengan SimHash."
    )
    parser.add_argument("doc_a", help="Path ke file dokumen A (.txt)")
    parser.add_argument("doc_b", help="Path ke file dokumen B (.txt)")
    parser.add_argument(
        "--bits", type=int, default=32, help="Dimensi bit SimHash (default: 32)"
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=6,
        help="Nilai ambang jarak Hamming (default: 6)",
    )
    args = parser.parse_args()

    # jalanin perbandingan terus tampilkan hasilnya
    result = compare_documents(
        file_a=args.doc_a,
        file_b=args.doc_b,
        bit_size=args.bits,
        threshold=args.threshold,
    )
    print_report(result)


if __name__ == "__main__":
    main()
