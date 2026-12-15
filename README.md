# Deteksi Duplikat & Hampir Duplikat Dokumen (SimHash)

**Tugas Pemrograman Akhir A — Forensic Text (IT9443)**  
Prodi Informatika, Fakultas Teknologi Informasi — Universitas Kristen Duta Wacana

## Anggota Kelompok
| NIM | Nama Lengkap |
| :--- | :--- |
| `71200581` | Dewangga Yuka Pratama |
| `71230992` | Andriano Kurniawan Ladjeba |
| `71241116` | Putra Eka Setiawan |

---

## Ringkasan Project
Program Python untuk membandingkan 2 dokumen (`.txt` atau `.pdf`) pada level kalimat menggunakan algoritma **SimHash** dan **Hamming Distance (XOR)**, dilengkapi rotasi 2-bit kanan (`2 >> B`), rotasi 2-bit kiri (`B << 2`), loop iterasi berulang (`b // 2` putaran), serta perhitungan **persentase kemiripan (bonus 5%)**.

Tersedia dalam **2 mode**:
- **Web UI (`app.py`)** berbasis Streamlit (mendukung **Light Mode & Dark Mode**, upload/pilih `.txt` & `.pdf`, serta 6 tab hasil).
- **Terminal / CLI (`main.py`)** dengan menu interaktif pilih nomor dokumen maupun argumen langsung.

---

## Prasyarat
- **Python 3.10** atau lebih baru (menggunakan `int.bit_count()`).
- Untuk **Mode CLI pada file `.txt`**: tidak perlu install library eksternal (100% Python Standard Library).
- Untuk **Mode Web UI (`app.py`)** dan **input file `.pdf`**: install dependensi di `requirements.txt` (`streamlit`, `pypdf`).

---

## Instalasi Dependensi
Buka terminal (PowerShell / CMD / VS Code Terminal) di folder project ini, lalu jalankan:

```bash
pip install -r requirements.txt
```

---

## Cara Menjalankan Program

### 1. Mode Web UI (Streamlit — Direkomendasikan untuk Demo)
1. Buka terminal (PowerShell / CMD / VS Code Terminal) di folder project ini.
2. Install dependensi terlebih dahulu (cukup sekali di awal):
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan antarmuka Web UI Streamlit:
   ```bash
   streamlit run app.py
   ```
   *(Jika muncul error `streamlit is not recognized`, jalankan dengan:)*
   ```bash
   python -m streamlit run app.py
   ```
4. Browser akan terbuka otomatis di `http://localhost:8501`.
5. Cara menggunakan Web UI:
   - Atur **Mode Gelap (Dark Mode)**, **Dimensi Bit (`16`/`32`/`64`)**, **Ambang Hamming**, dan **Mode Shingle (`unigram`/`bigram`/`unigram+bigram`)** di sidebar kiri.
   - Pilih sumber dokumen (**Folder `corpus/`** atau **Upload `.txt` / `.pdf`**) untuk Dokumen A dan Dokumen B.
   - Klik tombol **Bandingkan** untuk melihat kesimpulan, persentase kemiripan, metrik, dan 6 tab detail analisis (tersedia juga toggle *Tampilkan semua bagian sekaligus* untuk presentasi).
6. Tekan `Ctrl + C` di terminal untuk menghentikan server.

### 2. Mode Terminal / CLI Interaktif (Paling Simpel di Terminal)
```bash
python main.py
```
Program akan menampilkan daftar file di folder `corpus/` — cukup ketik nomor dokumen (misal `1` lalu `2`) tanpa perlu mengetik path file secara manual.

### 3. Mode Terminal / CLI Langsung dengan Argumen
```bash
# Bandingkan 2 file .txt dengan konfigurasi default (32-bit, threshold < 6, unigram)
python main.py corpus/doc1_asli.txt corpus/doc2_duplikat_persis.txt

# Bandingkan dengan parameter kustom
python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt --bits 32 --threshold 6 --shingle unigram+bigram

# Bandingkan file .pdf
python main.py dokumen_a.pdf dokumen_b.pdf

# Melihat seluruh opsi CLI
python main.py --help
```

### Parameter CLI yang Tersedia
| Argumen | Default | Keterangan |
| :--- | :---: | :--- |
| `doc_a`, `doc_b` | *(opsional)* | Path ke 2 file `.txt` / `.pdf`. Jika dikosongkan, membuka menu interaktif. |
| `--bits` | `32` | Dimensi bit fingerprint SimHash (`16`, `32`, atau `64`). |
| `--threshold` | `6` | Nilai ambang jarak Hamming (`Hamming < threshold` dianggap mirip). |
| `--shingle` | `unigram` | Mode shingle: `unigram`, `bigram`, atau `unigram+bigram`. |

---

## Struktur Project
```text
ForText_Project_v1/
├── app.py                        # Antarmuka Web UI (Streamlit, Light & Dark Mode)
├── main.py                       # Program utama CLI & orkestrator pipeline SimHash
├── preprocessing.py              # Normalisasi lowercase, segmentasi kalimat (+ ID), & shingles
├── simhash.py                    # Hash MD5 b-bit, bobot TF, XOR Hamming, rotasi 2-bit & sortir
├── requirements.txt              # Dependensi (streamlit, pypdf)
├── .streamlit/config.toml        # Konfigurasi tema presentasi Streamlit
├── corpus/                       # Korpus mini (5 file .txt; mendukung juga .pdf)
├── ReadMe.txt                    # Panduan pengumpulan eclass (NIM & Nama kelompok)
├── ARCHITECTURE.md               # Dokumentasi arsitektur & changelog project
├── WORKFLOW_SISTEM.md            # Diagram alur & rincian iterasi Hamming
└── MODUL_DOKUMENTASI_PROJECT.md  # Modul dokumentasi teknis lengkap
```
