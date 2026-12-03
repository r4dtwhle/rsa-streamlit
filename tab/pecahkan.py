"""Tab 5 — Memecahkan RSA dengan faktorisasi (slide 18, 33, 36)."""

import time

import streamlit as st

import rsa_core as rsa
import ui


def render():
    s = st.session_state
    K = s.kunci

    st.markdown("Penyerang hanya tahu kunci publik **(e, n)**. Jika ia bisa memfaktorkan **n = p·q**, ia bisa "
                "menghitung φ(n) lalu d. Mengalikan dua prima itu mudah, memfaktorkan hasilnya sangat sulit: "
                "inilah **fungsi satu arah** yang menjadi dasar keamanan RSA.")
    c1, c2 = st.columns(2)
    e_in = c1.text_input("e (publik)", value=str(K["e"]), key=ui.kunci_widget("se"))
    n_in = c2.text_input("n (publik)", value=str(K["n"]), key=ui.kunci_widget("sn"))
    c_in = st.text_input("Cipherteks hasil sadapan (opsional)", value=s.cipher, key=ui.kunci_widget("sc"))

    if not st.button("🗡️ Serang", type="primary"):
        st.caption("Coba juga kunci acak 64 bit atau lebih di tab 1: faktorisasi tidak akan selesai.")
        return
    try:
        e, n = ui.ke_int(e_in, "e"), ui.ke_int(n_in, "n")
        mulai = time.perf_counter()
        hasil = rsa.pecahkan(e, n)
        durasi = time.perf_counter() - mulai
        if hasil is None:
            ui.hasil(f"<div class='judul-kecil'>Gagal</div>n ({len(str(n))} digit) terlalu besar untuk pembagian "
                     f"percobaan; menyerah setelah {durasi:.1f} detik. Kunci ini aman.", "ok")
            return
        ui.langkah(1, "Faktorkan n", f"{hasil['percobaan']:,} percobaan · {durasi * 1000:.1f} ms")
        ui.nilai_grid([("p", hasil["p"], ""), ("q", hasil["q"], ""), ("φ(n)", hasil["m"], ""),
                       ("d curian", hasil["d"], "privat")])
        if c_in.strip():
            _, bocor = rsa.dekripsi_teks(rsa.baca_angka(c_in), hasil["d"], n, ui.lebar())
            ui.hasil_besar("Pesan berhasil dibaca penyerang", bocor, "gagal")
    except ValueError as err:
        st.error(f"⚠️ {err}")
