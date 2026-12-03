"""Tes rsa_core dengan angka-angka dari slide. Jalankan: python test_rsa.py"""

import random

from rsa_core import *

# Slide 14–16: p = 47, q = 71, e = 79
k = bangkitkan_kunci(47, 71, 79)
assert (k["n"], k["m"], k["d"]) == (3337, 3220, 1019)
assert pbb(79, 3220) == 1 and balikan_mod(4, 9) == 7
assert langkah_euclid(3220, 79)[0] == (3220, 40, 79, 60)

# Slide 25: square-and-multiply
assert pangkat_mod(726, 79, 3337) == 215 == jejak_pangkat(726, 79, 3337)["hasil"]
assert [s[1] for s in jejak_pangkat(726, 79, 3337)["suku"]] == [726, 3167, 2204, 2281, 578, 384, 628]

# Slide 22–26: "HARI INI" mode ASCII 2 digit
blok, c = enkripsi_teks("HARI INI", 79, 3337, lebar=2)
assert blok == ["726", "582", "733", "273", "787", "3"]
assert c == [215, 776, 1743, 933, 1731, 158]
assert dekripsi_teks(c, 1019, 3337, lebar=2)[1] == "HARI INI"

# Slide 21, 17, latihan 1 & 2
assert bangkitkan_kunci(5, 11, 3)["d"] == 27 and pow(9, 3, 55) == 14 and pow(14, 27, 55) == 9
assert bangkitkan_kunci(3, 11, 3)["d"] == 7 and pow(4, 3, 33) == 31
k = bangkitkan_kunci(7, 13, 5)
assert k["d"] == 29 and pow(10, 5, 91) == 82 and pow(82, 29, 91) == 10
s = pecahkan(7, 55)
assert (s["p"], s["q"], s["d"]) == (5, 11, 23) and pow(18, 23, 55) == 2
assert pecahkan(79, 3337)["d"] == 1019

# Validasi input
for args in [(4, 71, 79), (47, 47, 79), (47, 71, 2)]:
    try:
        bangkitkan_kunci(*args)
        raise AssertionError(args)
    except ValueError:
        pass

# Pulang-pergi teks acak (mode 3 digit) dengan berbagai ukuran kunci
alfabet = "".join(chr(i) for i in range(1, 256))
for _ in range(200):
    k = random.choice([bangkitkan_kunci(17, 19, 5), bangkitkan_kunci(47, 71, 79)] +
                      [bangkitkan_kunci_acak(b) for b in (16, 32, 64)])
    teks = "".join(random.choice(alfabet) for _ in range(random.randint(1, 40)))
    _, c = enkripsi_teks(teks, k["e"], k["n"])
    assert dekripsi_teks(c, k["d"], k["n"])[1] == teks, (teks, k)

# Pulang-pergi mode 2 digit
alfabet2 = "".join(chr(i) for i in range(32, 100))
for _ in range(200):
    n_kunci = random.choice([bangkitkan_kunci(47, 71, 79), bangkitkan_kunci(5, 11, 3), bangkitkan_kunci_acak(40)])
    teks = "".join(random.choice(alfabet2) for _ in range(random.randint(1, 30)))
    _, c = enkripsi_teks(teks, n_kunci["e"], n_kunci["n"], lebar=2)
    assert dekripsi_teks(c, n_kunci["d"], n_kunci["n"], lebar=2)[1] == teks, teks

# Tanda tangan digital
k = bangkitkan_kunci_acak(256)
h, sig = tanda_tangan("Ijazah: Budi, IPK 3.80", k["d"], k["n"])
assert verifikasi("Ijazah: Budi, IPK 3.80", sig, k["e"], k["n"])[0]
assert not verifikasi("Ijazah: Budi, IPK 3.90", sig, k["e"], k["n"])[0]
assert cek_prima(2**127 - 1) and not cek_prima(2**128 + 1)
bangkitkan_kunci_acak(1024)

print("Semua tes lulus ✓")
