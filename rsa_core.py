"""
rsa_core.py — Matematika algoritma RSA (Matematika Diskrit, Week 11).

Semua fungsi di sini murni Python (tanpa Streamlit) dan mengikuti urutan materi:
  1. PBB & algoritma Euclidean            -> memilih e dengan PBB(e, m) = 1
  2. Euclidean diperluas & balikan modulo -> kunci privat d: ed ≡ 1 (mod m)
  3. Perpangkatan modulo (square-and-multiply)
  4. Pembangkitan kunci, enkripsi, dekripsi
  5. Teks <-> blok angka (kode ASCII)
  6. Tanda tangan digital
  7. Memecahkan RSA kecil dengan faktorisasi

Notasi seperti di slide: p, q prima; n = pq; m = (p - 1)(q - 1);
kunci publik (e, n); kunci privat (d, n).
"""

import hashlib
import random

# ---------------------------------------------------------------------------
# 1. PBB dengan algoritma Euclidean
# ---------------------------------------------------------------------------

def pbb(a, b):
    """PBB(a, b) dengan algoritma Euclidean: ulangi a, b <- b, a mod b."""
    while b != 0:
        a, b = b, a % b
    return a


def langkah_euclid(a, b):
    """Daftar baris 'a = q · b + r' seperti tabel di slide 14.

    Mengembalikan list tuple (a, q, b, r).
    """
    baris = []
    while b != 0:
        q, r = divmod(a, b)
        baris.append((a, q, b, r))
        a, b = b, r
    return baris


# ---------------------------------------------------------------------------
# 2. Euclidean diperluas & balikan modulo
# ---------------------------------------------------------------------------

def euclid_diperluas(a, b):
    """Mengembalikan (g, x, y) dengan a*x + b*y = g = PBB(a, b).

    Versi iteratif dari substitusi balik (slide 16 & 28). Iteratif dipilih
    agar tidak terkena batas rekursi Python saat kunci ratusan digit.
    Invarian tiap langkah: a0*x0 + b0*y0 = a  dan  a0*x1 + b0*y1 = b.
    """
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b != 0:
        q = a // b
        a, b = b, a - q * b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0


def balikan_mod(e, m):
    """Balikan e modulo m, yaitu d dengan e*d ≡ 1 (mod m)."""
    g, x, _ = euclid_diperluas(e, m)
    if g != 1:
        raise ValueError(f"Balikan tidak ada karena PBB({e}, {m}) = {g} ≠ 1.")
    return x % m          # x bisa negatif; % m membuatnya positif


# ---------------------------------------------------------------------------
# 3. Perpangkatan modulo cepat (square-and-multiply)
# ---------------------------------------------------------------------------

def pangkat_mod(b, e, n):
    """Menghitung b^e mod n dengan square-and-multiply (slide 25 & 29)."""
    hasil = 1
    b = b % n
    while e > 0:
        if e % 2 == 1:              # bit paling kanan bernilai 1
            hasil = (hasil * b) % n
        b = (b * b) % n             # kuadratkan
        e = e // 2                  # geser ke bit berikutnya
    return hasil


def jejak_pangkat(b, e, n):
    """Langkah square-and-multiply untuk ditampilkan di aplikasi.

    Mengembalikan dict:
      biner   : e dalam biner, mis. '1001111'
      suku    : list (2^i, b^(2^i) mod n, dipakai?) dari pengkuadratan berulang
      hasil   : b^e mod n
    """
    suku = []
    kuadrat, hasil, i, sisa = b % n, 1, 0, e
    while sisa > 0:
        dipakai = sisa % 2 == 1
        if dipakai:
            hasil = (hasil * kuadrat) % n
        suku.append((2 ** i, kuadrat, dipakai))
        kuadrat = (kuadrat * kuadrat) % n
        sisa //= 2
        i += 1
    return {"biner": bin(e)[2:], "suku": suku, "hasil": hasil}


# ---------------------------------------------------------------------------
# 4. Bilangan prima & pembangkitan kunci
# ---------------------------------------------------------------------------

_PRIMA_KECIL = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]


def cek_prima(x):
    """True jika x prima.

    Bilangan kecil dicek dengan pembagian percobaan. Bilangan besar memakai
    uji Miller–Rabin (di luar materi, dipakai agar pembangkitan kunci besar
    tetap cepat). Dengan basis 15 prima pertama, hasilnya pasti benar untuk
    x < 3,3 × 10^24 dan peluang salahnya sangat kecil di atas itu.
    """
    if x < 2:
        return False
    for p in _PRIMA_KECIL:
        if x % p == 0:
            return x == p
    if x < 10 ** 6:                       # cukup coba bagi sampai √x
        f = 49
        while f * f <= x:
            if x % f == 0:
                return False
            f += 2
        return True
    # Miller–Rabin: tulis x - 1 = 2^s · t dengan t ganjil
    t, s = x - 1, 0
    while t % 2 == 0:
        t, s = t // 2, s + 1
    for a in _PRIMA_KECIL:
        y = pow(a, t, x)
        if y in (1, x - 1):
            continue
        for _ in range(s - 1):
            y = pow(y, 2, x)
            if y == x - 1:
                break
        else:
            return False
    return True


def prima_acak(bit):
    """Bilangan prima acak sepanjang `bit` bit."""
    while True:
        kandidat = random.getrandbits(bit) | (1 << (bit - 1)) | 1  # ganjil & panjang pas
        if cek_prima(kandidat):
            return kandidat


def pilih_e(m):
    """Pilih e relatif prima dengan m: 65537 (umum dipakai) atau ganjil terkecil."""
    if 65537 < m and pbb(65537, m) == 1:
        return 65537
    e = 3
    while pbb(e, m) != 1:
        e += 2
    return e


def bangkitkan_kunci(p, q, e):
    """Lima langkah pembangkitan kunci RSA (slide 13 & 30).

    Mengembalikan dict berisi p, q, n, m, e, d.
    Melempar ValueError dengan pesan yang jelas jika syarat tidak terpenuhi.
    """
    if not cek_prima(p):
        raise ValueError(f"p = {p} bukan bilangan prima.")
    if not cek_prima(q):
        raise ValueError(f"q = {q} bukan bilangan prima.")
    if p == q:
        raise ValueError("p dan q harus berbeda.")
    n = p * q                          # langkah 2
    m = (p - 1) * (q - 1)              # langkah 3
    if not 1 < e < m:
        raise ValueError(f"e harus memenuhi 1 < e < m = {m}.")
    if pbb(e, m) != 1:                 # langkah 4
        raise ValueError(f"PBB({e}, {m}) = {pbb(e, m)} ≠ 1, pilih e lain.")
    d = balikan_mod(e, m)              # langkah 5
    return {"p": p, "q": q, "n": n, "m": m, "e": e, "d": d}


def bangkitkan_kunci_acak(bit):
    """Pasangan kunci dengan p, q prima acak masing-masing `bit` bit."""
    p = prima_acak(bit)
    q = prima_acak(bit)
    while q == p:
        q = prima_acak(bit)
    m = (p - 1) * (q - 1)
    return bangkitkan_kunci(p, q, pilih_e(m))


# ---------------------------------------------------------------------------
# 5. Teks <-> blok angka
# ---------------------------------------------------------------------------
# Setiap karakter diganti kode ASCII desimal dengan lebar tetap:
#   lebar = 2 -> sesuai slide (hanya kode 32–99: huruf besar, angka, spasi)
#   lebar = 3 -> semua karakter berkode 0–255 (huruf kecil, tanda baca, dll.)
# Deret digit dipotong menjadi blok berukuran tetap agar setiap blok < n.

def ukuran_blok(n, lebar):
    """Banyak digit per blok. Blok berisi k digit selalu < 10^k ≤ n."""
    k = len(str(n)) - 1
    if lebar == 3:
        if n <= 255:
            raise ValueError("Mode ASCII 3 digit butuh n > 255. Pakai p, q lebih besar.")
        return 3 * max(1, k // 3)      # blok memuat karakter utuh
    if n <= 10:
        raise ValueError("n terlalu kecil, minimal n > 10.")
    return k


def teks_ke_blok(teks, n, lebar=3):
    """Teks -> list blok (string digit), mis. 'HARI INI' -> ['726','582',…]."""
    if not teks:
        raise ValueError("Teks masih kosong.")
    batas = (32, 99) if lebar == 2 else (1, 255)
    for ch in teks:
        if not batas[0] <= ord(ch) <= batas[1]:
            raise ValueError(
                f"Karakter {ch!r} (kode {ord(ch)}) tidak didukung mode ASCII {lebar} digit."
                + (" Gunakan mode 3 digit." if lebar == 2 else "")
            )
    digit = "".join(str(ord(ch)).zfill(lebar) for ch in teks)
    k = ukuran_blok(n, lebar)
    return [digit[i:i + k] for i in range(0, len(digit), k)]


def blok_ke_teks(blok, n, lebar=3):
    """List angka hasil dekripsi -> teks.

    Angka nol di depan hilang saat blok diubah ke int (mis. 003 -> 3), jadi:
      - blok selain terakhir dikembalikan ke panjang k digit (zfill),
      - blok terakhir ditambah nol secukupnya agar total digit kelipatan `lebar`.
    """
    k = ukuran_blok(n, lebar)
    bagian = [str(x).zfill(k) for x in blok[:-1]]
    akhir = str(blok[-1])
    total = k * len(bagian) + len(akhir)
    akhir = akhir.zfill(len(akhir) + (-total) % lebar)
    digit = "".join(bagian) + akhir
    if len(digit) % lebar:
        raise ValueError("Panjang digit tidak cocok. Kunci atau mode encoding mungkin salah.")
    kode = [int(digit[i:i + lebar]) for i in range(0, len(digit), lebar)]
    if any(c > 0x10FFFF for c in kode):
        raise ValueError("Hasil dekripsi bukan teks yang valid. Kunci mungkin salah.")
    return "".join(chr(c) for c in kode)


# ---------------------------------------------------------------------------
# 6. Enkripsi & dekripsi
# ---------------------------------------------------------------------------

def enkripsi(blok, e, n):
    """c_i = p_i^e mod n untuk setiap blok (pow bawaan = square-and-multiply)."""
    for p in blok:
        if not 0 <= p < n:
            raise ValueError(f"Blok {p} tidak memenuhi 0 ≤ p < n = {n}.")
    return [pow(p, e, n) for p in blok]


def dekripsi(cipher, d, n):
    """p_i = c_i^d mod n untuk setiap blok."""
    return [pow(c, d, n) for c in cipher]


def enkripsi_teks(teks, e, n, lebar=3):
    blok = teks_ke_blok(teks, n, lebar)
    return blok, enkripsi([int(b) for b in blok], e, n)


def dekripsi_teks(cipher, d, n, lebar=3):
    blok = dekripsi(cipher, d, n)
    return blok, blok_ke_teks(blok, n, lebar)


def baca_angka(teks):
    """'215 776, 1743' -> [215, 776, 1743]."""
    try:
        angka = [int(x) for x in teks.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Cipherteks harus berupa bilangan bulat dipisah spasi.")
    if not angka:
        raise ValueError("Cipherteks masih kosong.")
    return angka


# ---------------------------------------------------------------------------
# 7. Tanda tangan digital
# ---------------------------------------------------------------------------
# Kebalikan peran kunci: pemilik menandatangani dengan kunci PRIVAT d,
# siapa saja memverifikasi dengan kunci PUBLIK e.
#   tanda tangan : s = h^d mod n
#   verifikasi   : s^e mod n == h ?
# h adalah sidik jari (hash SHA-256) pesan yang direduksi mod n agar h < n.

def hash_pesan(pesan, n):
    """Nilai hash SHA-256 pesan, direduksi modulo n."""
    h = int(hashlib.sha256(pesan.encode("utf-8")).hexdigest(), 16)
    return h % n


def tanda_tangan(pesan, d, n):
    h = hash_pesan(pesan, n)
    return h, pow(h, d, n)


def verifikasi(pesan, s, e, n):
    """Mengembalikan (sah?, h dari pesan, h' = s^e mod n)."""
    h = hash_pesan(pesan, n)
    h_tt = pow(s, e, n)
    return h == h_tt, h, h_tt


# ---------------------------------------------------------------------------
# 8. Memecahkan RSA kecil (slide 33 & 36)
# ---------------------------------------------------------------------------

def faktorkan(n, batas_percobaan=5_000_000):
    """Faktorisasi n = p*q dengan pembagian percobaan.

    Mengembalikan (p, q, banyak_percobaan), atau (None, None, percobaan)
    jika menyerah. Untuk n ratusan digit, cara ini tidak akan pernah selesai.
    """
    f, coba = 2, 0
    while f * f <= n and coba < batas_percobaan:
        coba += 1
        if n % f == 0:
            return f, n // f, coba
        f += 1 if f == 2 else 2
    return None, None, coba


def pecahkan(e, n):
    """Penyerang yang hanya tahu (e, n) mencari d."""
    p, q, coba = faktorkan(n)
    if p is None:
        return None
    m = (p - 1) * (q - 1)
    return {"p": p, "q": q, "m": m, "d": balikan_mod(e, m), "percobaan": coba}
