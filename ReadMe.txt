============================================================
TUGAS PEMROGRAMAN AKHIR - FORENSIC TEXT (IT9443)
Tugas A: Deteksi Duplikat / Hampir Duplikat (SimHash)
============================================================

Anggota Kelompok:
1. 71200581 - Dewangga Yuka Pratama
2. 71230992 - Andriano Kurniawan Ladjeba
3. 71241116 - Putra Eka Setiawan

------------------------------------------------------------
PRASYARAT
------------------------------------------------------------
- Python 3.10 atau lebih baru.
- Mode CLI (main.py): untuk file .txt tidak memerlukan library eksternal; untuk file .pdf memerlukan `pypdf`.
- Mode Web UI (app.py): perlu install dependensi (`pip install -r requirements.txt`).

------------------------------------------------------------
STRUKTUR FILE
------------------------------------------------------------
- app.py           : Antarmuka web (Streamlit) untuk demo & inspeksi hasil SimHash.
- main.py          : Program utama (CLI) untuk membandingkan 2 dokumen.
- preprocessing.py : Normalisasi teks, segmentasi kalimat, dan shingles unigram.
- simhash.py       : Perhitungan SimHash, jarak Hamming (XOR), rotasi 2-bit, dan sortir desimal.
- corpus/          : Folder korpus mini (minimal 5 dokumen .txt; mendukung juga file .pdf).
- requirements.txt : Dependensi untuk antarmuka Streamlit.
- ARCHITECTURE.md  : Dokumentasi arsitektur project.
- WORKFLOW_SISTEM.md : Diagram dan alur kerja sistem end-to-end.

------------------------------------------------------------
CARA MENJALANKAN PROGRAM
------------------------------------------------------------
Buka terminal di folder project ini:

[A] Mode Web UI (Streamlit — paling mudah & nyaman saat demo):
    1. Buka terminal (PowerShell / CMD) di folder project ini.
    2. Install dependensi (cukup sekali di awal):
       pip install -r requirements.txt
    3. Jalankan aplikasi Web UI Streamlit:
       streamlit run app.py
       (Jika perintah `streamlit` tidak dikenali, gunakan:)
       python -m streamlit run app.py
    4. Browser akan terbuka otomatis di http://localhost:8501.
    5. Di tampilan Web UI:
       - Atur Mode Gelap (Light/Dark Mode), Dimensi Bit (16/32/64),
         Ambang Hamming, dan Mode Shingle di sidebar kiri.
       - Pilih 2 dokumen dari folder corpus/ atau upload file .txt/.pdf.
       - Klik tombol "Bandingkan" untuk melihat hasil & 6 tab analisis.
    6. Tekan Ctrl + C di terminal untuk menghentikan server.

[B] Mode Terminal (CLI):
    1. Mode menu interaktif (paling simpel, tinggal pilih nomor dokumen):
       python main.py

    2. Atau langsung ketik path file (opsional):
       python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt

    3. Parameter kustom (--bits, --threshold, --shingle):
       python main.py --bits 32 --threshold 8 --shingle bigram
       python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt --shingle unigram+bigram

------------------------------------------------------------
CATATAN FITUR AKTIF
------------------------------------------------------------
- Mendukung input file .txt dan .pdf (di folder corpus/ maupun upload).
- Fitur aktif di CLI (main.py) & Web UI (app.py):
  Shingle unigram/bigram/unigram+bigram, SimHash b-bit, jarak
  Hamming (XOR), sortir desimal awal, rotasi 2-bit kanan (2 >> B)
  & kiri (B << 2), loop iterasi berulang (b // 2 putaran),
  persentase kemiripan (bonus 5%), serta Light/Dark Mode di Web UI.
