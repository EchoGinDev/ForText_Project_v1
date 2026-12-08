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
- Tidak memerlukan library eksternal (pure Python standard library).

------------------------------------------------------------
STRUKTUR FILE
------------------------------------------------------------
- main.py          : Program utama (CLI) purwarupa untuk membandingkan 2 dokumen.
- preprocessing.py : Normalisasi teks, segmentasi kalimat, dan shingles unigram.
- simhash.py       : Perhitungan SimHash, jarak Hamming (XOR), dan sortir desimal awal.
- corpus/          : Folder korpus mini (minimal 5 dokumen .txt).
- ARCHITECTURE.md  : Dokumentasi arsitektur project.

------------------------------------------------------------
CARA MENJALANKAN PROGRAM
------------------------------------------------------------
Buka terminal di folder project ini, lalu jalankan:

1. Perbandingan standar (32-bit, unigram, threshold Hamming < 6):
   python main.py corpus/doc1.txt corpus/doc2.txt

2. Membandingkan dokumen hampir duplikat:
   python main.py corpus/doc1.txt corpus/doc3.txt

3. Membandingkan dokumen berbeda:
   python main.py corpus/doc1.txt corpus/doc5.txt

4. Dengan parameter kustom (--bits, --threshold):
   python main.py corpus/doc1.txt corpus/doc3.txt --bits 32 --threshold 8

------------------------------------------------------------
CATATAN PURWARUPA (~71%)
------------------------------------------------------------
- Fitur lanjutan (2-bit shift kanan 2 >> B + sortir ulang,
  persentase kemiripan bonus 5%, dan opsi bigram) sedang
  disiapkan untuk versi final UAS.
- File doc1.txt s.d. doc5.txt di folder corpus/ masih contoh
  awal untuk pengujian dan akan diganti minimal 5 dokumen .txt
  dari situs web sebelum pengumpulan akhir.
