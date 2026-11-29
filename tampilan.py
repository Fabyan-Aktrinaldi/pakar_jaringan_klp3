"""Gaya tampilan bersama (CSS) untuk semua halaman. Hanya mengubah penampilan,
tidak menyentuh logika diagnosis maupun kunci widget."""
import random
import urllib.parse

import streamlit as st


def _jaringan_svg():
    """Latar pola jaringan (titik dan garis) buatan sendiri, bebas lisensi."""
    rnd = random.Random(7)
    w, h = 1600, 900
    pts = [(rnd.randint(0, w), rnd.randint(0, h)) for _ in range(48)]
    garis = []
    for x1, y1 in pts:
        dekat = sorted(pts, key=lambda p: (p[0] - x1) ** 2 + (p[1] - y1) ** 2)[1:4]
        garis += [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>' for x2, y2 in dekat]
    titik = "".join(f'<circle cx="{x}" cy="{y}" r="{rnd.choice((2, 3, 4))}"/>' for x, y in pts)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<g stroke="#7FE3E8" stroke-opacity=".30" stroke-width="1">{"".join(garis)}</g>'
           f'<g fill="#BFF6F4" fill-opacity=".8">{titik}</g></svg>')
    return urllib.parse.quote(svg)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stMarkdown, button, input, textarea {
    font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}
.stApp {
    background: url("data:image/svg+xml,__SVG__") center / cover fixed,
                linear-gradient(135deg, #06303A 0%, #0B5D6B 45%, #13909F 100%);
    background-attachment: fixed;
}
.block-container {
    max-width: 860px; margin: 1.2rem auto 2rem; padding: 2rem 2.2rem 2.4rem !important;
    background: rgba(255, 255, 255, .965); border-radius: 26px;
    box-shadow: 0 24px 60px rgba(3, 30, 38, .38);
}
@media (max-width: 640px) { .block-container { padding: 1.2rem 1rem 1.6rem !important; margin: .4rem; } }
header[data-testid="stHeader"] { background: rgba(255, 255, 255, .92); backdrop-filter: blur(6px); }

/* ---------- hero ---------- */
.hero {
    display: flex; gap: 22px; align-items: center; padding: 28px 30px; margin-bottom: 16px;
    border-radius: 22px; color: #fff;
    background: linear-gradient(135deg, #0A4F5C 0%, #12879B 55%, #2BB8AE 100%);
    box-shadow: 0 14px 34px rgba(10, 79, 92, .28);
}
.hero-ikon {
    flex: 0 0 auto; width: 78px; height: 78px; border-radius: 22px; font-size: 2.6rem;
    display: flex; align-items: center; justify-content: center;
    background: rgba(255, 255, 255, .16); border: 1px solid rgba(255, 255, 255, .25);
}
.hero h1 { margin: 0 0 6px; padding: 0; font-size: 1.65rem; line-height: 1.25; font-weight: 800; color: #fff; }
.hero p { margin: 0 0 12px; font-size: .98rem; opacity: .93; color: #fff; }
.chip {
    display: inline-block; margin: 0 6px 4px 0; padding: 3px 12px; border-radius: 999px;
    font-size: .76rem; font-weight: 600; color: #fff;
    background: rgba(255, 255, 255, .17); border: 1px solid rgba(255, 255, 255, .3);
}
@media (max-width: 640px) { .hero { flex-direction: column; align-items: flex-start; } }

/* ---------- langkah ---------- */
.langkah-baris { display: flex; gap: 12px; margin: 4px 0 8px; flex-wrap: wrap; }
.langkah {
    flex: 1 1 160px; display: flex; gap: 12px; align-items: center; padding: 12px 14px;
    background: #fff; border: 1px solid #DCE9ED; border-radius: 14px;
    box-shadow: 0 2px 8px rgba(15, 80, 95, .06);
}
.langkah b.no {
    flex: 0 0 auto; width: 30px; height: 30px; border-radius: 50%; color: #fff;
    display: flex; align-items: center; justify-content: center; font-size: .9rem;
    background: linear-gradient(135deg, #12879B, #2BB8AE);
}
.langkah span { font-size: .9rem; color: #27434B; line-height: 1.3; }

/* ---------- panel judul gejala ---------- */
.panel-judul {
    margin: 6px 0 4px; padding: 16px 20px; border-radius: 16px;
    background: linear-gradient(135deg, #F0F8FA, #E1F1F4); border: 1px solid #CFE4E9;
}
.panel-judul .baris { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.panel-judul h3 { margin: 0; padding: 0; font-size: 1.25rem; font-weight: 800; color: #0A4F5C; }
.panel-judul .angka { font-size: .88rem; font-weight: 700; color: #0A4F5C; }
.bar { height: 8px; margin-top: 12px; border-radius: 99px; background: #CFE4E9; overflow: hidden; }
.bar > i { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #12879B, #2BB8AE); }

/* ---------- kelompok gejala ---------- */
.grup {
    display: flex; align-items: center; gap: 10px; margin: 26px 0 10px;
    font-size: 1.05rem; font-weight: 700; color: #0A4F5C;
}
.grup::after { content: ""; flex: 1; height: 1px; background: #CFE1E6; }
.grup .ikon {
    width: 34px; height: 34px; border-radius: 10px; font-size: 1.1rem;
    display: flex; align-items: center; justify-content: center; background: #DDF1F3;
}
.pertanyaan { font-weight: 700; color: #16323A; line-height: 1.4; margin: 0; }
.pertanyaan .kode {
    display: inline-block; margin-right: 8px; padding: 1px 8px; border-radius: 8px;
    font-size: .75rem; font-weight: 700; color: #0A4F5C; background: #DDF1F3;
}
.hitung {
    display: inline-block; margin: 6px 0 2px; padding: 6px 14px; border-radius: 999px;
    font-size: .88rem; font-weight: 600; color: #0A4F5C; background: #DDF1F3;
}

/* ---------- komponen bawaan ---------- */
.stButton > button, .stDownloadButton > button {
    border-radius: 12px; font-weight: 700; padding: .62rem 1rem; border: 1px solid #C9DDE2;
    transition: transform .08s ease, box-shadow .15s ease;
}
.stButton > button:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(15, 80, 95, .16); }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
    border: none; color: #fff; background: linear-gradient(135deg, #0F8A9D, #20A9A6);
}
div[data-testid="stAlert"] { border-radius: 14px; }
div[data-testid="stExpander"] { border-radius: 14px; background: #fff; }
div[data-testid="stMetric"] {
    background: #fff; border: 1px solid #DCE9ED; border-radius: 14px; padding: 12px 16px;
    box-shadow: 0 2px 8px rgba(15, 80, 95, .06);
}
div[data-testid="stMetricValue"] { font-size: 1.9rem; }
div[data-testid="stMetricLabel"] p { font-size: .85rem; white-space: normal; }
section[data-testid="stSidebar"] { border-right: 1px solid #D5E5E9; }

/* ---------- sidebar ---------- */
.badge { display: inline-block; padding: 2px 12px; border-radius: 999px; font-size: .8rem; font-weight: 700; }
.badge.ok { background: #DDF5E6; color: #14683A; }
.badge.alt { background: #FFF0D2; color: #8A5A00; }
.stat-baris { display: flex; gap: 8px; margin-top: 10px; }
.stat { flex: 1; text-align: center; padding: 10px 4px; background: #fff; border-radius: 12px; border: 1px solid #DCE9ED; }
.stat b { display: block; font-size: 1.35rem; color: #0A4F5C; }
.stat span { font-size: .72rem; color: #4A6770; }
.kaki { margin-top: 28px; text-align: center; font-size: .8rem; color: #6A8189; }
</style>
"""


def pasang_gaya(lebar=False):
    """lebar=True untuk halaman bertabel lebar (Admin)."""
    extra = "<style>.block-container { max-width: 1200px; }</style>" if lebar else ""
    st.markdown(CSS.replace("__SVG__", _jaringan_svg()) + extra, unsafe_allow_html=True)
