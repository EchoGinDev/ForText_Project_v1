"""
simhash.py
Implementasi sederhana algoritma SimHash & Hamming Distance:
- Hash token (deterministik, b-bit)
- Pembobotan Term Frequency (TF) ke vektor v berdimensi b
- Pembentukan fingerprint b-bit
- Jarak Hamming menggunakan XOR
- Rotasi 2 bit ke kanan (2 >> B) dan pengurutan nilai desimal
"""

from collections import Counter
import hashlib


def hash_shingle(shingle: str, bit_size: int = 32) -> int:
    """
    Mengubah string shingle menjadi nilai hash integer b-bit yang deterministik.
    Menggunakan MD5 lalu diambil b bit terbawah.
    """
    digest = hashlib.md5(shingle.encode("utf-8")).hexdigest()
    mask = (1 << bit_size) - 1
    return int(digest, 16) & mask


def int_to_binary(value: int, bit_size: int = 32) -> str:
    """Mengubah bilangan desimal menjadi string biner dengan panjang b-bit."""
    return format(value, f"0{bit_size}b")


def compute_simhash(shingles: list[str], bit_size: int = 32) -> int:
    """
    Menghitung fingerprint SimHash (b-bit) dari daftar shingles sebuah kalimat.
    Langkah:
    1. Hitung TF (bobot) tiap shingle.
    2. Untuk tiap bit ke-i pada hash shingle:
       - jika bit == 1 -> tambah bobot TF ke v[i]
       - jika bit == 0 -> kurangi bobot TF dari v[i]
    3. Jika v[i] > 0 -> bit fingerprint = 1, selain itu (<= 0) -> 0.
    """
    if not shingles:
        return 0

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


def hamming_distance(fp1: int, fp2: int) -> int:
    """Menghitung jarak Hamming antara 2 fingerprint menggunakan operasi XOR."""
    return (fp1 ^ fp2).bit_count()


def rotate_right(value: int, shift: int = 2, bit_size: int = 32) -> int:
    """
    Melakukan circular shift (rotasi) ke kanan sebanyak `shift` bit
    pada bilangan b-bit agar jarak Hamming antar fingerprint tetap terjaga.
    """
    shift = shift % bit_size
    mask = (1 << bit_size) - 1
    return ((value >> shift) | (value << (bit_size - shift))) & mask


def sort_and_check_adjacent(records: list[dict], key: str = "decimal") -> list[dict]:
    """
    Mengurutkan daftar fingerprint berdasarkan nilai desimal dari kecil ke besar,
    lalu menghitung jarak Hamming tiap baris dengan baris sebelumnya.
    """
    sorted_records = sorted(records, key=lambda r: r[key])
    result = []
    for i, rec in enumerate(sorted_records):
        item = dict(rec)
        item["sorted_index"] = i + 1
        if i == 0:
            item["adj_hamming"] = None
        else:
            item["adj_hamming"] = hamming_distance(
                sorted_records[i - 1][key], rec[key]
            )
        result.append(item)
    return result
