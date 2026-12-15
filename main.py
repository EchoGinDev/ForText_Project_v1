"""
main.py
Entry point CLI buat deteksi duplikat / hampir duplikat antara 2 dokumen teks (.txt)
pake SimHash, Hamming Distance, rotasi 2-bit, dan persentase kemiripan.

Contoh penggunaan:
    python main.py
    python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt
    python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt --bits 32 --threshold 6
"""

import argparse
from pathlib import Path
import textwrap

from preprocessing import make_shingles, segment_sentences
from simhash import (
    compute_simhash,
    hamming_distance,
    int_to_binary,
    rotate_left,
    rotate_right,
    sort_and_check_adjacent,
)


def load_text(filepath: str) -> str:
    """
    Kode ini: Helper pembacaan file dokumen (.txt atau .pdf).
    Fungsi  : Jika file berekstensi .pdf, mengekstrak teks seluruh halaman menggunakan pypdf;
              jika .txt, membaca langsung menggunakan encoding UTF-8 lewat pathlib.
    Param   : filepath (str) -> path menuju file .txt atau .pdf.
    Return  : str -> isi teks mentah dokumen.
    """
    path = Path(filepath)
    if path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError(
                "Library 'pypdf' belum terpasang. Jalankan: pip install pypdf"
            ) from exc

        reader = PdfReader(str(path))
        pages = [(page.extract_text() or "") for page in reader.pages]
        return "\n".join(pages)

    # pake pathlib biar path file aman di Windows maupun Linux/Mac
    return path.read_text(encoding="utf-8")


def build_fingerprints(
    text: str,
    doc_prefix: str,
    bit_size: int,
    shingle_mode: str = "unigram",
) -> list[dict]:
    """
    Kode ini: Pipeline pembentuk fingerprint SimHash untuk seluruh kalimat di 1 dokumen.
    Fungsi  : Memanggil segment_sentences() -> make_shingles() -> compute_simhash() untuk
              setiap kalimat, lalu menyimpan ID, teks, nilai desimal, dan biner b-bit.
    Param   : text (str), doc_prefix ('A'/'B'), bit_size (int), shingle_mode (str).
    Return  : list[dict] -> daftar fingerprint tiap kalimat dalam dokumen.
    """
    # pecah teks jadi kalimat ber-ID (udah sekalian di-lowercase di dalamnya)
    sentences = segment_sentences(text, doc_prefix)
    fingerprints = []

    # tiap kalimat dibikin shingles-nya (unigram/bigram/unigram+bigram) terus dihitung SimHash-nya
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
    Kode ini: Fungsi orkestrator utama perbandingan 2 dokumen (Poin 3 & 12-17 Tugas A).
    Fungsi  : Menjalankan seluruh alur deteksi duplikat:
              1) Membentuk fingerprint tiap kalimat di Dokumen A & B.
              2) Mencari pasangan kalimat dengan jarak Hamming terkecil & < threshold.
              3) Menggabungkan A+B -> sortir awal, geser kanan (2 >> B), geser kiri (B << 2),
                 serta loop rotasi berulang sebanyak bit_size // 2 putaran.
              4) Menghitung total iterasi Hamming, persentase kemiripan (bonus 5%), & status.
    Param   : file_a (str), file_b (str), bit_size (int), threshold (int), shingle_mode (str).
    Return  : dict -> seluruh hasil analisis untuk ditampilkan di CLI (main.py) maupun Web UI (app.py).
    """
    # bikin fingerprint dulu buat kedua dokumen
    fp_a = build_fingerprints(load_text(file_a), "A", bit_size, shingle_mode)
    fp_b = build_fingerprints(load_text(file_b), "B", bit_size, shingle_mode)

    # 1. Bandingin tiap kalimat di A sama semua kalimat di B, cari yg jarak Hamming-nya paling kecil
    similar_pairs = []
    hamming_pairwise_count = 0

    for a in fp_a:
        best_match = None
        for b in fp_b:
            dist = hamming_distance(a["decimal"], b["decimal"])
            hamming_pairwise_count += 1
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

    # 2. Gabung fingerprint A + B -> sortir awal, lalu geser kanan (2 >> B) & geser kiri (B << 2)
    combined = fp_a + fp_b
    sorted_initial = sort_and_check_adjacent(combined, key="decimal")
    hamming_sort_count = sum(
        1 for row in sorted_initial if row["adj_hamming"] is not None
    )

    # rotasi kanan 2 bit (2 >> B) + update desimal + sortir ulang
    rotated_right = [
        {
            "doc": item["doc"],
            "id": item["id"],
            "decimal": rotate_right(item["decimal"], shift=2, bit_size=bit_size),
        }
        for item in combined
    ]
    sorted_right = sort_and_check_adjacent(rotated_right, key="decimal")
    hamming_right_count = sum(
        1 for row in sorted_right if row["adj_hamming"] is not None
    )

    # rotasi kiri 2 bit (B << 2) + update desimal + sortir ulang
    rotated_left = [
        {
            "doc": item["doc"],
            "id": item["id"],
            "decimal": rotate_left(item["decimal"], shift=2, bit_size=bit_size),
        }
        for item in combined
    ]
    sorted_left = sort_and_check_adjacent(rotated_left, key="decimal")
    hamming_left_count = sum(
        1 for row in sorted_left if row["adj_hamming"] is not None
    )

    # 2b. Iterasi berulang (Rotate 2-bit kanan -> Sort -> Hitung Hamming terus-menerus)
    # Untuk bit_size=32 dengan geser 2 bit per putaran -> 16 putaran penuh (32 bit)
    total_rounds = max(bit_size // 2, 1)
    current_items = [
        {"doc": item["doc"], "id": item["id"], "decimal": item["decimal"]}
        for item in combined
    ]
    rotation_history = []
    hamming_loop_count = 0
    unique_rotation_pairs = set()

    for r in range(1, total_rounds + 1):
        current_items = [
            {
                "doc": item["doc"],
                "id": item["id"],
                "decimal": rotate_right(item["decimal"], shift=2, bit_size=bit_size),
            }
            for item in current_items
        ]
        sorted_round = sort_and_check_adjacent(current_items, key="decimal")
        round_hamming_calls = sum(
            1 for row in sorted_round if row["adj_hamming"] is not None
        )
        hamming_loop_count += round_hamming_calls

        # cek pasangan bersebelahan lintas dokumen yg jarak Hamming-nya < threshold
        round_matches = []
        for idx in range(1, len(sorted_round)):
            prev_row = sorted_round[idx - 1]
            curr_row = sorted_round[idx]
            h = curr_row["adj_hamming"]
            if h is not None and h < threshold and prev_row["doc"] != curr_row["doc"]:
                pair = tuple(sorted([prev_row["id"], curr_row["id"]]))
                round_matches.append(f"{pair[0]}<->{pair[1]}({h})")
                unique_rotation_pairs.add(pair)

        rotation_history.append({
            "round": r,
            "total_shift": r * 2,
            "hamming_calls": round_hamming_calls,
            "matches": round_matches,
        })

    # hitung berapa pasangan bersebelahan yg jarak Hamming-nya < threshold di tiap tahap
    adj_similar_initial = sum(
        1 for r in sorted_initial if r["adj_hamming"] is not None and r["adj_hamming"] < threshold
    )
    adj_similar_right = sum(
        1 for r in sorted_right if r["adj_hamming"] is not None and r["adj_hamming"] < threshold
    )
    adj_similar_left = sum(
        1 for r in sorted_left if r["adj_hamming"] is not None and r["adj_hamming"] < threshold
    )

    hamming_total_count = (
        hamming_pairwise_count
        + hamming_sort_count
        + hamming_right_count
        + hamming_left_count
        + hamming_loop_count
    )

    # 3. Hitung persentase kemiripan (bonus 5%) berdasarkan kalimat yg jarak Hamming-nya < threshold
    total_sentences = max(len(fp_a), len(fp_b), 1)
    similarity_pct = (len(similar_pairs) / total_sentences) * 100

    if similarity_pct == 100.0:
        status = "DUPLIKAT (Exact Duplicate)"
    elif similarity_pct >= 50.0:
        status = "HAMPIR DUPLIKAT (Near-Duplicate)"
    elif similarity_pct > 0.0:
        status = "SEBAGIAN MIRIP (Kemiripan Rendah-Sedang)"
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
        "sorted_right": sorted_right,
        "sorted_left": sorted_left,
        "rotation_history": rotation_history,
        "unique_rotation_pairs": len(unique_rotation_pairs),
        "adj_similar_initial": adj_similar_initial,
        "adj_similar_right": adj_similar_right,
        "adj_similar_left": adj_similar_left,
        "hamming_pairwise_count": hamming_pairwise_count,
        "hamming_sort_count": hamming_sort_count,
        "hamming_right_count": hamming_right_count,
        "hamming_left_count": hamming_left_count,
        "hamming_loop_count": hamming_loop_count,
        "hamming_total_count": hamming_total_count,
        "similarity_pct": similarity_pct,
        "status": status,
    }


def print_report(result: dict) -> None:
    """
    Kode ini: Formatter output laporan ke terminal (CLI).
    Fungsi  : Mencetak seluruh hasil dari compare_documents() ke terminal dalam format tabel ASCII
              yang rapi: [1] Pasangan Mirip, [2] Sortir Awal, [3] Geser Kanan 2-Bit,
              [4] Geser Kiri 2-Bit, [5] Iterasi Berulang, dan Ringkasan Akhir.
    Param   : result (dict) -> dictionary hasil kembalian compare_documents().
    Return  : None (langsung cetak ke stdout).
    """
    width = 72
    threshold = result["threshold"]

    # header utama + info ringkas dokumen & parameter
    print()
    print("=" * width)
    print("PURWARUPA DETEKSI DUPLIKAT / HAMPIR DUPLIKAT (SIMHASH)".center(width))
    print("=" * width)
    print(f"  Dokumen A      : {result['file_a']} ({len(result['fp_a'])} kalimat)")
    print(f"  Dokumen B      : {result['file_b']} ({len(result['fp_b'])} kalimat)")
    print(
        f"  Konfigurasi    : {result['bit_size']}-bit | Shingle: {result['shingle_mode']} | "
        f"Ambang Hamming: < {threshold}"
    )
    print("-" * width)

    # bagian 1: daftar pasangan kalimat yg lolos ambang Hamming (dibungkus biar ga kepanjangan)
    print(f"\n[1] PASANGAN KALIMAT MIRIP (Hamming < {threshold})")
    if not result["similar_pairs"]:
        print("    (Tidak ada pasangan kalimat yang jarak Hamming-nya di bawah ambang.)")
    else:
        for i, p in enumerate(result["similar_pairs"], start=1):
            label = "IDENTIK" if p["hamming"] == 0 else "MIRIP"
            print(f"    {i}. {p['id_a']} <-> {p['id_b']}  [Hamming = {p['hamming']} | {label}]")
            print(
                textwrap.fill(
                    p["text_a"],
                    width=width,
                    initial_indent="       A: ",
                    subsequent_indent="          ",
                )
            )
            print(
                textwrap.fill(
                    p["text_b"],
                    width=width,
                    initial_indent="       B: ",
                    subsequent_indent="          ",
                )
            )

    # bagian 2-4: tabel sortir awal, setelah geser kanan 2-bit, dan setelah geser kiri 2-bit
    def _print_table(title: str, rows: list[dict]) -> None:
        """Helper internal untuk mencetak tabel ASCII sortir desimal & adjacent Hamming."""
        print(f"\n{title}")
        border = "    +----+------+--------------+-------------+-------------------+"
        print(border)
        print("    | No |  ID  |   Desimal    | Adj Hamming | Keterangan        |")
        print(border)
        for row in rows:
            h = row["adj_hamming"]
            if h is None:
                h_str, note = "-", "-"
            elif h == 0:
                h_str, note = str(h), "IDENTIK"
            elif h < threshold:
                h_str, note = str(h), "MIRIP (< ambang)"
            else:
                h_str, note = str(h), "Beda"
            print(
                f"    | {row['sorted_index']:>2} | {row['id']:<4} | "
                f"{row['decimal']:>12} | {h_str:>11} | {note:<17} |"
            )
        print(border)

    _print_table("[2] TABEL SORTIR AWAL (Berdasarkan Nilai Desimal)", result["sorted_initial"])
    _print_table("[3] TABEL SETELAH GESER KANAN 2-BIT (2 >> B) & SORTIR ULANG", result["sorted_right"])
    _print_table("[4] TABEL SETELAH GESER KIRI 2-BIT (B << 2) & SORTIR ULANG", result["sorted_left"])

    # bagian 5: ringkasan iterasi rotasi berulang (Hamming dihitung terus-menerus tiap putaran)
    rounds = result["rotation_history"]
    print(f"\n[5] ITERASI HAMMING BERULANG ({len(rounds)} Putaran Rotate 2-Bit -> Sort -> Cek Hamming)")
    loop_border = "    +---------+-------------+---------+----------------------------------+"
    print(loop_border)
    print("    | Putaran | Total Geser | Hamming | Pasangan Mirip Bersebelahan      |")
    print(loop_border)
    for item in rounds:
        match_str = ", ".join(item["matches"]) if item["matches"] else "-"
        if len(match_str) > 32:
            match_str = match_str[:29] + "..."
        print(
            f"    | {item['round']:>7} | {item['total_shift']:>7} bit | "
            f"{item['hamming_calls']:>5} x | {match_str:<32} |"
        )
    print(loop_border)

    # ringkasan akhir yg lengkap + indikator geser kanan/kiri + iterasi berulang + persentase kemiripan
    total_a = len(result["fp_a"])
    total_b = len(result["fp_b"])
    identik_count = sum(1 for p in result["similar_pairs"] if p["hamming"] == 0)
    mirip_count = len(result["similar_pairs"]) - identik_count
    total_match = len(result["similar_pairs"])

    print("\n" + "=" * width)
    print("  RINGKASAN HASIL DETEKSI SIMHASH")
    print("-" * width)
    print(f"  Total Kalimat        : Dokumen A = {total_a} kalimat | Dokumen B = {total_b} kalimat")
    print(
        f"  Kalimat Cocok        : {total_match} dari {total_a} kalimat Dokumen A "
        f"(Identik: {identik_count}, Mirip: {mirip_count})"
    )
    print(f"  Total Iterasi Hamming: {result['hamming_total_count']} kali")
    print(
        f"    - Pasangan A vs B  : {result['hamming_pairwise_count']}x"
    )
    print(
        f"    - Sortir Awal      : {result['hamming_sort_count']}x | "
        f"Geser Kanan (1x): {result['hamming_right_count']}x | "
        f"Geser Kiri (1x): {result['hamming_left_count']}x"
    )
    print(
        f"    - Loop Berulang    : {result['hamming_loop_count']}x "
        f"({len(rounds)} putaran, temukan {result['unique_rotation_pairs']} pasangan unik)"
    )
    print("-" * width)
    print("  Indikator Geser Bit (Pasangan Bersebelahan Mirip < Ambang):")
    print(f"    - Sortir Awal (0 bit)   : {result['adj_similar_initial']} pasangan")
    print(f"    - Geser Kanan (2 >> B)  : {result['adj_similar_right']} pasangan")
    print(f"    - Geser Kiri  (B << 2)  : {result['adj_similar_left']} pasangan")
    print("-" * width)
    print(f"  Persentase Kemiripan : {result['similarity_pct']:.2f}%")
    print(f"  Kesimpulan           : {result['status']}")
    print("=" * width)
    print()


def pick_file(files: list[Path], label: str) -> str | None:
    """
    Kode ini: Helper input pilihan file untuk menu interaktif terminal.
    Fungsi  : Meminta user memilih nomor dokumen dari daftar korpus dengan validasi input
              (atau ketik 'q' untuk keluar).
    Param   : files (list[Path]) -> daftar file .txt; label (str) -> 'Dokumen A' / 'Dokumen B'.
    Return  : str | None -> path file yang dipilih, atau None jika user keluar.
    """
    while True:
        choice = input(f"  Pilih nomor {label} (1-{len(files)}, atau 'q' keluar): ").strip().lower()
        if choice == "q":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(files):
            return str(files[int(choice) - 1])
        print(f"  Input ga valid. Masukkan angka 1 sampai {len(files)}.")


def run_interactive_menu(
    bit_size: int,
    threshold: int,
    shingle_mode: str = "unigram",
) -> None:
    """
    Kode ini: Mode menu interaktif CLI saat `python main.py` dijalankan tanpa argumen file.
    Fungsi  : Menampilkan daftar file .txt di folder corpus/, meminta user memilih Dokumen A & B
              lewat nomor, lalu langsung menjalankan compare_documents() & print_report().
    Param   : bit_size (int), threshold (int), shingle_mode (str).
    Return  : None.
    """
    corpus_dir = Path("corpus")
    files = (
        sorted(
            f for f in corpus_dir.iterdir()
            if f.is_file() and f.suffix.lower() in {".txt", ".pdf"}
        )
        if corpus_dir.exists()
        else []
    )
    if len(files) < 2:
        print("Minimal harus ada 2 file (.txt / .pdf) di folder corpus/.")
        return

    while True:
        print("\n" + "=" * 60)
        print("  MENU DEMO SIMHASH (Folder: corpus/)")
        print("=" * 60)
        for i, f in enumerate(files, start=1):
            print(f"  [{i}] {f.name}")
        print("-" * 60)

        file_a = pick_file(files, "Dokumen A")
        if file_a is None:
            break
        file_b = pick_file(files, "Dokumen B")
        if file_b is None:
            break

        result = compare_documents(
            file_a=file_a,
            file_b=file_b,
            bit_size=bit_size,
            threshold=threshold,
            shingle_mode=shingle_mode,
        )
        print_report(result)

        again = input("Bandingkan pasangan lain? (y/n): ").strip().lower()
        if again != "y":
            break


def main() -> None:
    """
    Kode ini: Entry point utama program CLI (`python main.py`).
    Fungsi  : Membaca argumen baris perintah (doc_a, doc_b, --bits, --threshold, --shingle).
              Jika doc_a/doc_b tidak diberikan, otomatis masuk ke menu interaktif;
              jika diberikan, langsung membandingkan kedua file tersebut.
    Return  : None.
    """
    # argumen doc_a & doc_b dibuat opsional biar bisa jalanin `python main.py` aja saat demo
    parser = argparse.ArgumentParser(
        description="Deteksi duplikat / hampir duplikat 2 dokumen dengan SimHash."
    )
    parser.add_argument("doc_a", nargs="?", default=None, help="Path ke file dokumen A (.txt)")
    parser.add_argument("doc_b", nargs="?", default=None, help="Path ke file dokumen B (.txt)")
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
        help="Jenis shingle yang dipakai (default: unigram)",
    )
    args = parser.parse_args()

    # kalo ga masukin path file, langsung buka menu pilih nomor dokumen
    if not args.doc_a or not args.doc_b:
        run_interactive_menu(
            bit_size=args.bits,
            threshold=args.threshold,
            shingle_mode=args.shingle,
        )
        return

    # kalo path file dimasukin manual lewat terminal, langsung bandingin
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
