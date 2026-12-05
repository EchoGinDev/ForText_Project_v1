"""
main.py
Entry point CLI sederhana untuk deteksi duplikat / hampir duplikat
antara 2 dokumen teks (.txt) menggunakan SimHash dan Hamming Distance.

Contoh penggunaan:
    python main.py corpus/doc1.txt corpus/doc2.txt
    python main.py corpus/doc1.txt corpus/doc2.txt --bits 32 --threshold 6 --shingle unigram
"""

import argparse
from pathlib import Path

from preprocessing import make_shingles, segment_sentences
from simhash import (
    compute_simhash,
    hamming_distance,
    int_to_binary,
    rotate_right,
    sort_and_check_adjacent,
)


def load_text(filepath: str) -> str:
    """Membaca isi file teks UTF-8."""
    return Path(filepath).read_text(encoding="utf-8")


def build_fingerprints(
    text: str, doc_prefix: str, bit_size: int, shingle_mode: str
) -> list[dict]:
    """Menghasilkan daftar fingerprint SimHash untuk setiap kalimat dalam dokumen."""
    sentences = segment_sentences(text, doc_prefix)
    fingerprints = []
    for s in sentences:
        shingles = make_shingles(s["text"], mode=shingle_mode)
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
    shingle_mode: str = "unigram",
) -> dict:
    """
    Membandingkan 2 dokumen sesuai alur Tugas A:
    1. Normalisasi, segmentasi kalimat (+ ID), shingles, dan SimHash b-bit.
    2. Hitung jarak Hamming (XOR) tiap pasangan kalimat Dokumen A vs Dokumen B.
    3. Lakukan rotasi 2 bit ke kanan (2 >> B), update nilai desimal,
       sortir dari kecil ke besar, dan hitung jarak Hamming bersebelahan.
    4. Hitung persentase kemiripan (bonus 5%) dan klasifikasi duplikat.
    """
    fp_a = build_fingerprints(load_text(file_a), "A", bit_size, shingle_mode)
    fp_b = build_fingerprints(load_text(file_b), "B", bit_size, shingle_mode)

    # 1. Perbandingan berpasangan (Dokumen A vs Dokumen B)
    similar_pairs = []
    matched_a_ids = set()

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
        if best_match and best_match["hamming"] < threshold:
            similar_pairs.append(best_match)
            matched_a_ids.add(a["id"])

    # 2. Gabung fingerprint -> sortir awal -> rotasi kanan 2 bit -> sortir ulang
    combined = fp_a + fp_b
    sorted_initial = sort_and_check_adjacent(combined, key="decimal")

    rotated = []
    for item in combined:
        rot_dec = rotate_right(item["decimal"], shift=2, bit_size=bit_size)
        rotated.append({
            "doc": item["doc"],
            "id": item["id"],
            "decimal": rot_dec,
            "binary": int_to_binary(rot_dec, bit_size),
        })
    sorted_rotated = sort_and_check_adjacent(rotated, key="decimal")

    # 3. Persentase kemiripan (berdasarkan kalimat yang jarak Hamming-nya < threshold)
    total_sentences = max(len(fp_a), len(fp_b), 1)
    similarity_pct = (len(matched_a_ids) / total_sentences) * 100

    if similarity_pct == 100.0:
        status = "DUPLIKAT (Exact Duplicate)"
    elif similarity_pct >= 50.0:
        status = "HAMPIR DUPLIKAT (Near-Duplicate)"
    else:
        status = "TIDAK DUPLIKAT (Berbeda)"

    return {
        "file_a": file_a,
        "file_b": file_b,
        "bit_size": bit_size,
        "threshold": threshold,
        "shingle_mode": shingle_mode,
        "fp_a": fp_a,
        "fp_b": fp_b,
        "similar_pairs": similar_pairs,
        "sorted_initial": sorted_initial,
        "sorted_rotated": sorted_rotated,
        "similarity_pct": similarity_pct,
        "status": status,
    }


def print_report(result: dict) -> None:
    """Menampilkan hasil perbandingan secara ringkas dan mudah dibaca."""
    print("=" * 70)
    print("DETEKSI DUPLIKAT / HAMPIR DUPLIKAT (SIMHASH)")
    print("=" * 70)
    print(f"Dokumen A     : {result['file_a']} ({len(result['fp_a'])} kalimat)")
    print(f"Dokumen B     : {result['file_b']} ({len(result['fp_b'])} kalimat)")
    print(f"Dimensi Bit   : {result['bit_size']}-bit | Shingle: {result['shingle_mode']}")
    print(f"Ambang Hamming: < {result['threshold']}")
    print("-" * 70)

    print("\n[1] PASANGAN KALIMAT MIRIP (Hamming < Ambang):")
    if not result["similar_pairs"]:
        print("    Tidak ada pasangan kalimat di bawah ambang.")
    else:
        for p in result["similar_pairs"]:
            print(f"    - {p['id_a']} <-> {p['id_b']} | Hamming = {p['hamming']}")
            print(f"      A: {p['text_a']}")
            print(f"      B: {p['text_b']}")

    print("\n[2] TABEL SORTIR AWAL (Berdasarkan Desimal):")
    for row in result["sorted_initial"]:
        h_str = "-" if row["adj_hamming"] is None else str(row["adj_hamming"])
        print(
            f"    #{row['sorted_index']:<2} {row['id']:<5} | "
            f"Dec: {row['decimal']:<12} | Adj Hamming: {h_str}"
        )

    print("\n[3] TABEL SETELAH 2-BIT SHIFT KANAN (2 >> B) & SORTIR ULANG:")
    for row in result["sorted_rotated"]:
        h_str = "-" if row["adj_hamming"] is None else str(row["adj_hamming"])
        print(
            f"    #{row['sorted_index']:<2} {row['id']:<5} | "
            f"Dec: {row['decimal']:<12} | Adj Hamming: {h_str}"
        )

    print("\n" + "=" * 70)
    print(f"Persentase Kemiripan : {result['similarity_pct']:.2f}%")
    print(f"Kesimpulan           : {result['status']}")
    print("=" * 70)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Deteksi duplikat / hampir duplikat 2 dokumen dengan SimHash."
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
    parser.add_argument(
        "--shingle",
        choices=["unigram", "bigram", "unigram+bigram"],
        default="unigram",
        help="Jenis shingle (default: unigram)",
    )
    args = parser.parse_args()

    result = compare_documents(
        file_a=args.doc_a,
        file_b=args.doc_b,
        bit_size=args.bits,
        threshold=args.threshold,
        shingle_mode=args.shingle,
    )
    print_report(result)


if __name__ == "__main__":
    main()
