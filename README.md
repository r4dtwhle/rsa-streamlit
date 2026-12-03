# 🔐 Algoritma RSA — Enkripsi, Dekripsi & Tanda Tangan Digital

Aplikasi Streamlit untuk algoritma RSA (Matematika Diskrit, Week 11). Setiap tab menampilkan
langkah perhitungan sesuai materi: algoritma Euclidean, balikan modulo, dan square-and-multiply.

## Struktur

```
app.py                  # titik masuk: kepala halaman + 5 tab
tab/kunci.py            # 1. Pembangkitan kunci (Euclid & balikan modulo)
tab/enkripsi.py         # 2. Enkripsi per blok
tab/dekripsi.py         # 3. Dekripsi per blok
tab/tanda_tangan.py     # 4. Buat & verifikasi tanda tangan digital
tab/pecahkan.py         # 5. Memecahkan RSA kecil dengan faktorisasi
rsa_core.py             # seluruh matematika RSA (tanpa Streamlit)
ui.py                   # tema, komponen tampilan, state bersama
test_rsa.py             # tes dengan angka-angka dari slide
.streamlit/config.toml  # warna tema
```

## Rumus yang dipakai

| Tab | Rumus | Kunci |
|---|---|---|
| Key generation | n = pq, φ(n) = (p−1)(q−1), PBB(e, φ(n)) = 1, ed ≡ 1 (mod φ(n)) | – |
| Enkripsi | teks → ASCII → blok pᵢ < n, lalu cᵢ = pᵢᵉ mod n | publik (e, n) |
| Dekripsi | pᵢ = cᵢᵈ mod n, nol di depan dipulihkan, blok → ASCII → teks | privat (d, n) |
| Signature | h = SHA-256(pesan) mod n (**satu bilangan**), s = hᵈ mod n | privat (d, n) |
| Verifikasi | sah jika sᵉ mod n = h | publik (e, n) |
| Pecahkan | faktorkan n → φ(n) → d | hanya (e, n) |

Mode encoding:
- **ASCII 2 digit** (bawaan, sesuai slide): kode 32–99, blok digit memotong batas karakter
  sehingga karakter yang sama tidak selalu menghasilkan cipherteks yang sama.
- **ASCII 3 digit**: semua karakter berkode 1–255 (termasuk huruf kecil).

Tombol **Muat contoh materi** di sidebar mereproduksi slide 22–26:
p = 47, q = 71, e = 79 → d = 1019, dan "HARI INI" → `215 776 1743 933 1731 158`.

## Menjalankan

```bash
pip install -r requirements.txt
python test_rsa.py        # cek semua contoh slide
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud

1. Push seluruh folder ini (termasuk `tab/` dan `.streamlit/`) ke repository GitHub.
2. Buka <https://share.streamlit.io> → **Create app** → pilih repo, branch `main`, file `app.py`.
3. Klik **Deploy**. Untuk aplikasi yang sudah ada, cukup push: Streamlit Cloud memperbarui otomatis.

> Untuk pembelajaran saja. RSA sungguhan memakai n ≥ 2048 bit dan padding standar
> (OAEP untuk enkripsi, PSS untuk tanda tangan).
