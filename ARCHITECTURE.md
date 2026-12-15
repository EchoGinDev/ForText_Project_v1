# ARCHITECTURE.md — Tugas A: Deteksi Duplikat & Hampir Duplikat (SimHash)

> **Aturan Pemeliharaan Dokumen:** File ini adalah *single source of truth* arsitektur project. **Setiap ada perubahan** (penambahan file, perubahan fungsi, perubahan alur/parameter, atau update korpus), perbarui bagian terkait di file ini dan catat di bagian **Riwayat Perubahan** di bawah.

---

## 1. Tujuan & Status Project

Mendeteksi apakah dua dokumen teks (`.txt`) merupakan **duplikat** atau **hampir duplikat** menggunakan algoritma **SimHash** dan **Hamming Distance** (Tugas Pemrograman Akhir A — Forensic Text IT9443).

- **Status saat ini:** **~98% – 100% (Siap Demo & Pengumpulan UAS)** — seluruh fitur teknis Tugas A (shingle `unigram`/`bigram`/`unigram+bigram`, SimHash `b`-bit, rotasi 2-bit kanan/kiri, loop iterasi berulang, dan bonus 5%), 5 dokumen korpus `.txt` final, UI presentasi Streamlit, `ReadMe.txt` (NIM & Nama), dan PPT 8 slide sudah lengkap. Tinggal mengarsipkan `.zip`/`.rar` saat pengumpulan ke eclass.
- **Backup versi awal:** Tersimpan di folder `backup/` (diabaikan di `.gitignore`).

## 2. Prinsip Desain

- **Sederhana & Tanpa Over-Engineering**: Cukup fungsi-fungsi biasa (`def`) dan tipe data standar (`dict`, `list`, `int`, `str`). Tidak memakai class/framework yang tidak perlu.
- **Minim Dependensi**: Inti algoritma (`preprocessing.py`, `simhash.py`, `main.py`) 100% Python Standard Library; antarmuka web opsional (`app.py`) hanya membutuhkan `streamlit`.
- **Terstruktur Sesuai Tahap Tugas A**: Setiap modul memetakan tahap yang jelas dari panduan tugas sehingga mudah dibagi antar anggota kelompok.

## 3. Struktur Folder

```text
ForText_Project_v1/
├── ARCHITECTURE.md      # Dokumentasi arsitektur ini (selalu diupdate tiap ada perubahan)
├── WORKFLOW_SISTEM.md   # Diagram dan penjelasan alur kerja sistem end-to-end
├── ReadMe.txt           # Panduan menjalankan program + NIM & Nama anggota (syarat pengumpulan)
├── CATATAN_PROJECT.md   # Catatan ringkas tujuan, cara kerja, penggunaan, dan batasan project
├── main.py              # Entry point CLI purwarupa: baca 2 file, jalankan SimHash, cetak laporan
├── app.py               # Antarmuka web sederhana (Streamlit) yang rapi untuk presentasi
├── .streamlit/          # Konfigurasi tema terang & kontras tinggi untuk presentasi
│   └── config.toml      # Palet hijau akademis & background bersih
├── requirements.txt     # Daftar dependensi untuk antarmuka Streamlit (`streamlit`)
├── preprocessing.py     # Normalisasi lowercase, segmentasi kalimat (+ ID), tokenisasi & unigram
├── simhash.py           # Hash token b-bit, bobot TF, vektor v, fingerprint, XOR Hamming & sort awal
├── backup/              # Backup versi lengkap sebelum di-nerf ke purwarupa (~71%)
├── corpus/              # Korpus mini (minimal 5 file .txt)
│   ├── doc1.txt         # Contoh awal (siap diganti dengan korpus web kelompok)
│   ├── doc2.txt
│   ├── doc3.txt
│   ├── doc4.txt
│   └── doc5.txt
└── reference/           # Materi kuliah & referensi PDF (tidak ikut dikumpulkan saat arsip akhir)
```

## 4. Alur Data (Pipeline Purwarupa)

```text
doc_a.txt & doc_b.txt
        │
        ▼
[preprocessing.py]
  1. normalize_text()     -> ubah ke huruf kecil (lowercase) & rapikan spasi
  2. segment_sentences()  -> pecah menjadi kalimat + beri ID (A-1, A-2, ..., B-1, ...)
  3. make_shingles()      -> bentuk shingles unigram per kalimat (TODO: tambah opsi bigram)
        │
        ▼
[simhash.py]
  4. hash_shingle()       -> hash deterministik (MD5) dipotong menjadi b-bit (default 32-bit)
  5. compute_simhash()    -> hitung TF tiap shingle, akumulasi +TF (bit=1) / -TF (bit=0) ke vektor v,
                             konversi v[i] > 0 -> 1 dan v[i] <= 0 -> 0 menjadi fingerprint b-bit
  6. hamming_distance()   -> hitung jarak Hamming via XOR (fp1 ^ fp2) dan jumlah bit 1
  7. sort_and_check_adjacent() -> sortir nilai desimal awal kecil ke besar & cek Hamming bersebelahan
  8. rotate_right()       -> [TODO - Versi Final] rotasi 2 bit ke kanan (2 >> B) & sortir ulang
        │
        ▼
[main.py]
  9. compare_documents()  -> cocokkan pasangan kalimat (Hamming < threshold)
                             ([TODO - Versi Final] persentase kemiripan bonus 5% & klasifikasi otomatis)
 10. print_report()       -> tampilkan hasil purwarupa ke terminal
```

## 5. Tanggung Jawab Modul

| File | Fungsi Utama | Tanggung Jawab |
| :--- | :--- | :--- |
| `preprocessing.py` | `normalize_text`, `segment_sentences`, `tokenize`, `make_shingles` | Menyiapkan teks mentah menjadi daftar kalimat ber-ID dan shingles unigram. |
| `simhash.py` | `hash_shingle`, `int_to_binary`, `compute_simhash`, `hamming_distance`, `rotate_right`, `rotate_left`, `sort_and_check_adjacent` | Inti komputasi SimHash, XOR Hamming, rotasi 2-bit kanan (`2 >> B`) & kiri (`B << 2`), dan pengurutan desimal. |
| `main.py` | `load_text`, `build_fingerprints`, `compare_documents`, `print_report`, `pick_file`, `run_interactive_menu`, `main` | Mengorkestrasi pipeline SimHash untuk 2 dokumen (mendukung menu interaktif pilih angka & argumen CLI, lengkap dengan rotasi 2-bit, loop iterasi, dan persentase kemiripan). |
| `app.py` | `get_corpus_files`, `save_uploaded_temp`, `get_verdict_style`, `build_sorted_table_rows`, `inject_presentation_css`, `render_app` | Antarmuka web Streamlit yang rapi dan nyaman untuk presentasi (hero header, banner kesimpulan + progress bar, kartu KPI, 2 tabel ringkasan, dan 6 tab analisis). |

## 6. Parameter Konfigurasi (CLI `main.py`)

- `doc_a`, `doc_b`: Path ke 2 file `.txt` yang dibandingkan.
- `--bits`: Dimensi bit vektor SimHash (default: `32`).
- `--threshold`: Nilai ambang jarak Hamming agar kalimat dianggap mirip (default: `6`).
- `--shingle`: Mode shingle (`unigram`, `bigram`, atau `unigram+bigram`; default: `unigram`).

## 7. Sisa Pekerjaan Menuju Pengumpulan Akhir (~2%)

- [x] Implementasi penuh `rotate_right()` (2-bit shift kanan `2 >> B`), `rotate_left()` (`B << 2`), & loop iterasi rotasi berulang.
- [x] Perhitungan persentase kemiripan (bonus 5%) & klasifikasi status duplikat otomatis.
- [x] Sinkronisasi Web UI (`app.py`) dengan seluruh output CLI terbaru (`main.py`) + tema presentasi `.streamlit/config.toml`.
- [x] Opsi shingle `bigram` / `unigram+bigram` di `preprocessing.py`, `main.py`, dan `app.py`.
- [x] Memperbarui 5 dokumen korpus `.txt` di `corpus/` dengan teks artikel penuh.
- [x] Melengkapi NIM & Nama anggota di `ReadMe.txt` dan Slide 1 PPT.
- [ ] Mengarsipkan project (`.zip`/`.rar`, tanpa `reference/`, `backup/`, dan `persiapan_corpus/`) untuk diunggah ke eclass.

## 8. Riwayat Perubahan (Changelog)

| Tanggal | Versi | Ringkasan Perubahan |
| :--- | :--- | :--- |
| 2026-12-02 | v0.1 | Inisialisasi landasan project Tugas A: `preprocessing.py`, `simhash.py`, `main.py`, 5 dokumen contoh di `corpus/`, `ReadMe.txt`, dan `ARCHITECTURE.md`. |
| 2026-12-09 | v0.2 | Menambahkan docstring (tujuan, parameter, return) dan komentar penjelasan inline pada seluruh fungsi di `preprocessing.py`, `simhash.py`, dan `main.py`. |
| 2026-12-09 | v0.3 | Menyesuaikan gaya bahasa komentar dan docstring di `preprocessing.py`, `simhash.py`, dan `main.py` ke idiolek santai-ringkas pengguna. |
| 2026-12-09 | v0.4 | Membuat folder `backup/` untuk versi lengkap dan menyesuaikan kode aktif ke versi purwarupa (~71%) untuk demo minggu ke-15 (`rotate_right`, bonus 5%, dan opsi bigram dijadikan `# TODO`). |
| 2026-12-09 | v0.5 | Menambahkan `.gitignore` untuk mengabaikan `__pycache__/`, `tempCodeRunnerFile.py`, dan `backup/` sebelum commit ke GitHub. |
| 2026-12-09 | v0.6 | Merapikan format tampilan output CLI di `print_report()` (`main.py`) dengan tabel ASCII, perataan angka, label status, dan *text wrapping* kalimat panjang. |
| 2026-12-09 | v0.7 | Menambahkan slide presentasi purwarupa 8 slide (`Presentasi_Purwarupa_TugasA_SimHash.pptx`). |
| 2026-12-09 | v0.8 | Memperjelas blok `RINGKASAN HASIL PURWARUPA` di `main.py` (rincian total kalimat, jumlah identik vs mirip, indikasi sementara, dan daftar TODO per baris). |
| 2026-12-09 | v0.9 | Menambahkan antarmuka web sederhana berbasis Streamlit (`app.py` + `requirements.txt`) yang memanggil langsung `compare_documents()` dari `main.py` untuk mempermudah demo. |
| 2026-12-09 | v0.10 | Menambahkan indikator jumlah pengulangan/iterasi perhitungan Hamming distance (pasangan A vs B, sortir awal, dan total) pada output CLI `main.py`. |
| 2026-12-09 | v0.11 | Menambahkan dokumentasi alur kerja sistem (`WORKFLOW_SISTEM.md`) lengkap dengan diagram Mermaid dan contoh alur data. |
| 2026-12-09 | v0.12 | Menambahkan tabel rincian jumlah iterasi (rumus + contoh angka nyata) di `WORKFLOW_SISTEM.md`. |
| 2026-12-09 | v0.13 | Menambahkan menu interaktif pilih nomor dokumen (`pick_file` & `run_interactive_menu`) di `main.py` agar demo CLI cukup menjalankan `python main.py` tanpa mengetik path file manual. |
| 2026-12-09 | v0.14 | Mengaktifkan indikator **Persentase Kemiripan (%)** dan **Kesimpulan** status duplikat di `main.py` (CLI) dan `app.py` (Streamlit). |
| 2026-12-09 | v0.15 | Mengaktifkan rotasi bit `rotate_right()` (`2 >> B`) dan `rotate_left()` (`B << 2`) di `simhash.py`, serta menambahkan tabel & indikator geser kanan/kiri di hasil output `main.py`. |
| 2026-12-09 | v0.16 | Membuat ulang `Presentasi_Purwarupa_TugasA_SimHash.pptx` (8 slide) agar sinkron dengan fitur terbaru (rotasi kanan/kiri, indikator iterasi, bonus 5%, CLI menu interaktif, dan Streamlit UI). |
| 2026-12-09 | v0.17 | Menambahkan iterasi rotasi berulang (`Rotate 2-bit -> Sort -> Hitung Hamming` terus-menerus selama `bit_size // 2` putaran) dan tabel `[5]` di `main.py`. |
| 2026-12-14 | v0.18 | Sinkronisasi Web UI (`app.py`) dengan seluruh fitur CLI terbaru (`sorted_right`, `sorted_left`, `rotation_history`, ringkasan iterasi Hamming & indikator geser bit) serta pembaruan status dokumentasi (~90%). |
| 2026-12-14 | v0.19 | Menambahkan opsi shingle `bigram` dan `unigram+bigram` di `preprocessing.py`, `main.py` (`--shingle`), dan `app.py` (dropdown Mode Shingle) serta memperbarui status project (~95%). |
| 2026-12-15 | v0.20 | Merapikan tampilan UI Streamlit (`app.py`) + tema `.streamlit/config.toml` agar lebih lega, kontras tinggi, mudah dipahami, dan nyaman dilihat saat presentasi (hero banner, verdict card + progress bar, 2 kartu tabel ringkasan, dan perbandingan kalimat A vs B berdampingan). |
| 2026-12-15 | v0.21 | Melengkapi NIM & Nama anggota kelompok (Dewangga Yuka Pratama, Andriano Kurniawan Ladjeba, Putra Eka Setiawan) di `ReadMe.txt` dan Slide 1 `Presentasi_Purwarupa_TugasA_SimHash.pptx`. |
| 2026-12-15 | v0.22 | Memperbarui status project ke ~98%–100% setelah pembaruan 5 dokumen korpus penuh di `corpus/` dan kelengkapan identitas anggota; siap commit GitHub & pengarsipan eclass. |
| 2026-12-15 | v0.23 | Menambahkan toggle **Mode Gelap (Dark Mode)** di sidebar `app.py` dengan palet warna kontras tinggi untuk semua kartu, tab, badge, dan banner kesimpulan. |
| 2026-12-15 | v0.24 | Audit menyeluruh konsistensi Light & Dark Mode di `app.py`: mengganti tabel kanvas ke `render_styled_table()` HTML agar 100% mengikuti tema, menyeragamkan font (`Segoe UI` & `Consolas`), memperbaiki kontras header bar, selectbox, tombol primary, alert box, metric delta, dan disabled textarea. |
| 2026-12-15 | v0.25 | Memperbarui `MODUL_DOKUMENTASI_PROJECT.md` agar sinkron dengan UI Light/Dark Mode (`app.py` & `.streamlit/config.toml`), identitas anggota kelompok, dan status akhir project (~98%–100%). |
| 2026-12-15 | v0.26 | Menambahkan slide presentasi versi singkat 4 slide (`Presentasi_Singkat_4Slide_TugasA_SimHash.pptx`) dengan identitas anggota lengkap. |
| 2026-12-15 | v0.27 | Menambahkan dukungan input file `.pdf` (via `pypdf`) pada `load_text()` di `main.py`, menu interaktif CLI, dropdown & uploader `app.py`, serta `requirements.txt`. |
| 2026-12-15 | v0.28 | Menambahkan `README.md` (panduan lengkap menjalankan project untuk GitHub) dan menyinkronkan catatan fitur di `ReadMe.txt`. |
| 2026-12-15 | v0.26 | Menambahkan `CATATAN_PROJECT.md` sebagai penjelasan ringkas tujuan, pipeline, penggunaan, interpretasi hasil, dan keterbatasan project. |
