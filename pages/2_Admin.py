"""Halaman Admin (hanya-baca): ringkasan, statistik, riwayat konsultasi, gejala, aturan, gangguan.

Tidak ada fitur mengubah basis pengetahuan. Satu-satunya aksi tulis adalah
menghapus riwayat konsultasi (untuk mengosongkan data uji coba).
Kata sandi: variabel lingkungan / secrets PAKAR_ADMIN_PASSWORD (bawaan admin123, hanya untuk uji lokal).
"""
import csv
import hmac
import io
import os
from collections import Counter

import pandas as pd
import streamlit as st

import db

st.set_page_config(page_title="Admin", page_icon="🔒", layout="wide")
import tampilan  # noqa: E402

tampilan.pasang_gaya(lebar=True)

# Ganti kata sandi di sini, atau atur variabel lingkungan PAKAR_ADMIN_PASSWORD.
KATA_SANDI = os.environ.get("PAKAR_ADMIN_PASSWORD", "admin123")


def masuk():
    if hmac.compare_digest(st.session_state.get("pw", ""), KATA_SANDI):
        st.session_state["admin_ok"] = True
        st.session_state["salah"] = False
    else:
        st.session_state["salah"] = True
    st.session_state["pw"] = ""


def keluar():
    st.session_state["admin_ok"] = False


def kartu(kolom, judul, nilai, bantuan=None):
    """Kartu ringkasan (st.metric dengan bingkai bila versi Streamlit mendukung)."""
    try:
        kolom.metric(judul, nilai, help=bantuan, border=True)
    except TypeError:
        kolom.metric(judul, nilai, help=bantuan)


# ---------------- Login ----------------
st.markdown(
    '<div class="hero"><div class="hero-ikon">🔒</div><div><h1>Dasbor Admin</h1>'
    '<p>Pantau konsultasi pengguna dan lihat isi basis pengetahuan. Halaman ini hanya-baca.</p>'
    '<span class="chip">Statistik</span><span class="chip">Riwayat</span>'
    '<span class="chip">Basis pengetahuan</span></div></div>', unsafe_allow_html=True)

if not st.session_state.get("admin_ok"):
    st.text_input("Kata sandi", type="password", key="pw")
    st.button("Masuk", on_click=masuk)
    if st.session_state.get("salah"):
        st.error("Kata sandi salah.")
    st.stop()

st.button("Keluar", on_click=keluar)
otomatis = st.toggle("Segarkan data otomatis (tiap 5 detik)", value=True, key="otomatis")


def dasbor():
    # ---------------- Data ----------------
    @st.cache_resource(show_spinner="Memuat basis pengetahuan...")
    def muat():
        conn, nama_db, catatan = db.get_connection()
        try:
            kb = db.muat_pengetahuan(conn)
        finally:
            conn.close()
        return kb, nama_db, catatan


    kb, nama_db, catatan = muat()
    # Riwayat dibaca segar pada setiap tampilan (tidak di-cache).
    conn = db.get_connection(nama_db.lower())[0]
    try:
        riwayat = db.baca_riwayat(conn)
    finally:
        conn.close()

    nama_gangguan = {k: v["nama"] for k, v in kb["gangguan"].items()}
    nama_gejala = {k: v["nama"] for k, v in kb["gejala"].items()}
    KOLOM = ["id", "waktu", "gejala", "status", "diagnosis_utama", "kemungkinan_lain", "aturan_terpenuhi", "basis_data"]
    df = pd.DataFrame(riwayat, columns=KOLOM)
    df["diagnosis_utama"] = df["diagnosis_utama"].fillna("")

    total = len(riwayat)
    ok = int((df["status"] == "teridentifikasi").sum()) if total else 0
    belum = total - ok

    # ---------------- Kartu ringkasan ----------------
    baris = st.columns(5)
    kartu(baris[0], "💬 Total konsultasi", total)
    kartu(baris[1], "✅ Teridentifikasi", f"{ok / total:.0%}" if total else "0%",
          f"{ok} dari {total} konsultasi menghasilkan diagnosis; {belum} belum teridentifikasi.")
    kartu(baris[2], "🩺 Jenis gangguan", len(kb["gangguan"]))
    kartu(baris[3], "📋 Gejala", len(kb["gejala"]))
    kartu(baris[4], "📐 Aturan", len(kb["aturan"]))

    tab_stat, tab_riw, tab_gejala, tab_aturan, tab_gangguan, tab_sistem = st.tabs(
        ["Statistik", "Riwayat konsultasi", "Gejala", "Aturan", "Gangguan dan solusi", "Sistem"])

    # ---------------- Statistik ----------------
    with tab_stat:
        st.markdown("**Statistik hasil diagnosis**")
        if total == 0:
            st.info("Belum ada riwayat konsultasi. Lakukan diagnosis di halaman utama terlebih dahulu.")
        else:
            hitung = Counter(df.loc[df["diagnosis_utama"] != "", "diagnosis_utama"])
            data_grafik = {k: hitung.get(k, 0) for k in nama_gangguan}
            data_grafik["Belum"] = belum
            st.bar_chart(pd.Series(data_grafik), color="#12879B")
            st.caption("Jumlah konsultasi menurut diagnosis utama. Batang \"Belum\" adalah konsultasi yang belum menghasilkan diagnosis.")

            st.markdown("**Ringkasan per gangguan**")
            ringkas = [(k, nama_gangguan[k], hitung.get(k, 0)) for k in nama_gangguan]
            ringkas.append(("-", "Belum teridentifikasi", belum))
            st.dataframe(pd.DataFrame(ringkas, columns=["Kode", "Gangguan", "Jumlah konsultasi"]), hide_index=True)

    # ---------------- Riwayat ----------------
    with tab_riw:
        if not riwayat:
            st.info("Belum ada riwayat konsultasi.")
        else:
            f1, f2, f3 = st.columns([1, 1, 1.4])
            status_pilih = f1.selectbox("Status", ["Semua", "Teridentifikasi", "Belum teridentifikasi"])
            diag_pilih = f2.multiselect("Diagnosis utama", sorted(nama_gangguan))
            cari = f3.text_input("Cari gejala (mis. G01)")

            tampil = df.copy()
            if status_pilih == "Teridentifikasi":
                tampil = tampil[tampil["status"] == "teridentifikasi"]
            elif status_pilih == "Belum teridentifikasi":
                tampil = tampil[tampil["status"] != "teridentifikasi"]
            if diag_pilih:
                tampil = tampil[tampil["diagnosis_utama"].isin(diag_pilih)]
            if cari.strip():
                tampil = tampil[tampil["gejala"].str.contains(cari.strip().upper(), regex=False)]

            st.caption(f"Menampilkan {len(tampil)} dari {total} konsultasi, terbaru di atas. Klik judul kolom untuk mengurutkan.")
            lihat = tampil.assign(status=tampil["status"].str.replace("_", " ")).rename(columns={
                "id": "No", "waktu": "Waktu", "gejala": "Gejala", "status": "Status",
                "diagnosis_utama": "Diagnosis utama", "kemungkinan_lain": "Kemungkinan lain",
                "aturan_terpenuhi": "Aturan terpenuhi", "basis_data": "Basis data"})
            st.dataframe(lihat, hide_index=True)

            buf = io.StringIO()
            tulis = csv.writer(buf)
            tulis.writerow(["no", "waktu", "gejala", "status", "diagnosis_utama",
                            "kemungkinan_lain", "aturan_terpenuhi", "basis_data"])
            for r in tampil.itertuples(index=False):
                tulis.writerow(list(r))
            st.download_button("Unduh tampilan ini (CSV)", data=buf.getvalue().encode("utf-8-sig"),
                               file_name="riwayat_konsultasi.csv", mime="text/csv")

            with st.expander("Hapus semua riwayat"):
                st.warning("Riwayat yang dihapus tidak dapat dikembalikan. Unduh dulu bila perlu.")
                yakin = st.checkbox("Saya yakin ingin menghapus semua riwayat konsultasi")
                if st.button("Hapus riwayat", disabled=not yakin):
                    c2 = db.get_connection(nama_db.lower())[0]
                    try:
                        db.hapus_riwayat(c2)
                    finally:
                        c2.close()
                    st.success("Riwayat dihapus.")

    # ---------------- Gejala ----------------
    with tab_gejala:
        st.caption("Hanya-baca. Sumber mengacu pada Tabel 3.4 proposal. Klik judul kolom untuk mengurutkan.")
        st.dataframe(pd.DataFrame(
            [(k, g["nama"], g["pertanyaan"], g["sumber"]) for k, g in kb["gejala"].items()],
            columns=["Kode", "Gejala (resmi)", "Pertanyaan di antarmuka", "Sumber"]), hide_index=True)

    # ---------------- Aturan ----------------
    with tab_aturan:
        st.caption("Hanya-baca. Urutan prioritas dari R1 (paling hulu) sampai R10. Sumber mengacu pada Tabel 3.5.")
        st.dataframe(pd.DataFrame(
            [(a["kode"], a["urutan"], " AND ".join(a["jika"]),
              f"{a['gangguan']} ({nama_gangguan[a['gangguan']]})", a["sumber"]) for a in kb["aturan"]],
            columns=["Aturan", "Prioritas", "IF", "THEN", "Sumber dan adaptasi"]), hide_index=True)

    # ---------------- Gangguan dan solusi ----------------
    with tab_gangguan:
        st.caption("Hanya-baca. Mengacu pada Tabel 3.3 dan Tabel 3.6.")
        st.dataframe(pd.DataFrame(
            [(k, g["nama"], " ".join(s["teks"] for s in g["solusi"])) for k, g in kb["gangguan"].items()],
            columns=["Kode", "Gangguan", "Solusi awal"]), hide_index=True)

    # ---------------- Sistem ----------------
    with tab_sistem:
        kelas = "ok" if nama_db == "MySQL" else "alt"
        st.markdown(f'Basis data aktif: <span class="badge {kelas}">{nama_db}</span>', unsafe_allow_html=True)
        if catatan:
            st.caption(catatan)
        st.write(f"Gangguan: {len(kb['gangguan'])}  \nGejala: {len(kb['gejala'])}  \n"
                 f"Aturan: {len(kb['aturan'])}  \nRiwayat konsultasi: {len(riwayat)}")


# Hanya bagian dasbor yang dijalankan ulang berkala, jadi filter dan tab tetap pada pilihan Anda.
_buat = getattr(st, "fragment", None)
if _buat is not None:
    _buat(run_every=5 if otomatis else None)(dasbor)()
else:
    dasbor()
