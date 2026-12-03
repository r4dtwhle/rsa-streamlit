"""Tab 4 — Tanda tangan digital.

Peran kunci dibalik dari enkripsi:
  tanda tangan : s = h^d mod n   (kunci PRIVAT, hanya pemilik)
  verifikasi   : s^e mod n == h  (kunci PUBLIK, siapa saja)
h = SHA-256(pesan) sebagai SATU bilangan, direduksi mod n. Hash tidak
ditandatangani per karakter, karena cara itu bisa dipalsukan.
"""

import difflib
import hashlib

import streamlit as st

import rsa_core as rsa
import ui


def _sorot_perubahan(lama, baru):
    a, b = lama.split(), baru.split()
    out = []
    for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, b).get_opcodes():
        if op == "equal":
            out.append(ui.e_(" ".join(a[a1:a2])))
            continue
        if a2 > a1:
            out.append(f"<del>{ui.e_(' '.join(a[a1:a2]))}</del>")
        if b2 > b1:
            out.append(f"<ins>{ui.e_(' '.join(b[b1:b2]))}</ins>")
    return " ".join(out)


def render():
    s = st.session_state
    K = s.kunci

    kiri, kanan = st.columns(2, gap="large")

    # ------------------------------------------------------------------ tanda tangani
    with kiri:
        st.markdown("#### ✍️ Tanda tangani")
        st.caption("Oleh pemilik, dengan kunci privat (d, n).")
        pesan = st.text_area("Pesan", value=s.ttd_pesan, key=ui.kunci_widget("ttd_pesan"), height=100)
        c1, c2 = st.columns(2)
        d_in = c1.text_input("d", value=str(K["d"]), key=ui.kunci_widget("ttd_d"))
        n_in = c2.text_input("n", value=str(K["n"]), key=ui.kunci_widget("ttd_n"))
        if st.button("Buat tanda tangan", type="primary"):
            s.ttd_pesan = pesan
            s.ttd_jalan = (pesan, d_in, n_in)

        if s.get("ttd_jalan"):
            try:
                t_pesan, t_d, t_n = s.ttd_jalan
                d, n = ui.ke_int(t_d, "d"), ui.ke_int(t_n, "n")
                if not t_pesan:
                    raise ValueError("Pesan masih kosong.")
                hex_hash = hashlib.sha256(t_pesan.encode("utf-8")).hexdigest()
                h, sig = rsa.tanda_tangan(t_pesan, d, n)
            except ValueError as err:
                st.error(f"⚠️ {err}")
            else:
                st.markdown("**① SHA-256(pesan)**, satu bilangan 256 bit")
                st.code(hex_hash, language=None, wrap_lines=True)
                st.markdown("**② h = hash mod n**, agar 0 ≤ h < n")
                st.code(f"h = {h}", language=None, wrap_lines=True)
                st.markdown("**③ s = hᵈ mod n**")
                st.code(f"s = {h}^{d} mod {n}", language=None, wrap_lines=True)
                ui.hasil_besar("Tanda tangan s", sig, "privat")
                if st.button("Kirim ke verifikasi →"):
                    s.ver = {"pesan": t_pesan, "s": str(sig), "pembanding": t_pesan}
                    s.pop("ver_jalan", None)
                    ui.isi_ulang()
                    st.rerun()

    # ------------------------------------------------------------------ verifikasi
    with kanan:
        st.markdown("#### 🔍 Verifikasi")
        st.caption("Oleh siapa saja, dengan kunci publik (e, n).")
        v_pesan = st.text_area("Pesan yang diterima", value=s.ver["pesan"], key=ui.kunci_widget("ver_pesan"),
                               height=100, help="Coba ubah satu kata untuk mensimulasikan pemalsuan.")
        v_s = st.text_input("Tanda tangan s", value=s.ver["s"], key=ui.kunci_widget("ver_s"))
        c1, c2 = st.columns(2)
        e_in = c1.text_input("e", value=str(K["e"]), key=ui.kunci_widget("ver_e"))
        n2_in = c2.text_input("n ", value=str(K["n"]), key=ui.kunci_widget("ver_n"))
        if st.button("Verifikasi", type="primary"):
            s.ver_jalan = (v_pesan, v_s, e_in, n2_in)

        if s.get("ver_jalan"):
            try:
                vp, vs, ve, vn = s.ver_jalan
                e, n, sig = ui.ke_int(ve, "e"), ui.ke_int(vn, "n"), ui.ke_int(vs, "Tanda tangan")
                sah, h1, h2 = rsa.verifikasi(vp, sig, e, n)
            except ValueError as err:
                st.error(f"⚠️ {err}")
            else:
                st.code(f"h  = SHA-256(pesan) mod n = {h1}\nh' = s^e mod n           = {h2}",
                        language=None, wrap_lines=True)
                if sah:
                    ui.hasil("<div class='judul-kecil'>Sah</div>h = h' — pesan asli, tidak berubah, dan "
                             "ditandatangani pemilik kunci privat.", "ok")
                else:
                    ui.hasil("<div class='judul-kecil'>Tidak sah</div>h ≠ h' — pesan diubah, tanda tangan palsu, "
                             "atau kunci publik tidak cocok.", "gagal")
                asli = s.ver["pembanding"]
                if asli and asli != vp:
                    st.markdown("**Perubahan dibanding pesan yang ditandatangani**")
                    st.markdown(f"<div class='diff'>{_sorot_perubahan(asli, vp)}</div>", unsafe_allow_html=True)

    st.caption("Karena h direduksi mod n, kunci kecil (mis. n = 3337) masih bisa mengalami tabrakan hash "
               "(peluang ±1/n). RSA nyata memakai n 2048 bit dan padding standar (PSS).")
