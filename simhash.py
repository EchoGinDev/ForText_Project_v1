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
    """Ubah 1 shingle jadi nilai hash desimal b-bit yg selalu sama tiap kali dijalankan."""
    # pake MD5 biar hasilnya tetap konsisten (ga berubah-ubah kaya hash() bawaan Python)
    digest = hashlib.md5(shingle.encode("utf-8")).hexdigest()
    # potong hasil hash biar pas sesuai panjang bit_size
    mask = (1 << bit_size) - 1
    return int(digest, 16) & mask


def int_to_binary(value: int, bit_size: int = 32) -> str:
    """Ubah angka desimal jadi string biner yg panjangnya pas bit_size."""
    # tambahin angka 0 di depan kalo panjang binernya masih kurang dari bit_size
    return format(value, f"0{bit_size}b")


def compute_simhash(shingles: list[str], bit_size: int = 32) -> int:
    """
    Hitung fingerprint SimHash b-bit dari daftar shingles 1 kalimat.
    Alurnya: hitung TF -> kalo bit hash = 1 tambah +TF, kalo 0 kurang -TF ->
    terakhir kalo nilai vektor > 0 jadi 1, selain itu jadi 0.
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
    """Hitung jarak Hamming antara 2 fingerprint pake operasi XOR."""
    # XOR bakal ngasih bit 1 di posisi yg beda, terus tinggal hitung ada berapa angka 1-nya
    return (fp1 ^ fp2).bit_count()


def rotate_right(value: int, shift: int = 2, bit_size: int = 32) -> int:
    """
    Geser bit ke kanan secara muter (circular shift, 2 >> B) sebanyak `shift` bit,
    biar angka desimalnya ke-update tapi jarak Hamming antar fingerprint ga berubah.
    """
    shift = shift % bit_size
    mask = (1 << bit_size) - 1
    # geser kanan, terus bit yg keluar di kanan dipindahin ke paling kiri
    return ((value >> shift) | (value << (bit_size - shift))) & mask


def rotate_left(value: int, shift: int = 2, bit_size: int = 32) -> int:
    """
    Geser bit ke kiri secara muter (circular shift, B << 2) sebanyak `shift` bit,
    biar angka desimalnya ke-update tapi jarak Hamming antar fingerprint tetap sama.
    """
    shift = shift % bit_size
    mask = (1 << bit_size) - 1
    # geser kiri, terus bit yg keluar di kiri dipindahin ke paling kanan
    return ((value << shift) | (value >> (bit_size - shift))) & mask


def sort_and_check_adjacent(records: list[dict], key: str = "decimal") -> list[dict]:
    """Sortir fingerprint dari desimal terkecil ke terbesar, update indeks, terus cek Hamming sama baris atasnya."""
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
