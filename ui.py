"""
ui.py — Tema, komponen tampilan, dan state bersama untuk semua tab.
Tidak berisi matematika RSA (semuanya di rsa_core.py).
"""

import html

import pandas as pd
import streamlit as st

import rsa_core as rsa

MODE_ENCODING = {
    "ASCII 2 digit · sesuai slide": 2,
    "ASCII 3 digit · semua karakter": 3,
}
MODE_SLIDE = list(MODE_ENCODING)[0]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');
:root {
  --navy:#0F1B2D; --teks:#1C2533; --redup:#5B6676; --garis:#E3E7EE; --latar:#F6F7F9;
  --teal:#0E9F8E; --teal-muda:#E3F5F2; --amber:#C9821C; --amber-muda:#FBF0DD;
  --merah:#C2413A; --merah-muda:#FBE7E5;
}
html, body, p, li, label, .stMarkdown { font-family:'Inter', sans-serif; }
h1, h2, h3, .serif { font-family:'Fraunces', Georgia, serif !important; letter-spacing:-.01em; }
code, pre, .mono, input, textarea { font-family:'JetBrains Mono', monospace !important; }

/* Kepala halaman */
.kepala { padding:6px 0 4px; }
.kepala .eyebrow { font:600 .72rem 'Inter'; letter-spacing:.14em; text-transform:uppercase; color:var(--teal); }
.kepala h1 { font-size:2.5rem; margin:.15rem 0 .35rem; color:var(--navy); line-height:1.1; padding:0; }
.kepala p { color:var(--redup); max-width:620px; margin:0; }
.rumus { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 6px; }
.rumus span { background:#fff; border:1px solid var(--garis); border-radius:999px; padding:4px 12px;
              font:500 .8rem 'JetBrains Mono', monospace; color:var(--navy); }

/* Judul langkah bernomor */
.langkah { display:flex; gap:12px; align-items:flex-start; margin:22px 0 10px; }
.langkah .no { flex:none; width:30px; height:30px; border-radius:50%; background:var(--navy); color:#fff;
               display:flex; align-items:center; justify-content:center; font:600 .85rem 'Inter'; margin-top:2px; }
.langkah h3 { margin:0; font-size:1.2rem; color:var(--navy); padding:0; }
.langkah small { color:var(--redup); }

/* Kartu nilai */
.nilai-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(140px, 1fr)); gap:12px; margin:6px 0 4px; }
.nilai { background:#fff; border:1px solid var(--garis); border-radius:14px; padding:14px 16px;
         box-shadow:0 1px 2px rgba(15,27,45,.04); min-width:0; }
.nilai .lbl { font:500 .72rem 'Inter'; color:var(--redup); text-transform:uppercase; letter-spacing:.06em; }
.nilai .isi { font:600 1.25rem 'JetBrains Mono', monospace; color:var(--navy); word-break:break-all; margin-top:4px; }
.nilai.publik { border-top:3px solid var(--teal); }
.nilai.privat { border-top:3px solid var(--amber); }

/* Kotak hasil */
.hasil { border-radius:14px; padding:14px 18px; margin:12px 0; border:1px solid var(--garis); background:#fff; }
.hasil.ok { background:var(--teal-muda); border-color:#BFE6DF; }
.hasil.gagal { background:var(--merah-muda); border-color:#F2C6C1; }
.hasil.privat { background:var(--amber-muda); border-color:#F0D9AE; }
.hasil .judul-kecil { font:600 .72rem 'Inter'; letter-spacing:.1em; text-transform:uppercase; color:var(--redup); }
.hasil .besar { font:600 1.45rem 'JetBrains Mono', monospace; color:var(--navy); word-break:break-word;
                white-space:pre-wrap; margin-top:4px; }

.diff { background:#fff; border:1px solid var(--garis); border-radius:14px; padding:12px 16px; line-height:2; }
.diff del { background:var(--merah-muda); color:var(--merah); padding:2px 4px; border-radius:4px; }
.diff ins { background:var(--teal-muda); color:#0A6F63; text-decoration:none; padding:2px 4px; border-radius:4px; }

/* Widget */
.stButton button, .stFormSubmitButton button { border-radius:10px !important; font-weight:600; }
[data-baseweb="input"], [data-baseweb="textarea"] { border-radius:10px !important; }
[data-testid="stExpander"] details { border-radius:14px !important; background:#fff; }
.stTabs [data-baseweb="tab-list"] { gap:4px; border-bottom:1px solid var(--garis); }
.stTabs [data-baseweb="tab"] { font-weight:600; padding:10px 14px; }

/* Sidebar gelap */
[data-testid="stSidebar"] .kunci-sb { border:1px solid rgba(255,255,255,.14); border-radius:12px; padding:12px 14px;
                                      margin-bottom:10px; }
[data-testid="stSidebar"] .kunci-sb .lbl { font:600 .7rem 'Inter'; letter-spacing:.12em; text-transform:uppercase; }
[data-testid="stSidebar"] .kunci-sb .isi { font:500 .82rem 'JetBrains Mono', monospace; word-break:break-all;
                                           color:#fff; margin-top:4px; line-height:1.5; }
[data-testid="stSidebar"] .publik .lbl { color:#5FD3C3; }
[data-testid="stSidebar"] .privat .lbl { color:#F2B95E; }
</style>
"""


# ---------------------------------------------------------------------------
# State bersama
# ---------------------------------------------------------------------------
def siapkan():
    """Pasang gaya dan isi state awal (kunci contoh materi: p = 47, q = 71, e = 79)."""
    st.markdown(CSS, unsafe_allow_html=True)
    s = st.session_state
    if "kunci" not in s:
        s.kunci = rsa.bangkitkan_kunci(47, 71, 79)
        s.mode_enc = MODE_SLIDE
        s.rev = 0              # naik setiap kali isi form diubah oleh program
        s.enc_teks = "HARI INI"
        s.cipher = ""
        s.ttd_pesan = "Dokumen ini asli dan sah"
        s.ver = {"pesan": "", "s": "", "pembanding": ""}


def kunci_widget(nama):
    """Key widget yang berganti saat program mengisi ulang form."""
    return f"{nama}_{st.session_state.rev}"


def isi_ulang():
    st.session_state.rev += 1


def lebar():
    return MODE_ENCODING[st.session_state.mode_enc]


def contoh_materi():
    """Isi semua tab dengan contoh slide 22–26."""
    s = st.session_state
    s.kunci = rsa.bangkitkan_kunci(47, 71, 79)
    s.mode_enc = MODE_SLIDE
    s.enc_teks = "HARI INI"
    s.cipher = "215 776 1743 933 1731 158"
    for k in ("enc_jalan", "dek_jalan"):
        s.pop(k, None)
    isi_ulang()


# ---------------------------------------------------------------------------
# Komponen
# ---------------------------------------------------------------------------
def e_(x):
    return html.escape(str(x))


def kepala():
    st.markdown(
        "<div class='kepala'><div class='eyebrow'>Matematika Diskrit · Teori Bilangan</div>"
        "<h1>Algoritma RSA</h1>"
        "<p>Kriptografi kunci publik Rivest–Shamir–Adleman: bangkitkan kunci, enkripsi, dekripsi, "
        "dan tanda tangan digital, lengkap dengan langkah hitungnya.</p>"
        "<div class='rumus'><span>n = p·q</span><span>φ(n) = (p−1)(q−1)</span><span>ed ≡ 1 (mod φ(n))</span>"
        "<span>c = pᵉ mod n</span><span>p = cᵈ mod n</span><span>s = hᵈ mod n</span></div></div>",
        unsafe_allow_html=True,
    )


def langkah(no, judul, ket=""):
    st.markdown(f"<div class='langkah'><div class='no'>{e_(no)}</div><div><h3>{e_(judul)}</h3>"
                f"<small>{ket}</small></div></div>", unsafe_allow_html=True)


def hasil(isi, jenis="ok"):
    st.markdown(f"<div class='hasil {jenis}'>{isi}</div>", unsafe_allow_html=True)


def hasil_besar(judul, nilai, jenis="ok"):
    hasil(f"<div class='judul-kecil'>{e_(judul)}</div><div class='besar'>{e_(nilai)}</div>", jenis)


def nilai_grid(daftar):
    """daftar: list (label, nilai, kelas_tambahan)."""
    isi = "".join(f"<div class='nilai {k}'><div class='lbl'>{e_(l)}</div><div class='isi'>{e_(v)}</div></div>"
                  for l, v, k in daftar)
    st.markdown(f"<div class='nilai-grid'>{isi}</div>", unsafe_allow_html=True)


def sidebar():
    K = st.session_state.kunci
    with st.sidebar:
        st.markdown("### 🔑 Kunci aktif")
        st.markdown(
            f"<div class='kunci-sb publik'><div class='lbl'>Kunci publik · diumumkan</div>"
            f"<div class='isi'>e = {e_(K['e'])}<br>n = {e_(K['n'])}</div></div>"
            f"<div class='kunci-sb privat'><div class='lbl'>Kunci privat · rahasia</div>"
            f"<div class='isi'>d = {e_(K['d'])}</div></div>",
            unsafe_allow_html=True,
        )
        st.caption(f"n berukuran {K['n'].bit_length()} bit ({len(str(K['n']))} digit).")
        st.divider()
        daftar = list(MODE_ENCODING)
        st.session_state.mode_enc = st.radio(
            "Encoding teks → angka", daftar, index=daftar.index(st.session_state.mode_enc),
            key=kunci_widget("mode"),
            help="2 digit sama persis dengan slide (kode 32–99: huruf besar, angka, spasi). "
                 "3 digit mendukung semua karakter, termasuk huruf kecil.")
        st.button("📘 Muat contoh materi (HARI INI)", on_click=contoh_materi, width="stretch",
                  help="p = 47, q = 71, e = 79, encoding 2 digit (slide 22–26)")


def ke_int(teks, nama):
    try:
        return int(str(teks).strip())
    except ValueError:
        raise ValueError(f"{nama} harus berupa bilangan bulat.")


def tabel_euclid(a, b, maks=25):
    baris = rsa.langkah_euclid(a, b)
    teks = [f"{x} = {q} · {y} + {r}" for x, q, y, r in baris[:maks]]
    if len(baris) > maks:
        teks.append(f"… ({len(baris) - maks} langkah lagi)")
    st.code("\n".join(teks), language=None, wrap_lines=True)


def tabel_pangkat(b, e, n, simbol):
    """Langkah square-and-multiply seperti slide 25."""
    j = rsa.jejak_pangkat(b, e, n)
    if len(j["suku"]) > 64:
        st.info(f"Pangkat {simbol} punya {len(j['suku'])} bit, terlalu panjang untuk ditampilkan. "
                "Coba kunci kecil (mis. contoh materi).")
        return
    pakai = [str(s[0]) for s in j["suku"] if s[2]]
    st.markdown(f"**1 · {simbol} = {e} dalam biner:** `{j['biner']}` → {e} = {' + '.join(reversed(pakai))}")
    st.markdown(f"**2 · Kuadratkan berulang (mod {n})**, baris ✅ adalah bit bernilai 1")
    st.dataframe(
        pd.DataFrame([{"pangkat": f"{b}^{k}", f"nilai mod {n}": str(v), "dipakai": "✅" if p else ""}
                      for k, v, p in j["suku"]]),
        hide_index=True, width="stretch",
    )
    dipakai = " × ".join(str(v) for _, v, p in j["suku"] if p)
    st.markdown(f"**3 · Kalikan yang ✅ (mod {n}):** {dipakai} ≡ **{j['hasil']}**")
    st.caption(f"Hanya {len(j['suku']) - 1} pengkuadratan + {len(pakai) - 1} perkalian, bukan {e - 1} perkalian.")


def teks_terbaca(teks):
    """False jika hasil dekripsi mengandung karakter kontrol (tanda kunci/mode salah)."""
    return all(ch.isprintable() or ch in "\n\t" for ch in teks)
