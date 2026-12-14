"""
simhash.py
Inti perhitungan SimHash & Hamming Distance (dibuat simple aja):
- Hash token jadi nilai b-bit yg konsisten
- Hitung bobot TF terus masukin ke vektor v
- Bentuk fingerprint b-bit
- Hitung jarak Hamming pake XOR
- Rotasi 2 bit ke kanan (2 >> B) + sort nilai desimal
"""

from collections import Counter
import hashlib


def hash_shingle(shingle: str, bit_size: int = 32) -> int:
    """
    Kode ini: Tahap hashing token/shingle (Poin 7 & 9 Tugas A).
    Fungsi  : Mengubah 1 string shingle menjadi nilai hash desimal b-bit yang deterministik
              (selalu sama tiap kali program dijalankan) menggunakan MD5 lalu dipotong ke bit_size.
    Param   : shingle (str) -> kata/frasa shingle; bit_size (int) -> panjang bit (default 32).
    Return  : int -> nilai hash desimal sepanjang bit_size bit.
    """
    # pake MD5 biar hasilnya tetap konsisten (ga berubah-ubah kaya hash() bawaan Python)
    digest = hashlib.md5(shingle.encode("utf-8")).hexdigest()
    # potong hasil hash biar pas sesuai panjang bit_size
    mask = (1 << bit_size) - 1
    return int(digest, 16) & mask


def int_to_binary(value: int, bit_size: int = 32) -> str:
    """
    Kode ini: Helper konversi desimal ke biner b-bit (Poin 9 Tugas A).
    Fungsi  : Mengubah angka hash/fingerprint desimal menjadi string biner dengan panjang
              tepat bit_size (menambahkan leading zero '0' di depan jika kurang).
    Param   : value (int) -> nilai desimal; bit_size (int) -> panjang bit target.
    Return  : str -> representasi biner (contoh: '0101...').
    """
    # tambahin angka 0 di depan kalo panjang binernya masih kurang dari bit_size
    return format(value, f"0{bit_size}b")


def compute_simhash(shingles: list[str], bit_size: int = 32) -> int:
    """
    Kode ini: Inti algoritma SimHash untuk 1 kalimat (Poin 8, 10, & 11 Tugas A).
    Fungsi  : 1) Menghitung frekuensi kemunculan (TF) tiap shingle sebagai bobot.
              2) Mengakumulasi bobot ke vektor v sepanjang b-bit: jika bit hash = 1 maka +TF,
                 jika bit hash = 0 maka -TF.
              3) Mengonversi vektor v menjadi fingerprint b-bit: v[i] > 0 -> 1, v[i] <= 0 -> 0.
    Param   : shingles (list[str]) -> daftar shingles kalimat; bit_size (int) -> dimensi bit.
    Return  : int -> fingerprint SimHash kalimat dalam bentuk bilangan desimal.
    """
    # kalo kalimatnya kosong langsung balikin 0 aja
    if not shingles:
        return 0

    # hitung frekuensi kemunculan (TF) tiap shingle buat dijadiin bobot
    tf_counts = Counter(shingles)
    # siapin vektor v isi 0 semua sepanjang bit_size
    vector = [0] * bit_size

    # proses tiap shingle + bobot TF-nya ke masing-masing bit di vektor v
    for shingle, weight in tf_counts.items():
        h = hash_shingle(shingle, bit_size)
        bits = int_to_binary(h, bit_size)
        for i, bit in enumerate(bits):
            if bit == "1":
                vector[i] += weight
            else:
                vector[i] -= weight

    # ubah vektor jadi biner: positif -> 1, nol atau negatif -> 0
    fingerprint_bits = "".join("1" if val > 0 else "0" for val in vector)
    # balikin dalam bentuk angka desimal
    return int(fingerprint_bits, 2)


def hamming_distance(fp1: int, fp2: int) -> int:
    """
    Kode ini: Perhitungan jarak Hamming via operasi XOR (Poin 12 & 13 Tugas A).
    Fungsi  : Menghitung jumlah posisi bit yang berbeda antara 2 fingerprint. Semakin kecil
              jarak Hamming-nya (mendekati 0), semakin mirip kedua kalimat tersebut.
    Param   : fp1 (int), fp2 (int) -> dua fingerprint SimHash dalam desimal.
    Return  : int -> jumlah bit yang berbeda (0 berarti identik).
    """
    # XOR bakal ngasih bit 1 di posisi yg beda, terus tinggal hitung ada berapa angka 1-nya
    return (fp1 ^ fp2).bit_count()


def rotate_right(value: int, shift: int = 2, bit_size: int = 32) -> int:
    """
    Kode ini: Operasi circular right shift 2-bit / 2 >> B (Poin 14 Tugas A).
    Fungsi  : Memutar bit fingerprint ke kanan sebanyak `shift` bit (bit yang keluar di kanan
              dipindah ke kiri) agar nilai desimal berubah untuk sortir ulang, tanpa mengubah
              jarak Hamming asli antar fingerprint.
    Param   : value (int) -> fingerprint desimal; shift (int) -> jumlah geser; bit_size (int).
    Return  : int -> nilai desimal baru setelah rotasi kanan.
    """
    shift = shift % bit_size
    mask = (1 << bit_size) - 1
    # geser kanan, terus bit yg keluar di kanan dipindahin ke paling kiri
    return ((value >> shift) | (value << (bit_size - shift))) & mask


def rotate_left(value: int, shift: int = 2, bit_size: int = 32) -> int:
    """
    Kode ini: Operasi circular left shift 2-bit / B << 2 (pembanding rotasi kanan).
    Fungsi  : Memutar bit fingerprint ke kiri sebanyak `shift` bit (bit yang keluar di kiri
              dipindah ke kanan) untuk memperbarui nilai desimal tanpa mengubah jarak Hamming.
    Param   : value (int) -> fingerprint desimal; shift (int) -> jumlah geser; bit_size (int).
    Return  : int -> nilai desimal baru setelah rotasi kiri.
    """
    shift = shift % bit_size
    mask = (1 << bit_size) - 1
    # geser kiri, terus bit yg keluar di kiri dipindahin ke paling kanan
    return ((value << shift) | (value >> (bit_size - shift))) & mask


def sort_and_check_adjacent(records: list[dict], key: str = "decimal") -> list[dict]:
    """
    Kode ini: Tahap pengurutan desimal & cek tetangga bersebelahan (Poin 15 Tugas A).
    Fungsi  : Mengurutkan seluruh fingerprint dari desimal terkecil ke terbesar, memperbarui
              nomor indeks (sorted_index), lalu menghitung jarak Hamming setiap baris dengan
              1 baris tepat di atasnya (adj_hamming).
    Param   : records (list[dict]) -> daftar fingerprint; key (str) -> field angka desimal.
    Return  : list[dict] -> daftar fingerprint terurut lengkap dengan sorted_index & adj_hamming.
    """
    # sort naik (ascending) berdasarkan nilai desimalnya
    sorted_records = sorted(records, key=lambda r: r[key])
    result = []

    # update nomor indeks + hitung jarak Hamming dengan baris sebelumnya
    for i, rec in enumerate(sorted_records):
        item = dict(rec)
        item["sorted_index"] = i + 1
        if i == 0:
            # baris pertama ga punya tetangga di atasnya
            item["adj_hamming"] = None
        else:
            item["adj_hamming"] = hamming_distance(
                sorted_records[i - 1][key], rec[key]
            )
        result.append(item)
    return result
