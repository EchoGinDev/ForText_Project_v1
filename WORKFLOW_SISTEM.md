# WORKFLOW SISTEM — Deteksi Duplikat & Hampir Duplikat (SimHash)

Dokumen ini menjelaskan alur kerja (*workflow*) sistem **Tugas A (Forensic Text IT9443)** dari input 2 dokumen teks (`.txt`) sampai menghasilkan laporan kemiripan, baik lewat **CLI (`main.py`)** maupun **Web UI (`app.py`)**.

---

## 1. Diagram Alur Sistem (End-to-End)

```mermaid
flowchart TD
    A["Input 2 Dokumen (.txt)<br/>Dokumen A & Dokumen B"] --> B{"Mode Eksekusi"}
    B -->|Terminal CLI| C["main.py<br/>Argumen: doc_a, doc_b, --bits, --threshold"]
    B -->|Web UI Streamlit| D["app.py<br/>Pilih dari corpus/ atau Upload .txt"]

    C --> E["1. Normalisasi Teks<br/>preprocessing.normalize_text()"]
    D --> E

    E --> F["2. Segmentasi Kalimat + ID<br/>preprocessing.segment_sentences()<br/>(A-1..A-n, B-1..B-m)"]
    F --> G["3. Bentuk Shingles (Unigram)<br/>preprocessing.make_shingles()"]
    G --> H["4. Hash MD5 b-bit + Bobot TF<br/>simhash.hash_shingle() & compute_simhash()"]
    H --> I["5. Fingerprint Kalimat (b-bit)<br/>v[i] > 0 -> 1 | v[i] <= 0 -> 0"]

    I --> J["6A. Perbandingan Berpasangan A vs B<br/>simhash.hamming_distance() via XOR<br/>(+ hitung jumlah iterasi)"]
    I --> K["6B. Gabung A+B & Sortir Desimal Awal<br/>simhash.sort_and_check_adjacent()<br/>(+ hitung Adj Hamming)"]

    J --> L["Filter Pasangan Mirip<br/>Hamming < threshold"]
    K --> M["Tabel Sortir Awal<br/>(No, ID, Desimal, Adj Hamming, Status)"]

    I --> O["6C. Rotasi 2-Bit (2 >> B & B << 2)<br/>+ Loop Berulang (b // 2 Putaran)<br/>simhash.rotate_right() & rotate_left()"]
    L --> P["7. Persentase Kemiripan (Bonus 5%)<br/>& Kesimpulan Status Duplikat"]

    M --> N["8. Output Laporan Lengkap (CLI & Web UI)<br/>Ringkasan + Iterasi + Tabel [1]-[5]"]
    O --> N
    P --> N
```

---

## 2. Penjelasan Tahap demi Tahap

### Tahap 1 — Input & Konfigurasi
- Pengguna memilih 2 dokumen `.txt` (**Dokumen A** dan **Dokumen B**) serta mengatur parameter:
  - `bit_size` (default: `32` bit)
  - `threshold` ambang jarak Hamming (default: `< 6`)
- Bisa dijalankan lewat:
  - **CLI**: `python main.py corpus/doc1_asli.txt corpus/doc3_hampir_duplikat_ringan.txt`
  - **Web UI**: `streamlit run app.py`

### Tahap 2 — Preprocessing (`preprocessing.py`)
1. **Normalisasi (`normalize_text`)**: mengubah seluruh huruf menjadi huruf kecil (*lowercase*) dan merapikan spasi/baris baru berlebih.
2. **Segmentasi Kalimat (`segment_sentences`)**: memecah teks berdasarkan tanda akhir kalimat (`.`, `!`, `?`) lalu memberi ID unik tiap kalimat (`A-1`, `A-2`, ..., `B-1`, `B-2`, ...).
3. **Shingles (`make_shingles`)**: memecah setiap kalimat menjadi daftar token kata (`unigram`). *(Opsi `bigram` dan `unigram+bigram` disiapkan untuk versi final).*

### Tahap 3 — Pembentukan Fingerprint SimHash (`simhash.py`)
Untuk setiap kalimat:
1. **Hitung TF**: hitung frekuensi kemunculan tiap token sebagai bobot.
2. **Hash Deterministik (`hash_shingle`)**: ubah setiap token menjadi hash MD5 lalu potong menjadi `b`-bit (default `32`-bit) agar nilainya selalu konsisten setiap kali dijalankan.
3. **Akumulasi Vektor `v` (`compute_simhash`)**:
   - Inisialisasi vektor `v = [0, 0, ..., 0]` sepanjang `b`.
   - Untuk setiap token dan bobot `TF`-nya: jika bit hash ke-`i` adalah `1`, tambahkan `+TF` ke `v[i]`; jika `0`, kurangkan `-TF` dari `v[i]`.
4. **Konversi ke Fingerprint**:
   - Jika `v[i] > 0` → bit ke-`i` = `1`.
   - Jika `v[i] <= 0` → bit ke-`i` = `0`.
   - Hasil akhir disimpan dalam bentuk **biner `b`-bit** dan **desimal**.

### Tahap 4 — Perhitungan Jarak Hamming (`simhash.py` & `main.py`)
Jarak Hamming dihitung dengan operasi bitwise **XOR** (`fp1 ^ fp2`) lalu menghitung jumlah bit `1` (*popcount*).

Pada versi terbaru, perhitungan Hamming dilakukan di beberapa tahap:
1. **Perbandingan Berpasangan (Dokumen A vs Dokumen B)**:
   - Setiap kalimat di Dokumen A dibandingkan dengan semua kalimat di Dokumen B (`jumlah_A × jumlah_B` iterasi).
   - Pasangan dengan jarak Hamming terkecil dan `< threshold` dicatat sebagai **kalimat mirip** (`0` = `IDENTIK`, `1..threshold-1` = `MIRIP`).
2. **Sortir Desimal Awal (`sort_and_check_adjacent`)**:
   - Semua fingerprint dari Dokumen A dan B digabung, diurutkan dari nilai desimal terkecil ke terbesar, lalu dihitung **Adjacent Hamming** antara tiap baris dengan 1 baris di atasnya (`(jumlah_A + jumlah_B) - 1` iterasi).
3. **Rotasi 2-Bit Kanan (`2 >> B`), Kiri (`B << 2`), & Loop Berulang**:
   - Geser kanan 2-bit (`rotate_right`) dan geser kiri 2-bit (`rotate_left`), masing-masing disortir ulang dan dihitung Adjacent Hamming-nya.
   - Iterasi rotasi berulang sebanyak `bit_size // 2` putaran (`16` putaran untuk `32`-bit) untuk memantau pasangan mirip yang bersebelahan di tiap putaran.

### Tahap 5 — Output & Ringkasan (`main.py` & `app.py`)
- **CLI (`main.py`)** dan **Web UI (`app.py`)** kini menampilkan informasi yang sinkron:
  1. Daftar pasangan kalimat mirip (`Hamming < threshold`).
  2. Tabel sortir desimal awal (`[2]`).
  3. Tabel setelah geser kanan 2-bit `2 >> B` (`[3]`) dan geser kiri 2-bit `B << 2` (`[4]`).
  4. Tabel iterasi Hamming berulang selama `bit_size // 2` putaran (`[5]`).
  5. Ringkasan hasil: total kalimat, jumlah kalimat cocok (identik vs mirip), **total iterasi Hamming** beserta rincian tiap tahap, indikator geser bit, serta **Persentase Kemiripan (bonus 5%)** & kesimpulan status (*Duplikat*, *Hampir Duplikat*, *Sebagian Mirip*, atau *Tidak Duplikat*).
- **Web UI (`app.py`)** menyajikannya secara interaktif melalui kartu metrik, expander ringkasan iterasi/geser bit, dan 6 tab (termasuk tab `[6] Isi Dokumen A & B`).

---

## 3. Contoh Singkat Alur Data (Ilustrasi)

Misal kalimat `A-1` dan `B-1` hanya berbeda 1 kata (`tubuh` vs `badan`):
1. Normalisasi & unigram menghasilkan daftar token yang hampir sama persis.
2. Vektor `v` hasil penjumlahan bobot `TF` antara `A-1` dan `B-1` hampir identik, hanya berbeda di 1 posisi bit.
3. Saat di-XOR: `hamming_distance(fp_A1, fp_B1) = 1`.
4. Karena `1 < 6` (ambang Hamming), sistem menandai `A-1 <-> B-1` sebagai **MIRIP**.

---

## 4. Rincian Jumlah Iterasi di Setiap Tahap

Misalkan:
- $N_A$ = jumlah kalimat di **Dokumen A**
- $N_B$ = jumlah kalimat di **Dokumen B**
- $k$ = jumlah kata unik (*shingles*) dalam 1 kalimat
- $b$ = dimensi bit SimHash (default `32` bit)

| Tahap | Rumus Jumlah Iterasi | Contoh Nyata ($N_A = 8,\; N_B = 8,\; b = 32$) |
| :--- | :--- | :--- |
| **1. Segmentasi & Shingles** | $N_A + N_B$ kalimat | $8 + 8 = \mathbf{16\text{ kali}}$ |
| **2. Pembentukan Vektor SimHash** | $(N_A + N_B) \times k \times b$ operasi bit | Misal rata-rata $k = 10$ kata unik → $16 \times 10 \times 32 = \mathbf{5.120\text{ operasi bit}}$ |
| **3. Hamming Berpasangan (A vs B)** | $N_A \times N_B$ kali | $8 \times 8 = \mathbf{64\text{ kali}}$ pemanggilan `hamming_distance()` |
| **4. Hamming Sortir Desimal Awal** | $(N_A + N_B) - 1$ kali | $(8 + 8) - 1 = \mathbf{15\text{ kali}}$ pemanggilan `hamming_distance()` |
| **Total Iterasi Hamming (Purwarupa)** | $(N_A \times N_B) + (N_A + N_B - 1)$ | $64 + 15 = \mathbf{79\text{ kali}}$ |

**Catatan untuk kasus berbeda jumlah kalimat** (misal `doc1_asli.txt` 8 kalimat vs `doc5_berbeda_topik.txt` 7 kalimat):
- Hamming Berpasangan (A vs B): $8 \times 7 = \mathbf{56\text{ kali}}$
- Hamming Sortir Awal: $(8 + 7) - 1 = \mathbf{14\text{ kali}}$
- Total Iterasi Hamming: $56 + 14 = \mathbf{70\text{ kali}}$

*(Di versi final UAS nanti, setelah ditambah 1 kali tahap **2-bit shift kanan (`2 >> B`) + sortir ulang**, akan ada tambahan $(N_A + N_B) - 1$ kali perhitungan Adjacent Hamming lagi.)*

---

## 5. Sisa Rencana Menuju Versi Final UAS (~10%)

1. **Opsi Shingle**: mengaktifkan pilihan `bigram` dan `unigram+bigram` di `preprocessing.py`.
2. **Korpus Web Asli**: mengganti 5 file contoh di `corpus/` dengan minimal 5 dokumen `.txt` asli dari situs web.
3. **Administrasi Pengumpulan**: melengkapi NIM & Nama anggota di `ReadMe.txt` lalu mengarsipkan project (`.zip`/`.rar`).
