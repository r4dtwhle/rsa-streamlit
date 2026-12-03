"""
app.py — Aplikasi Streamlit algoritma RSA (Matematika Diskrit, Week 11).

Satu halaman dengan lima tab:
  1 Kunci · 2 Enkripsi · 3 Dekripsi · 4 Tanda Tangan · 5 Pecahkan
Matematika RSA ada di rsa_core.py, komponen tampilan di ui.py, isi tab di folder tab/.

Jalankan lokal:  streamlit run app.py
"""

import streamlit as st

import ui
from tab import dekripsi, enkripsi, kunci, pecahkan, tanda_tangan

st.set_page_config(page_title="Algoritma RSA — Matematika Diskrit", page_icon="🔐", layout="wide")
ui.siapkan()
ui.sidebar()
ui.kepala()

daftar_tab = st.tabs(["1 · Kunci", "2 · Enkripsi", "3 · Dekripsi", "4 · Tanda Tangan", "5 · Pecahkan RSA"])
for wadah, modul in zip(daftar_tab, [kunci, enkripsi, dekripsi, tanda_tangan, pecahkan]):
    with wadah:
        modul.render()
