"""Tab 3 — Dekripsi per blok dengan kunci privat: pᵢ = cᵢᵈ mod n (slide 26)."""

import pandas as pd
import streamlit as st

import rsa_core as rsa
import ui


def render():
    s = st.session_state
    K = s.kunci
    lebar = ui.lebar()

    st.caption("Hanya pemilik kunci privat d yang bisa melakukan ini. Encoding harus sama dengan saat enkripsi.")
    cipher_in = st.text_area("Cipherteks (angka dipisah spasi)", value=s.cipher, key=ui.kunci_widget("cipher"),
                             height=90, placeholder="contoh: 215 776 1743 933 1731 158")
    c1, c2 = st.columns(2)
    d_in = c1.text_input("d (kunci privat)", value=str(K["d"]), key=ui.kunci_widget("dek_d"))
    n_in = c2.text_input("n", value=str(K["n"]), key=ui.kunci_widget("dek_n"))
    if st.button("🔓 Dekripsi", type="primary"):
        s.cipher = cipher_in
        s.dek_jalan = (cipher_in, d_in, n_in)
    if not s.get("dek_jalan"):
        return

    try:
        c_teks, d_teks, n_teks = s.dek_jalan
        d, n = ui.ke_int(d_teks, "d"), ui.ke_int(n_teks, "n")
        cipher = rsa.baca_angka(c_teks)
        if any(not 0 <= c < n for c in cipher):
            raise ValueError(f"Setiap blok cipherteks harus 0 ≤ cᵢ < n = {n}. Kunci mungkin tidak cocok.")
        blok, pesan = rsa.dekripsi_teks(cipher, d, n, lebar)
    except ValueError as err:
        st.error(f"⚠️ {err}")
        return

    ui.langkah(1, "Dekripsi setiap blok", f"pᵢ = cᵢ^{d} mod {n}")
    st.dataframe(pd.DataFrame({
        "i": range(1, len(cipher) + 1),
        "cᵢ": [str(c) for c in cipher],
        "perhitungan": [f"{c}^{d} mod {n}" for c in cipher],
        "pᵢ": [str(p) for p in blok],
    }), hide_index=True, width="stretch")

    ukuran = rsa.ukuran_blok(n, lebar)
    ui.langkah(2, "Gabungkan blok & kembalikan ke teks",
               f"blok penuh dikembalikan ke {ukuran} digit; nol di depan blok terakhir dipulihkan (3 → 003)")
    st.code("".join(str(p).zfill(ukuran) for p in blok[:-1]) + " + " + str(blok[-1]) + "\n→ "
            + " ".join(f"{ord(ch)}→{'␣' if ch == ' ' else ch}" for ch in pesan), language=None, wrap_lines=True)

    if ui.teks_terbaca(pesan):
        ui.hasil_besar("Plainteks", pesan)
    else:
        ui.hasil("<div class='judul-kecil'>Hasil tidak terbaca</div>Kunci privat (d, n) atau encoding tidak sama "
                 "dengan saat enkripsi.<div class='besar'>" + ui.e_(pesan.encode("unicode_escape").decode())
                 + "</div>", "gagal")

    with st.expander("Square-and-multiply untuk satu blok (slide 25)"):
        i = st.selectbox("Blok", range(len(cipher)), format_func=lambda i: f"c{i + 1} = {cipher[i]}", key="sm_dek")
        ui.tabel_pangkat(cipher[i], d, n, "d")
