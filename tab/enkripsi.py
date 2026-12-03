"""Tab 2 — Enkripsi per blok dengan kunci publik: cᵢ = pᵢᵉ mod n (slide 20–25)."""

import pandas as pd
import streamlit as st

import rsa_core as rsa
import ui


def render():
    s = st.session_state
    K = s.kunci
    lebar = ui.lebar()

    st.caption(f"Dilakukan oleh siapa saja (pengirim) dengan kunci publik (e, n) = ({K['e']}, {K['n']}).")
    teks = st.text_area("Plainteks", value=s.enc_teks, key=ui.kunci_widget("plain"), height=90,
                        placeholder="Tulis pesan yang ingin dienkripsi…")
    if st.button("🔒 Enkripsi", type="primary"):
        s.enc_teks = teks
        s.enc_jalan = True
    if not s.get("enc_jalan"):
        return

    try:
        blok, cipher = rsa.enkripsi_teks(s.enc_teks, K["e"], K["n"], lebar)
    except ValueError as err:
        st.error(f"⚠️ {err}")
        return

    kode = [str(ord(ch)).zfill(lebar) for ch in s.enc_teks]
    ukuran = rsa.ukuran_blok(K["n"], lebar)

    ui.langkah(1, "Teks → kode ASCII", f"setiap karakter ditulis {lebar} digit")
    if len(kode) <= 40:
        st.dataframe(pd.DataFrame({"karakter": ["␣" if ch == " " else ch for ch in s.enc_teks],
                                   "kode": kode}).T, width="stretch")

    ui.langkah(2, f"Gabungkan, lalu pecah per {ukuran} digit", f"blok {ukuran} digit selalu &lt; n = {K['n']}")
    st.code("".join(kode) + "\n→ " + " | ".join(blok), language=None, wrap_lines=True)
    if ukuran == lebar:
        st.warning(f"Dengan n = {K['n']} setiap blok hanya memuat 1 karakter, sehingga karakter yang sama "
                   "selalu menjadi cipherteks yang sama. Pakai encoding 2 digit atau p, q yang lebih besar "
                   "agar satu blok mencampur beberapa karakter (slide 24).")

    ui.langkah(3, "Enkripsi setiap blok", f"cᵢ = pᵢ^{K['e']} mod {K['n']}")
    st.dataframe(pd.DataFrame({
        "i": range(1, len(blok) + 1),
        "pᵢ": blok,
        "perhitungan": [f"{b}^{K['e']} mod {K['n']}" for b in blok],
        "cᵢ": [str(c) for c in cipher],
    }), hide_index=True, width="stretch")

    teks_cipher = " ".join(map(str, cipher))
    ui.hasil_besar("Cipherteks", teks_cipher)
    st.code(teks_cipher, language=None, wrap_lines=True)
    if st.button("Teruskan ke tab Dekripsi →"):
        s.cipher = teks_cipher
        s.pop("dek_jalan", None)
        ui.isi_ulang()
        st.toast("Cipherteks sudah disalin. Buka tab **3 · Dekripsi**.", icon="📨")
        st.rerun()

    with st.expander("Square-and-multiply untuk satu blok (slide 25)"):
        i = st.selectbox("Blok", range(len(blok)), format_func=lambda i: f"p{i + 1} = {blok[i]}", key="sm_enk")
        ui.tabel_pangkat(int(blok[i]), K["e"], K["n"], "e")
