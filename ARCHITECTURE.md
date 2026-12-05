# ARCHITECTURE.md — Tugas A: Deteksi Duplikat & Hampir Duplikat (SimHash)

> **Aturan Pemeliharaan Dokumen:** File ini adalah *single source of truth* arsitektur project. **Setiap ada perubahan** (penambahan file, perubahan fungsi, perubahan alur/parameter, atau update korpus), perbarui bagian terkait di file ini dan catat di bagian **Riwayat Perubahan** di bawah.

---

## 1. Tujuan Project

Mendeteksi apakah dua dokumen teks (`.txt`) merupakan **duplikat** atau **hampir duplikat** menggunakan algoritma **SimHash** dan **Hamming Distance** (Tugas Pemrograman Akhir A — Forensic Text IT9443).

## 2. Prinsip Desain

- **Sederhana & Tanpa Over-Engineering**: Cukup fungsi-fungsi biasa (`def`) dan tipe data standar (`dict`, `list`, `int`, `str`). Tidak memakai class/framework yang tidak perlu.
- **Zero External Dependencies**: Hanya menggunakan Python Standard Library (`re`, `hashlib`, `collections`, `pathlib`, `argparse`) agar mudah dijalankan di mesin siapa pun tanpa `pip install`.
- **Terstruktur Sesuai Tahap Tugas A**: Setiap modul memetakan tahap yang jelas dari panduan tugas sehingga mudah dibagi antar anggota kelompok.

## 3. Struktur Folder

```text
ForText_Project_v1/
├── ARCHITECTURE.md      # Dokumentasi arsitektur ini (selalu diupdate tiap ada perubahan)
├── ReadMe.txt           # Panduan menjalankan program + NIM & Nama anggota (syarat pengumpulan)
├── main.py              # Entry point CLI: baca 2 file, jalankan alur SimHash, cetak laporan
├── preprocessing.py     # Normalisasi lowercase, segmentasi kalimat (+ ID), tokenisasi & shingles
├── simhash.py           # Hash token b-bit, bobot TF, vektor v, fingerprint, XOR Hamming, rotasi 2-bit & sort
├── corpus/              # Korpus mini (minimal 5 file .txt)
│   ├── doc1.txt         # Contoh awal (siap diganti dengan korpus web kelompok)
│   ├── doc2.txt
│   ├── doc3.txt
│   ├── doc4.txt
│   └── doc5.txt
└── reference/           # Materi kuliah & referensi PDF (tidak ikut dikumpulkan saat arsip akhir)
```

## 4. Alur Data (Pipeline)

```text
doc_a.txt & doc_b.txt
        │
        ▼
[preprocessing.py]
  1. normalize_text()     -> ubah ke huruf kecil (lowercase) & rapikan spasi
  2. segment_sentences()  -> pecah menjadi kalimat + beri ID (A-1, A-2, ..., B-1, ...)
  3. make_shingles()      -> bentuk shingles per kalimat (default: unigram; opsional: bigram / unigram+bigram)
        │
        ▼
[simhash.py]
  4. hash_shingle()       -> hash deterministik (MD5) dipotong menjadi b-bit (default 32-bit)
  5. compute_simhash()    -> hitung TF tiap shingle, akumulasi +TF (bit=1) / -TF (bit=0) ke vektor v,
                             konversi v[i] > 0 -> 1 dan v[i] <= 0 -> 0 menjadi fingerprint b-bit
  6. hamming_distance()   -> hitung jarak Hamming via XOR (fp1 ^ fp2) dan jumlah bit 1
  7. rotate_right()       -> rotasi 2 bit ke kanan (2 >> B) pada b-bit fingerprint
  8. sort_and_check_adjacent() -> sortir nilai desimal kecil ke besar & cek jarak Hamming bersebelahan
        │
        ▼
[main.py]
  9. compare_documents()  -> cocokkan pasangan kalimat (Hamming < threshold),
                             hitung persentase kemiripan (bonus 5%), tentukan status dokumen
 10. print_report()       -> tampilkan hasil ke terminal
```

## 5. Tanggung Jawab Modul

| File | Fungsi Utama | Tanggung Jawab |
| :--- | :--- | :--- |
| `preprocessing.py` | `normalize_text`, `segment_sentences`, `tokenize`, `make_shingles` | Menyiapkan teks mentah menjadi daftar kalimat ber-ID dan shingles. |
| `simhash.py` | `hash_shingle`, `int_to_binary`, `compute_simhash`, `hamming_distance`, `rotate_right`, `sort_and_check_adjacent` | Inti komputasi SimHash, XOR Hamming, rotasi 2-bit, dan pengurutan desimal. |
| `main.py` | `load_text`, `build_fingerprints`, `compare_documents`, `print_report`, `main` | Mengorkestrasi pipeline untuk 2 dokumen dan menyediakan antarmuka CLI. |

## 6. Parameter Konfigurasi (CLI `main.py`)

- `doc_a`, `doc_b`: Path ke 2 file `.txt` yang dibandingkan.
- `--bits`: Dimensi bit vektor SimHash (default: `32`).
- `--threshold`: Nilai ambang jarak Hamming agar kalimat dianggap mirip (default: `6`).
- `--shingle`: Mode shingle: `unigram` (default), `bigram`, atau `unigram+bigram`.

## 7. Riwayat Perubahan (Changelog)

| Tanggal | Versi | Ringkasan Perubahan |
| :--- | :--- | :--- |
| 2026-12-02 | v0.1 | Inisialisasi landasan project Tugas A: `preprocessing.py`, `simhash.py`, `main.py`, 5 dokumen contoh di `corpus/`, `ReadMe.txt`, dan `ARCHITECTURE.md`. |
