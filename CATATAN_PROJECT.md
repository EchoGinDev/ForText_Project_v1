# Catatan Project — Deteksi Duplikat Teks dengan SimHash

## Gambaran singkat

Project ini membandingkan dua dokumen teks `.txt` untuk menemukan kalimat yang
identik atau memiliki fingerprint mirip. Sistem dibuat sebagai tugas Forensic
Text (IT9443) dan dapat dijalankan melalui terminal (CLI) atau antarmuka web
Streamlit.

Analisis dilakukan pada tingkat kalimat, bukan dengan membandingkan seluruh
dokumen sebagai satu string. Kemiripan dihitung berdasarkan fitur kata dan
jarak Hamming; sistem ini tidak memahami makna atau sinonim seperti model
semantik.

## Komponen utama

| File/folder | Peran |
| --- | --- |
| `preprocessing.py` | Mengubah teks menjadi huruf kecil, memisah kalimat, mengambil token, dan membentuk shingle. |
| `simhash.py` | Membuat fingerprint SimHash, menghitung jarak Hamming, merotasi bit, dan mengurutkan fingerprint. |
| `main.py` | Mengorkestrasi analisis, menyediakan menu CLI, menerima parameter, dan mencetak laporan. |
| `app.py` | Menyediakan antarmuka Streamlit untuk memilih atau mengunggah dokumen dan melihat hasil analisis. |
| `.streamlit/config.toml` | Pengaturan tema dasar antarmuka Streamlit. |
| `corpus/` | Lima dokumen contoh untuk mencoba pasangan identik, hampir identik, dan berbeda topik. |
| `requirements.txt` | Daftar dependensi untuk menjalankan antarmuka web. |

Inti pemrosesan menggunakan Python Standard Library. Streamlit diperlukan hanya
untuk antarmuka web; tidak ada database atau layanan backend terpisah.

## Cara kerja

1. **Membaca dokumen**: sistem menerima dua file teks, masing-masing sebagai
   Dokumen A dan Dokumen B.
2. **Preprocessing**: teks dijadikan huruf kecil, spasi dirapikan, lalu kalimat
   dipisahkan berdasarkan tanda titik, tanda seru, atau tanda tanya. Setiap
   kalimat diberi ID seperti `A-1` atau `B-1`.
3. **Membentuk shingle**: setiap kalimat diubah menjadi fitur kata. Mode yang
   tersedia adalah `unigram`, `bigram`, dan `unigram+bigram`.
4. **Membuat fingerprint**: frekuensi tiap shingle dihitung sebagai bobot.
   Shingle di-hash secara deterministik dengan MD5, lalu suaranya dijumlahkan
   pada vektor SimHash sepanjang jumlah bit yang dipilih (default 32 bit).
5. **Membandingkan kalimat**: setiap kalimat A dibandingkan dengan semua
   kalimat B. Jarak Hamming dihitung dengan XOR; pasangan terbaik untuk sebuah
   kalimat A ditandai cocok jika jaraknya **lebih kecil** dari ambang.
6. **Menyusun laporan**: CLI dan Web UI menampilkan pasangan cocok, persentase
   kemiripan, status ringkasan, serta tabel fingerprint yang diurutkan dan
   dianalisis setelah rotasi bit.

### Cara membaca hasil

- Jarak Hamming `0` berarti fingerprint kedua kalimat sama; jarak lebih kecil
  berarti fingerprint lebih mirip.
- Ambang bersifat eksklusif: dengan nilai default `6`, jarak `0` sampai `5`
  dianggap cocok.
- Persentase dihitung sebagai jumlah pasangan kalimat cocok dibagi jumlah
  kalimat yang lebih besar di antara kedua dokumen. Satu kalimat B dapat menjadi
  pasangan terbaik bagi lebih dari satu kalimat A; pencocokan bukan pasangan
  satu-ke-satu.
- Label status merupakan ringkasan berdasarkan persentase tersebut, bukan
  bukti bahwa keseluruhan file identik secara byte atau makna.
- Tabel sortir dan rotasi kanan/kiri membantu melihat kedekatan fingerprint
  setelah pengurutan ulang. Tabel tersebut merupakan analisis tambahan; daftar
  pasangan utama dan persentase dihitung dari perbandingan langsung A terhadap
  B.

## Menjalankan project

Jalankan perintah dari folder utama project.

### CLI

```powershell
python main.py
```

Perintah tersebut membuka menu untuk memilih dua file dari `corpus/`. Untuk
menentukan file dan parameter secara langsung:

```powershell
python main.py corpus\doc1_asli.txt corpus\doc3_hampir_duplikat_ringan.txt --bits 32 --threshold 6 --shingle unigram
```

Opsi shingle yang tersedia: `unigram`, `bigram`, atau `unigram+bigram`.

### Web UI

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Di Web UI, pengguna dapat memilih dokumen korpus atau mengunggah file teks,
mengatur parameter analisis, dan melihat laporan melalui browser.

## Keterbatasan yang perlu diketahui

- Hanya menerima teks biasa (`.txt`); PDF atau DOCX belum diekstrak secara
  langsung.
- Pemisahan kalimat memakai tanda baca sederhana, sehingga singkatan dapat
  terpotong secara keliru.
- Perbandingan dilakukan untuk dua dokumen setiap kali, bukan pencarian massal.
- SimHash berbasis fitur kata tidak memahami sinonim, konteks, atau perubahan
  makna; hasil juga dipengaruhi mode shingle, jumlah bit, dan ambang Hamming.
