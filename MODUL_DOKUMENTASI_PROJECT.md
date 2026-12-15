# Modul Dokumentasi Teknis Project
## Deteksi Duplikat & Hampir Duplikat Dokumen Teks Menggunakan SimHash

**Mata Kuliah:** Forensic Text (IT9443) — Tugas Pemrograman Akhir A  
**Status Implementasi:** ~98% – 100% (Siap Demo & Pengumpulan UAS — kode CLI & Web UI, korpus 5 dokumen penuh, identitas anggota, dan PPT sudah lengkap; tersisa pengarsipan `.zip`/`.rar` ke eclass)  
**Anggota Kelompok:**
- `71200581` — Dewangga Yuka Pratama
- `71230992` — Andriano Kurniawan Ladjeba
- `71241116` — Putra Eka Setiawan

---

## 1. Gambaran Umum

### 1.1 Tujuan, Fungsi, dan Masalah yang Diselesaikan
Dalam dunia digital dan forensik teks, sering ditemukan dua dokumen atau artikel yang tampak berbeda sekilas, tetapi sebenarnya merupakan salinan persis (*exact duplicate*) atau hasil modifikasi ringan seperti penggantian beberapa kata (*near-duplicate*). Membandingkan dua dokumen kata per kata secara manual sangat lambat dan tidak efektif ketika ada sedikit perubahan susunan atau sinonim.

Project ini dibangun untuk menyelesaikan masalah tersebut dengan cara **membandingkan dua dokumen teks (`.txt`) secara otomatis pada level kalimat** menggunakan algoritma **SimHash** dan **Hamming Distance**. Sistem akan menentukan kalimat mana saja yang identik atau mirip, menghitung persentase kemiripan dokumen, serta memberikan kesimpulan status duplikasi.

### 1.2 Teknologi, Framework, Library, dan Tools
Project ini dirancang ringan dan minim dependensi eksternal:

| Komponen | Jenis | Fungsi dalam Project |
| :--- | :--- | :--- |
| **Python 3.10+** | Bahasa Pemrograman | Bahasa utama seluruh modul (menggunakan `int.bit_count()` yang tersedia mulai Python 3.10). |
| **Python Standard Library** (`re`, `hashlib`, `collections.Counter`, `argparse`, `pathlib`, `textwrap`, `tempfile`, `html`) | Library Bawaan | Menangani seluruh logika inti (normalisasi regex, hash MD5, hitung TF, CLI argumen, baca file lintas OS, format tabel, file sementara upload, serta *HTML escaping* tabel UI). |
| **Streamlit** (`requirements.txt` & `.streamlit/config.toml`) | Framework Web UI | Membangun antarmuka web interaktif (`app.py`) dengan dukungan **Light & Dark Mode** serta tema presentasi kontras tinggi. |
| **Git** | Version Control | Melacak riwayat perubahan kode dan dokumentasi. |

> **Catatan Eksplisit:** Project ini **tidak menggunakan database (SQL/NoSQL)** dan **tidak menggunakan REST API / server backend terpisah**. Seluruh data dibaca langsung dari file `.txt` lokal dan diproses di memori (*in-memory*).

### 1.3 Gambaran Umum Cara Kerja Sistem
Secara sederhana, sistem bekerja dalam 4 langkah besar:
1. **Pembersihan & Pemecahan Teks:** Kedua dokumen diubah ke huruf kecil, dipecah menjadi kalimat ber-ID (`A-1`, `B-1`, dst.), lalu dipecah menjadi potongan kata (*shingles*).
2. **Pembuatan Sidik Jari (*Fingerprint* SimHash):** Setiap kalimat diubah menjadi angka biner sepanjang `b` bit (default `32`-bit) berdasarkan hash tiap shingle dan bobot frekuensinya (*Term Frequency* / TF).
3. **Pengukuran Kemiripan & Rotasi Bit:** Sistem membandingkan sidik jari antar kalimat menggunakan operasi XOR (*Hamming Distance*), mengurutkan nilai desimalnya, serta melakukan rotasi 2-bit ke kanan (`2 >> B`), ke kiri (`B << 2`), dan putaran berulang untuk mendeteksi pasangan mirip yang bersebelahan.
4. **Pelaporan:** Hasil ditampilkan melalui Terminal (CLI) atau Web UI (Streamlit) lengkap dengan persentase kemiripan dan kesimpulan.

---

## 2. Arsitektur Sistem

### 2.1 Diagram Arsitektur

```mermaid
flowchart LR
    subgraph Input["Sumber Data (File Lokal)"]
        CORPUS["Folder corpus/*.txt"]
        UPLOAD["Upload File .txt (Browser)"]
    end

    subgraph Presentation["Layer Antarmuka (Frontend / CLI)"]
        CLI["main.py (CLI)<br/>Argumen & Menu Interaktif"]
        WEB["app.py (Streamlit Web UI)<br/>6 Tab + Mode Presentasi"]
    end

    subgraph Core["Layer Logika Inti (In-Memory Processing)"]
        ORCH["main.py<br/>compare_documents() & build_fingerprints()"]
        PREP["preprocessing.py<br/>Normalisasi, Segmentasi, Shingles"]
        SIM["simhash.py<br/>Hash MD5, SimHash, XOR Hamming, Rotasi & Sortir"]
    end

    CORPUS --> CLI
    CORPUS --> WEB
    UPLOAD --> WEB

    CLI --> ORCH
    WEB -->|Import langsung fungsi Python| ORCH

    ORCH --> PREP
    ORCH --> SIM
    PREP -->|Daftar Shingles| SIM
    SIM -->|Fingerprint & Jarak Hamming| ORCH
    ORCH -->|Dictionary Hasil Analisis| CLI
    ORCH -->|Dictionary Hasil Analisis| WEB
```

### 2.2 Penjelasan Komponen & Aliran Data
- **Layer Antarmuka (`main.py` CLI & `app.py` Web UI):** Bertugas menerima input pengguna (2 file `.txt`, dimensi bit, ambang Hamming, mode shingle) dan menampilkan hasil. `app.py` tidak menduplikasi logika algoritma, melainkan langsung mengimpor `compare_documents()` dari `main.py`.
- **Layer Orkestrasi (`main.py`):** Menjadi penghubung antara `preprocessing.py` dan `simhash.py`, menggabungkan seluruh hasil perhitungan ke dalam satu objek `dict` terstruktur.
- **Layer Preprocessing (`preprocessing.py`):** Mengubah teks mentah menjadi daftar kalimat ber-ID dan *shingles*.
- **Layer Komputasi SimHash (`simhash.py`):** Melakukan seluruh operasi matematika dan *bitwise* (hash, vektor bobot TF, XOR Hamming, rotasi bit, dan pengurutan desimal).
- **Penyimpanan Data:** Berbasis file statis (`.txt`) di folder `corpus/` atau file sementara (`tempfile`) saat pengguna mengunggah file lewat Streamlit. Tidak ada database maupun endpoint API.

---

## 3. Struktur Project

```text
ForText_Project_v1/
├── main.py                                  # [File Utama / CLI & Orkestrator] Pipeline utama + antarmuka terminal
├── app.py                                   # [Web UI] Antarmuka web interaktif Streamlit (Light & Dark Mode)
├── .streamlit/                              # [Konfigurasi UI] Tema terang & kontras tinggi untuk presentasi
│   └── config.toml
├── preprocessing.py                         # [Modul Layanan] Normalisasi teks, segmentasi kalimat, tokenisasi & shingles
├── simhash.py                               # [Modul Inti] Algoritma SimHash, XOR Hamming, rotasi 2-bit & sortir
├── requirements.txt                         # [Konfigurasi] Daftar dependensi eksternal (`streamlit`)
├── ReadMe.txt                               # [Dokumentasi Pengumpulan] Panduan jalankan program + NIM/Nama kelompok
├── ARCHITECTURE.md                          # [Dokumentasi Teknis] Arsitektur & changelog versi v0.1–v0.25
├── WORKFLOW_SISTEM.md                       # [Dokumentasi Alur] Diagram alur & rumus iterasi Hamming
├── MODUL_DOKUMENTASI_PROJECT.md             # [Dokumentasi Lengkap] Modul dokumentasi ini
├── CATATAN_PROJECT.md                       # [Catatan Ringkas] Tujuan, cara kerja, penggunaan, dan batasan project
├── Presentasi_Purwarupa_TugasA_SimHash.pptx # [Pendukung] Slide presentasi 8 slide
├── TugasPemrogramanAkhirForTex26.pdf        # [Referensi Tugas] Panduan resmi tugas pemrograman akhir
├── .gitignore                               # [Konfigurasi Git] Mengabaikan __pycache__/, backup/, dll.
├── corpus/                                  # [Data Korpus] 5 file artikel penuh .txt untuk pengujian & pengumpulan
│   ├── doc1_asli.txt
│   ├── doc2_duplikat_persis.txt
│   ├── doc3_hampir_duplikat_ringan.txt
│   ├── doc4_hampir_duplikat_sedang.txt
│   └── doc5_berbeda_topik.txt
└── reference/                               # [Referensi Kuliah] Materi PDF mata kuliah (tidak ikut arsip akhir)
```

---

## 4. Analisis dan Penjelasan Source Code

### 4.1 `preprocessing.py` — Pengolahan Teks Awal
- **Tanggung Jawab:** Menyiapkan teks mentah agar seragam dan siap dihitung oleh SimHash.
- **Hubungan:** Dipanggil oleh `build_fingerprints()` di `main.py`.
- **Fungsi Utama:**
  - `normalize_text(text)`: Mengubah semua huruf ke *lowercase* dan mengganti spasi/baris baru berlebih menjadi satu spasi tunggal agar perbedaan huruf kapital atau spasi tidak dianggap perbedaan isi.
  - `segment_sentences(text, doc_prefix)`: Memecah teks berdasarkan tanda akhir kalimat (`.`, `!`, `?`) diikuti spasi, lalu memberi ID unik (`A-1`, `A-2`, ..., `B-1`, ...).
  - `tokenize(sentence)`: Mengekstrak kata alfanumerik (`\b\w+\b`) sehingga tanda baca tidak mengganggu perhitungan kemiripan.
  - `make_shingles(sentence, mode="unigram")`: Membentuk potongan fitur sesuai mode:

```python
tokens = tokenize(sentence)
if mode == "unigram":
    return tokens

bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]

if mode == "bigram":
    return bigrams if bigrams else tokens
if mode == "unigram+bigram":
    return tokens + bigrams
```
**Mengapa bekerja demikian:** Mode `bigram` menangkap konteks urutan 2 kata berdekatan, sedangkan fallback `if bigrams else tokens` mencegah error/hasil kosong pada kalimat yang hanya terdiri dari 1 kata.

---

### 4.2 `simhash.py` — Inti Algoritma SimHash & Hamming Distance
- **Tanggung Jawab:** Menjalankan seluruh komputasi sidik jari (*fingerprint*), jarak Hamming, rotasi bit, dan pengurutan.
- **Hubungan:** Dipanggil oleh `build_fingerprints()` dan `compare_documents()` di `main.py`.
- **Fungsi Utama:**
  - `hash_shingle(shingle, bit_size=32)`: Menggunakan `hashlib.md5` lalu dipotong dengan bitmask `(1 << bit_size) - 1`. **Mengapa MD5, bukan `hash()` bawaan Python?** Karena `hash()` bawaan Python bersifat acak (*randomized seed*) setiap kali program dijalankan ulang, sedangkan MD5 deterministik sehingga hasil selalu konsisten.
  - `int_to_binary(value, bit_size=32)`: Mengubah angka desimal menjadi string biner dengan panjang pas `bit_size` (menambah `0` di depan jika kurang).
  - `compute_simhash(shingles, bit_size=32)`: Inti algoritma SimHash:

```python
tf_counts = Counter(shingles)
vector = [0] * bit_size

for shingle, weight in tf_counts.items():
    h = hash_shingle(shingle, bit_size)
    bits = int_to_binary(h, bit_size)
    for i, bit in enumerate(bits):
        if bit == "1":
            vector[i] += weight
        else:
            vector[i] -= weight

fingerprint_bits = "".join("1" if val > 0 else "0" for val in vector)
return int(fingerprint_bits, 2)
```
**Bagaimana cara kerjanya:** Setiap shingle "memberi suara" pada tiap posisi bit sesuai bobot kemunculannya (`weight` = TF). Jika bit hash-nya `1`, suara ditambahkan (`+weight`); jika `0`, dikurangkan (`-weight`). Di akhir, posisi bit yang total suaranya positif menjadi `1`, sisanya `0`. Karena sifat penjumlahan vektor ini, kalimat yang hanya berbeda 1–2 kata akan menghasilkan fingerprint yang hanya berbeda di sedikit bit.

  - `hamming_distance(fp1, fp2)`: Menghitung `(fp1 ^ fp2).bit_count()`. Operasi XOR (`^`) menghasilkan bit `1` hanya pada posisi yang berbeda, lalu `.bit_count()` menghitung jumlah bit `1` tersebut.
  - `rotate_right(value, shift=2, bit_size=32)` & `rotate_left(...)`: Melakukan *circular bit shift* (bit yang keluar di satu ujung masuk kembali di ujung berlawanan). Tujuannya mengubah nilai desimal agar saat disortir ulang, pasangan kalimat mirip yang awalnya berjauhan di daftar urut bisa bertemu bersebelahan—**tanpa mengubah jarak Hamming aslinya**.
  - `sort_and_check_adjacent(records, key="decimal")`: Mengurutkan fingerprint dari desimal terkecil ke terbesar, memperbarui `sorted_index`, dan menghitung jarak Hamming tiap baris dengan 1 baris tepat di atasnya (`adj_hamming`).

---

### 4.3 `main.py` — Orkestrator Pipeline & Antarmuka CLI
- **Tanggung Jawab:** Menggabungkan `preprocessing.py` dan `simhash.py`, menghitung statistik/bonus persentase, serta menyediakan antarmuka terminal (argumen CLI & menu interaktif).
- **Hubungan:** Mengimpor `preprocessing.py` dan `simhash.py`; diimpor oleh `app.py`.
- **Fungsi Utama:**
  - `load_text(filepath)`: Membaca file `.txt` dengan encoding UTF-8 lewat `pathlib.Path`.
  - `build_fingerprints(text, doc_prefix, bit_size, shingle_mode)`: Mengubah 1 dokumen menjadi daftar dictionary berisi `doc`, `id`, `text`, `decimal`, dan `binary` untuk tiap kalimat.
  - `compare_documents(file_a, file_b, bit_size=32, threshold=6, shingle_mode="unigram")`:
    1. Membandingkan setiap kalimat Dokumen A dengan semua kalimat Dokumen B (`N_A × N_B` iterasi) untuk mencari pasangan dengan jarak Hamming terkecil yang `< threshold`.
    2. Menggabungkan A+B lalu menjalankan `sort_and_check_adjacent()` pada: data awal, hasil `rotate_right` (2-bit), hasil `rotate_left` (2-bit), serta **loop rotasi berulang** sebanyak `bit_size // 2` putaran (misal 16 putaran untuk 32-bit).
    3. Menghitung **Persentase Kemiripan** = `(jumlah_kalimat_cocok / max(len(fp_a), len(fp_b), 1)) * 100` dan menentukan status (`DUPLIKAT`, `HAMPIR DUPLIKAT`, `SEBAGIAN MIRIP`, atau `TIDAK DUPLIKAT`).
  - `print_report(result)`: Mencetak laporan lengkap ke terminal dengan tabel ASCII (`[1]`–`[5]`) dan ringkasan akhir.
  - `pick_file()`, `run_interactive_menu()`, `main()`: Mengatur input CLI (`--bits`, `--threshold`, `--shingle`) atau membuka menu pilih nomor dokumen secara otomatis jika path file tidak diberikan.

---

### 4.4 `app.py` — Antarmuka Web Interaktif (Streamlit — Light & Dark Mode)
- **Tanggung Jawab:** Menyajikan seluruh hasil dari `compare_documents()` secara visual, bersih, dan nyaman dilihat di proyektor saat presentasi.
- **Hubungan:** Mengimpor `compare_documents` dari `main.py` dan menggunakan tema dasar di `.streamlit/config.toml`.
- **Fungsi Utama:**
  - `get_corpus_files()`: Membaca daftar file `.txt` di folder `corpus/` untuk dropdown.
  - `save_uploaded_temp(uploaded_file)`: Menyimpan file `.txt` hasil upload pengguna ke file sementara agar bisa dibaca oleh `compare_documents()`.
  - `get_verdict_style(result, dark_mode=False)`: Menentukan warna aksen, background lembut, dan deskripsi singkat pada banner kesimpulan agar kontras di Light Mode maupun Dark Mode.
  - `build_sorted_table_rows(rows, threshold)`: Memformat data tabel sortir desimal (`No`, `ID`, `Desimal`, `Adj Hamming`, `Keterangan`).
  - `render_styled_table(rows, right_align_cols, mono_cols)`: Merender tabel HTML rapi yang 100% mengikuti tema Light & Dark Mode (baris selang-seling, angka rata kanan berfont monospace `Consolas`, serta badge warna `IDENTIK` / `MIRIP`).
  - `inject_presentation_css(dark_mode=False)`: Menyeragamkan font (`Segoe UI` & `Consolas`) serta mengatur warna latar, top bar, sidebar, dropdown, tombol primary, alert box, kartu metrik, tab pill, dan textarea untuk kedua mode tema.
  - `render_app()`: Merender sidebar (toggle **Mode Gelap** + pengaturan bit, threshold, dan mode shingle), kartu pemilih dokumen, banner kesimpulan + *progress bar*, 4 kartu KPI, 2 kartu tabel ringkasan (*Rincian Iterasi Hamming* & *Indikator Geser Bit*), serta 6 tab analisis (termasuk perbandingan kalimat A vs B berdampingan dan *toggle* **Tampilkan semua bagian sekaligus** untuk mode presentasi).

---

## 5. Alur Kerja Sistem

```mermaid
sequenceDiagram
    actor User as Pengguna
    participant UI as CLI (main.py) / Web UI (app.py)
    participant Core as compare_documents()
    participant Prep as preprocessing.py
    participant Sim as simhash.py

    User->>UI: Pilih Dokumen A & B + Atur Parameter (bits, threshold, shingle)
    UI->>Core: Panggil compare_documents(file_a, file_b, ...)
    Core->>Prep: normalize_text() -> segment_sentences() -> make_shingles()
    Prep-->>Core: Daftar kalimat ber-ID & shingles
    Core->>Sim: hash_shingle() & compute_simhash() per kalimat
    Sim-->>Core: Fingerprint b-bit (desimal & biner)
    Core->>Sim: hamming_distance() (A vs B)
    Core->>Sim: sort_and_check_adjacent() (Awal, Geser Kanan, Geser Kiri, Loop b//2)
    Sim-->>Core: Tabel terurut & pasangan bersebelahan
    Core-->>UI: Return dict hasil (pasangan mirip, tabel, iterasi, %, status)
    UI-->>User: Tampilkan Metrik, Ringkasan, & Tabel [1]–[6]
```

---

## 6. Contoh Penggunaan & Analogi Sederhana

### Analogi untuk Orang Awam
Bayangkan setiap kalimat adalah **seorang siswa** dan setiap kata di dalamnya adalah **ciri fisik** (tinggi, warna baju, kacamata, dll.).
- **SimHash** merangkum seluruh ciri fisik siswa itu menjadi sebuah **kode sidik jari 32 angka (0 dan 1)**. Jika dua kalimat hanya beda 1 kata (misal *"tubuh"* vs *"badan"*), sidik jarinya hampir sama persis—hanya beda 1 angka dari 32 angka.
- **Hamming Distance** adalah cara menghitung **berapa banyak angka yang berbeda** di antara dua sidik jari tersebut. Jika perbedaannya kecil (`< 6`), kedua kalimat dianggap **MIRIP**; jika `0`, berarti **IDENTIK**.
- **Rotasi 2-Bit & Sortir** ibarat **memutar posisi angka sidik jari lalu mengurutkan ulang barisan siswa** berkali-kali. Kadang dua siswa yang mirip berdiri berjauhan karena angka paling depannya kebetulan berbeda; dengan memutar angka ke kanan 2 langkah lalu mengurutkan ulang, keduanya bisa berdiri bersebelahan sehingga cepat terdeteksi.

### Skenario Penggunaan Nyata (Sesuai Kode)
**Skenario:** Membandingkan `corpus/doc1_asli.txt` (8 kalimat) dengan `corpus/doc3_hampir_duplikat_ringan.txt` (8 kalimat) menggunakan pengaturan default (`32`-bit, threshold `< 6`, shingle `unigram`):
1. Jalankan di terminal:
   ```bash
   python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt
   ```
2. **Hasil Nyata:**
   - Ditemukan **3 kalimat cocok**: `A-2 <-> B-2` (Hamming = `1`, MIRIP), `A-3 <-> B-3` (Hamming = `3`, MIRIP), dan `A-4 <-> B-4` (Hamming = `0`, IDENTIK).
   - Total iterasi Hamming = **349 kali** (`64x` pasangan A vs B, `15x` sortir awal, `15x` geser kanan, `15x` geser kiri, dan `240x` loop 16 putaran).
   - Persentase Kemiripan = **37.50%** (`SEBAGIAN MIRIP`).
   - Jika dijalankan dengan `--shingle unigram+bigram`, persentase kemiripan naik menjadi **75.00%** (`HAMPIR DUPLIKAT`).

---

## 7. Fitur Utama

| No | Fitur | Fungsi & Cara Penggunaan | Komponen Terlibat | Input → Output |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Deteksi SimHash & Hamming Distance** | Menghitung fingerprint kalimat & jarak Hamming via XOR. | `preprocessing.py`, `simhash.py`, `main.py` | 2 file `.txt` → Daftar pasangan kalimat identik/mirip. |
| 2 | **Pilihan Mode Shingle** | Memilih fitur `unigram`, `bigram`, atau `unigram+bigram` via `--shingle` (CLI) atau dropdown sidebar (Web UI). | `preprocessing.py`, `main.py`, `app.py` | Teks kalimat + mode → Daftar shingles & fingerprint. |
| 3 | **Rotasi 2-Bit & Loop Iterasi Penuh** | Geser kanan (`2 >> B`), geser kiri (`B << 2`), sortir ulang, dan loop `bit_size // 2` putaran. | `simhash.py`, `main.py`, `app.py` | Fingerprint A+B → Tabel `[2]`, `[3]`, `[4]`, `[5]` & indikator geser bit. |
| 4 | **Persentase Kemiripan & Klasifikasi (Bonus 5%)** | Menghitung rasio kalimat cocok terhadap total kalimat + status duplikasi otomatis. | `main.py`, `app.py` | Jumlah kalimat cocok → Persentase (`%`) & label status. |
| 5 | **Menu Interaktif CLI** | Memilih dokumen dari `corpus/` lewat angka tanpa mengetik path (`python main.py`). | `main.py` (`pick_file`, `run_interactive_menu`) | Pilihan nomor dokumen → Laporan tabel ASCII di terminal. |
| 6 | **Antarmuka Web Streamlit (Light & Dark Mode)** | Upload/pilih file, atur parameter, toggle Mode Gelap/Terang, lihat banner kesimpulan + progress bar, 2 tabel ringkasan, 6 tab hasil (tabel HTML konsisten tema), atau mode presentasi. | `app.py`, `.streamlit/config.toml` | Interaksi browser → Kartu KPI, tabel HTML, perbandingan kalimat A vs B berdampingan. |

---

## 8. Instalasi dan Konfigurasi

### 8.1 Kebutuhan Lingkungan & Dependensi
- **Python:** versi **3.10 atau lebih baru** (wajib karena menggunakan `int.bit_count()`).
- **Dependensi Eksternal:**
  - Mode CLI (`main.py`): **Tidak memerlukan library eksternal** (100% Python Standard Library).
  - Mode Web UI (`app.py`): Memerlukan `streamlit` (tercantum di `requirements.txt`).
- **Database / File `.env`:** Tidak ada. Tidak diperlukan konfigurasi database maupun variabel lingkungan khusus.

### 8.2 Perintah Instalasi
```bash
pip install -r requirements.txt
```

### 8.3 Cara Menjalankan Aplikasi
- **Mode Web UI (Streamlit):**
  ```bash
  streamlit run app.py
  ```
- **Mode CLI Interaktif (pilih nomor dokumen dari `corpus/`):**
  ```bash
  python main.py
  ```
- **Mode CLI Langsung dengan Argumen:**
  ```bash
  python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt --bits 32 --threshold 6 --shingle unigram+bigram
  ```

### 8.4 Cara Menguji Aplikasi
Project ini tidak memiliki suite unit test formal (`pytest`/`unittest`), sehingga pengujian dilakukan melalui verifikasi kompilasi dan eksekusi langsung terhadap korpus contoh:
```bash
# 1. Cek sintaks seluruh file Python
python -m py_compile preprocessing.py simhash.py main.py app.py

# 2. Uji perbandingan pada ketiga mode shingle
python main.py corpus/doc1_asli.txt corpus/doc2_duplikat_persis.txt
python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt --shingle bigram
python main.py corpus/doc1_asli.txt corpus/doc5_berbeda_topik.txt --shingle unigram+bigram
```

---

## 9. Kesimpulan

Project ini mengimplementasikan sistem deteksi duplikat dan hampir duplikat dokumen teks berbasis **SimHash** dan **Hamming Distance** dengan arsitektur modular yang bersih (`preprocessing.py` → `simhash.py` → `main.py` → `app.py`). Seluruh logika inti berjalan 100% menggunakan Python Standard Library dan dibagikan langsung ke antarmuka CLI maupun Web UI Streamlit tanpa duplikasi kode.

### Keunggulan
- **Ringan & Mudah Dijalankan:** Inti algoritma tidak bergantung pada library berat, database, atau server terpisah.
- **Transparan untuk Demo/Analisis:** Menampilkan seluruh tahapan secara rinci (pasangan kalimat mirip, tabel sortir awal, geser kanan/kiri 2-bit, loop iterasi berulang, hingga total iterasi Hamming).
- **Fleksibel:** Mendukung CLI interaktif, CLI argumen, dan Web UI dengan pilihan dimensi bit, ambang Hamming, serta 3 mode shingle (`unigram`, `bigram`, `unigram+bigram`).

### Keterbatasan
- **Segmentasi Kalimat Sederhana:** Pemecahan kalimat menggunakan regex tanda baca akhir (`.`, `!`, `?`), sehingga singkatan seperti *"Dr."* atau *"Rp."* berpotensi terpotong jika muncul di dokumen nyata.
- **Perbandingan 1-ke-1 (2 Dokumen):** Saat ini sistem membandingkan 2 dokumen sekaligus, belum mendukung pencarian massal (*batch*) terhadap ribuan dokumen sekaligus.
- **Format Input Mendukung `.txt` & `.pdf`:** File `.txt` dibaca langsung dengan UTF-8 dan file `.pdf` diekstrak teksnya via `pypdf` (belum mendukung `.docx` atau PDF hasil scan gambar tanpa OCR).
- **Pengemasan Akhir eclass:** Tinggal mengarsipkan file `.py`, `ReadMe.txt`, `requirements.txt`, `.streamlit/`, dan `corpus/` ke format `.zip`/`.rar` (tanpa `reference/`, `backup/`, dan `persiapan_corpus/`).
