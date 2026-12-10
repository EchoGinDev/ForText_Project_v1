============================================================
TUGAS PEMROGRAMAN AKHIR - FORENSIC TEXT (IT9443)
Tugas A: Purwarupa Deteksi Duplikat / Hampir Duplikat (SimHash)
============================================================

Anggota Kelompok:
1. [NIM Anggota 1] - [Nama Lengkap Anggota 1]
2. [NIM Anggota 2] - [Nama Lengkap Anggota 2]
3. [NIM Anggota 3] - [Nama Lengkap Anggota 3]
(Silakan lengkapi sesuai anggota kelompok)

------------------------------------------------------------
PRASYARAT
------------------------------------------------------------
- Python 3.10 atau lebih baru.
- Mode CLI (main.py): tidak memerlukan library eksternal.
- Mode Web UI (app.py): perlu install Streamlit (`pip install -r requirements.txt`).

------------------------------------------------------------
STRUKTUR FILE
------------------------------------------------------------
- app.py           : Antarmuka web sederhana (Streamlit) untuk demo purwarupa.
- main.py          : Program utama (CLI) purwarupa untuk membandingkan 2 dokumen.
- preprocessing.py : Normalisasi teks, segmentasi kalimat, dan shingles unigram.
- simhash.py       : Perhitungan SimHash, jarak Hamming (XOR), dan sortir desimal awal.
- corpus/          : Folder korpus mini (minimal 5 dokumen .txt).
- requirements.txt : Dependensi untuk antarmuka Streamlit.
- ARCHITECTURE.md  : Dokumentasi arsitektur project.

------------------------------------------------------------
CARA MENJALANKAN PROGRAM
------------------------------------------------------------
Buka terminal di folder project ini:

[A] Mode Web UI (Streamlit — paling mudah saat demo):
    pip install -r requirements.txt
    streamlit run app.py

[B] Mode Terminal (CLI):
    1. Mode menu interaktif (paling simpel, tinggal pilih nomor dokumen):
       python main.py

    2. Atau langsung ketik path file (opsional):
       python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt

    3. Parameter kustom (--bits, --threshold):
       python main.py --bits 32 --threshold 8

------------------------------------------------------------
CATATAN PURWARUPA (~71%)
------------------------------------------------------------
- Fitur lanjutan (2-bit shift kanan 2 >> B + sortir ulang,
  persentase kemiripan bonus 5%, dan opsi bigram) sedang
  disiapkan untuk versi final UAS.
- File doc1.txt s.d. doc5.txt di folder corpus/ masih contoh
  awal untuk pengujian dan akan diganti minimal 5 dokumen .txt
  dari situs web sebelum pengumpulan akhir.
