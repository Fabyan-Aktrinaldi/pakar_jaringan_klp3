"""Sistem Pakar Diagnosis Gangguan Jaringan WiFi dan LAN Skala Kecil.

Jalankan:  streamlit run app.py
Basis pengetahuan dibaca dari MySQL (Laragon); bila tidak tersedia, otomatis
memakai SQLite (lihat db.py). Tampilan diatur di tampilan.py dan .streamlit/config.toml.
"""
import html

import streamlit as st

import db
import inferensi
import tampilan
import tunnel

st.set_page_config(page_title="Sistem Pakar Gangguan Jaringan", page_icon="🛜", layout="centered")
tampilan.pasang_gaya()


@st.cache_resource(show_spinner="Memuat basis pengetahuan...")
def muat():
    """Basis pengetahuan dimuat sekali lalu koneksi ditutup (aman untuk SQLite
    yang tidak boleh dipakai lintas thread)."""
    conn, nama_db, catatan = db.get_connection()
    try:
        kb = db.muat_pengetahuan(conn)
    finally:
        conn.close()
    return kb, nama_db, catatan


kb, nama_db, catatan = muat()

# Versi kunci widget: dinaikkan saat "Ulangi konsultasi" agar semua jawaban kembali ke Tidak.
st.session_state.setdefault("versi", 0)
st.session_state.setdefault("hasil", None)


def hapus_hasil():
    st.session_state["hasil"] = None


def ulangi():
    st.session_state["versi"] += 1
    st.session_state["hasil"] = None


# Kelompok gejala hanya untuk penataan tampilan (tidak memengaruhi aturan).
KELOMPOK = [
    ("📟", "Modem dan router", ("G01", "G02", "G03", "G04", "G05")),
    ("🔌", "Kabel LAN", ("G06", "G07", "G08")),
    ("📶", "WiFi dan access point", ("G09", "G10", "G11", "G12")),
    ("🔢", "Alamat IP", ("G13", "G14", "G15", "G16", "G17")),
    ("⚡", "Kecepatan dan beban jaringan", ("G18", "G19")),
]
KELOMPOK_DARI = {kode: (ikon, nama) for ikon, nama, kodes in KELOMPOK for kode in kodes}

# ---------------- Sisi samping ----------------
with st.sidebar:
    st.markdown("### Informasi sistem")
    kelas = "ok" if nama_db == "MySQL" else "alt"
    st.markdown(f'Basis data aktif: <span class="badge {kelas}">{nama_db}</span>', unsafe_allow_html=True)
    if catatan:
        st.caption(catatan)
    st.markdown(
        f'<div class="stat-baris">'
        f'<div class="stat"><b>{len(kb["gangguan"])}</b><span>Gangguan</span></div>'
        f'<div class="stat"><b>{len(kb["gejala"])}</b><span>Gejala</span></div>'
        f'<div class="stat"><b>{len(kb["aturan"])}</b><span>Aturan</span></div></div>',
        unsafe_allow_html=True)
    st.markdown('<div class="kaki">Menu <b>Istilah Jaringan</b> menjelaskan perangkat dan istilah teknis.</div>',
                unsafe_allow_html=True)
    tunnel.tampilkan_akses_publik()

# ---------------- Kepala halaman ----------------
st.markdown(
    '<div class="hero"><div class="hero-ikon">🛜</div><div>'
    '<h1>Sistem Pakar Diagnosis Gangguan Jaringan</h1>'
    '<p>Temukan kemungkinan penyebab gangguan WiFi dan LAN di rumah atau kantor kecil Anda.</p>'
    '<span class="chip">WiFi dan LAN skala kecil</span><span class="chip">Forward chaining</span>'
    f'<span class="chip">{len(kb["aturan"])} aturan pakar</span></div></div>',
    unsafe_allow_html=True)

with st.expander("Petunjuk penggunaan", expanded=True):
    st.markdown(
        '<div class="langkah-baris">'
        '<div class="langkah"><b class="no">1</b><span>Jawab <b>Ya</b> atau <b>Tidak</b> pada setiap pertanyaan</span></div>'
        '<div class="langkah"><b class="no">2</b><span>Tekan tombol <b>Diagnosis</b></span></div>'
        '<div class="langkah"><b class="no">3</b><span>Baca diagnosis dan <b>solusi awal</b></span></div></div>',
        unsafe_allow_html=True)
    st.markdown(
        "Di bawah tiap pertanyaan ada **Cara memeriksa** bila Anda belum yakin. "
        "Buka **Penjelasan hasil** untuk melihat gejala dan aturan yang dipakai, "
        "dan tekan **Ulangi konsultasi** untuk memulai dari awal.\n\n"
        "Hasil ini adalah diagnosis awal dan tidak menggantikan pemeriksaan teknisi."
    )

# ---------------- Daftar gejala ----------------
penghitung = st.empty()   # panel judul + penghitung, diisi setelah semua jawaban terbaca
dipilih = []
kelompok_sekarang = None
for kode, g in kb["gejala"].items():
    ikon, nama = KELOMPOK_DARI.get(kode, ("🔎", "Gejala lain"))
    if nama != kelompok_sekarang:
        kelompok_sekarang = nama
        st.markdown(f'<div class="grup"><span class="ikon">{ikon}</span>{nama}</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(f'<p class="pertanyaan"><span class="kode">{kode}</span>{html.escape(g["pertanyaan"])}</p>',
                    unsafe_allow_html=True)
        st.caption(f"Cara memeriksa: {g['cara_cek']}")
        jawaban = st.radio(
            g["pertanyaan"], ["Tidak", "Ya"], horizontal=True, label_visibility="collapsed",
            key=f"{kode}_{st.session_state['versi']}", on_change=hapus_hasil)
    if jawaban == "Ya":
        dipilih.append(kode)

_pct = round(100 * len(dipilih) / max(len(kb["gejala"]), 1))
penghitung.markdown(
    '<div class="panel-judul"><div class="baris"><h3>Daftar gejala</h3>'
    f'<span class="angka">Dijawab Ya: {len(dipilih)} dari {len(kb["gejala"])}</span></div>'
    f'<div class="bar"><i style="width:{_pct}%"></i></div></div>',
    unsafe_allow_html=True)

st.write("")
kiri, kanan = st.columns(2)
if kiri.button("Diagnosis", type="primary", use_container_width=True):
    st.session_state["hasil"] = inferensi.diagnosa(kb, dipilih)
    try:  # catat riwayat; kegagalan mencatat tidak boleh mengganggu diagnosis
        _c = db.get_connection(nama_db.lower())[0]
        db.simpan_riwayat(_c, st.session_state["hasil"], nama_db)
        _c.close()
    except Exception as e:  # noqa: BLE001
        st.warning(f"Riwayat konsultasi tidak tersimpan: {e}")
kanan.button("Ulangi konsultasi", on_click=ulangi, use_container_width=True)

# ---------------- Hasil ----------------
hasil = st.session_state["hasil"]
if hasil is not None:
    st.divider()
    st.subheader("Hasil diagnosis")

    if hasil["status"] == "belum_teridentifikasi":
        if not hasil["gejala"]:
            st.warning("Gangguan belum teridentifikasi. Belum ada gejala yang dipilih.")
        else:
            st.warning("Gangguan belum teridentifikasi. Gejala yang dipilih belum memenuhi "
                       "aturan mana pun. Coba periksa kembali gejala lain pada jaringan Anda.")
    else:
        u = hasil["utama"]
        st.success(f"**Diagnosis utama: {u['nama']}** ({u['gangguan']})")
        with st.container(border=True):
            st.markdown("**Solusi awal**")
            for s in u["solusi"]:
                st.markdown(f"- {s['teks']}")
        st.info("Bila masalah belum teratasi setelah solusi awal, hubungi teknisi jaringan atau penyedia internet Anda.")

        if hasil["lainnya"]:
            st.markdown("**Kemungkinan lain**")
            for x in hasil["lainnya"]:
                with st.expander(f"{x['nama']} ({x['gangguan']})"):
                    for s in x["solusi"]:
                        st.markdown(f"- {s['teks']}")

    with st.expander("Penjelasan hasil"):
        st.markdown("**Gejala yang dipilih (Ya)**")
        if hasil["gejala"]:
            for kode in hasil["gejala"]:
                nama = kb["gejala"].get(kode, {}).get("nama", "")
                st.markdown(f"- {kode}: {nama}")
        else:
            st.markdown("- Tidak ada")
        st.markdown("**Aturan yang terpenuhi**")
        if hasil["terpenuhi"]:
            for a in hasil["terpenuhi"]:
                st.markdown(f"- {a['aturan']}: IF {' AND '.join(a['jika'])} THEN {a['gangguan']}")
        else:
            st.markdown("- Tidak ada aturan yang terpenuhi")

st.markdown('<div class="kaki">Sistem Pakar Diagnosis Gangguan Jaringan · Forward Chaining · '
            'UHO Ilmu Komputer</div>', unsafe_allow_html=True)
