"""Tab 1 — Pembangkitan pasangan kunci (slide 13–16)."""

import streamlit as st

import rsa_core as rsa
import ui


def render():
    s = st.session_state
    K = s.kunci

    ui.langkah(1, "Pilih p, q, dan e", "p, q prima berbeda (rahasia) · e dengan PBB(e, φ(n)) = 1 (publik)")
    cara = st.segmented_control("Cara memilih p dan q", ["Manual", "Prima acak"], default="Manual",
                                key=ui.kunci_widget("cara"))
    if cara == "Prima acak":
        bit = st.select_slider("Panjang tiap prima (bit)", [8, 16, 32, 64, 128, 256, 512, 1024], value=16)
        st.caption("Prima acak diuji dengan Miller–Rabin (di luar materi, agar kunci besar tetap cepat). "
                   "RSA nyata memakai n 2048 bit.")
        if st.button("🎲 Bangkitkan kunci acak", type="primary"):
            with st.spinner("Mencari bilangan prima…"):
                s.kunci = rsa.bangkitkan_kunci_acak(bit)
            ui.isi_ulang()
            st.rerun()
    else:
        with st.form(ui.kunci_widget("form_kunci"), border=False):
            c1, c2, c3 = st.columns(3)
            p = c1.text_input("p (prima)", value=str(K["p"]))
            q = c2.text_input("q (prima)", value=str(K["q"]))
            e = c3.text_input("e (kunci publik)", value=str(K["e"]))
            if st.form_submit_button("Bangkitkan kunci", type="primary"):
                try:
                    s.kunci = rsa.bangkitkan_kunci(ui.ke_int(p, "p"), ui.ke_int(q, "q"), ui.ke_int(e, "e"))
                    ui.isi_ulang()
                    st.rerun()
                except ValueError as err:
                    st.error(f"⚠️ {err}")

    K = s.kunci
    ui.langkah(2, "Hitung n dan φ(n)")
    ui.nilai_grid([
        ("p", K["p"], ""), ("q", K["q"], ""),
        ("n = p · q", K["n"], "publik"), ("φ(n) = (p−1)(q−1)", K["m"], ""),
    ])

    ui.langkah(3, "Cek PBB(φ(n), e) = 1", "algoritma Euclidean: sisa tak-nol terakhir adalah PBB")
    ui.tabel_euclid(K["m"], K["e"])
    st.caption(f"Sisa tak-nol terakhir = {rsa.pbb(K['m'], K['e'])}, jadi e relatif prima dengan φ(n) ✓")

    ui.langkah(4, "Hitung d dari ed ≡ 1 (mod φ(n))", "Euclidean diperluas (substitusi balik)")
    _, x, y = rsa.euclid_diperluas(K["e"], K["m"])
    k = (K["e"] * K["d"] - 1) // K["m"]
    st.code(f"{x} · {K['e']} + ({y}) · {K['m']} = 1\n"
            f"d = {x} mod {K['m']} = {K['d']}\n\n"
            f"cek: e · d = {K['e'] * K['d']} = {k} · {K['m']} + 1 ✓", language=None, wrap_lines=True)

    ui.nilai_grid([
        ("Kunci publik (e, n)", f"({K['e']}, {K['n']})", "publik"),
        ("Kunci privat (d, n)", f"({K['d']}, {K['n']})", "privat"),
    ])
