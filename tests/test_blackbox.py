"""Pengujian black box otomatis (Tabel 4.5) memakai Streamlit AppTest + pytest.

Aplikasi dijalankan tanpa browser: skrip mengisi jawaban gejala, menekan tombol,
lalu membaca apa yang tampil di halaman. Hasilnya ditulis ke hasil/hasil_blackbox.csv
(bahan kolom "Hasil aktual" dan "Status" pada Tabel 4.5).

Pemakaian (di folder proyek):
    pip install pytest
    pytest tests/test_blackbox.py -v -s

Memakai SQLite sementara, jadi riwayat asli di pakar.db tidak terganggu.
Tangkapan layar untuk Gambar 4.2-4.5 tetap diambil manual dari aplikasi.
"""
import csv
import os
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # folder proyek
_TMP = tempfile.mkdtemp()
os.environ["PAKAR_DB"] = "sqlite"
os.environ["PAKAR_SQLITE"] = os.path.join(_TMP, "uji_blackbox.db")
os.environ["PAKAR_ADMIN_PASSWORD"] = "admin123"

import pytest
from streamlit.testing.v1 import AppTest

import db

APP = os.path.join(BASE, "app.py")
ISTILAH = os.path.join(BASE, "pages", "1_Istilah_Jaringan.py")
ADMIN = os.path.join(BASE, "pages", "2_Admin.py")
HASIL = []          # (no, skenario, hasil_aktual, status)
SKENARIO = {
    1: "Membuka halaman utama", 2: "Diagnosis satu aturan terpenuhi",
    3: "Aturan bagian dari aturan lebih spesifik", 4: "Dua aturan terpenuhi",
    5: "Satu gejala saja", 6: "Tidak ada gejala dipilih", 7: "Gangguan alamat IP",
    8: "Mengulang diagnosis", 9: "Membuka halaman Istilah Jaringan",
    10: "Masuk halaman Admin", 11: "Pencatatan riwayat",
}


@pytest.fixture(scope="module", autouse=True)
def tulis_laporan():
    yield
    os.makedirs(os.path.join(BASE, "hasil"), exist_ok=True)
    path = os.path.join(BASE, "hasil", "hasil_blackbox.csv")
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "skenario", "hasil_aktual", "status"])
        for r in sorted(HASIL):
            w.writerow(r)
    print(f"\nLaporan ditulis ke {path}")


def catat(no, aktual, ok):
    HASIL.append((no, SKENARIO[no], aktual, "Sesuai" if ok else "Tidak sesuai"))


def buka():
    return AppTest.from_file(APP, default_timeout=60).run()


_c = db.get_connection("sqlite")[0]
KB = db.muat_pengetahuan(_c)
_c.close()


def solusi_tampil(at, kode):
    """Jumlah solusi gangguan `kode` (dari basis pengetahuan) yang benar-benar tampil di halaman."""
    teks = {f"- {s['teks']}" for s in KB["gangguan"][kode]["solusi"]}
    tampil = {m.value for m in at.markdown}
    return len(teks & tampil), len(teks)


def tombol(at, label):
    return [b for b in at.button if b.label == label][0]


def diagnosis(at, *gejala):
    versi = at.session_state["versi"]
    for g in gejala:
        at.radio(key=f"{g}_{versi}").set_value("Ya")
    tombol(at, "Diagnosis").click()
    return at.run()


def ringkas(at):
    """Teks hasil yang tampil: diagnosis utama / peringatan, kemungkinan lain, solusi."""
    out = []
    out += [e.value for e in at.success]
    out += [w.value for w in at.warning]
    lain = [x.label for x in at.expander if "(P" in x.label]
    if lain:
        out.append("Kemungkinan lain: " + "; ".join(lain))
    if at.success:
        for kode in KB["gangguan"]:
            if f"({kode})" in at.success[0].value:
                n, total = solusi_tampil(at, kode)
                out.append(f"Solusi awal tampil ({n} dari {total} butir)")
    return " | ".join(out)


def periksa(no, syarat, aktual):
    try:
        syarat()
        catat(no, aktual, True)
    except AssertionError:
        catat(no, aktual, False)
        raise


# ----------------------------------------------------------------- 1
def test_01_halaman_utama():
    at = buka()
    aktual = (f"Judul, petunjuk penggunaan, {len(at.radio)} pertanyaan gejala, "
              f"tombol: {[b.label for b in at.button]}")

    def syarat():
        assert not at.exception
        assert len(at.radio) == 19
        assert any("Petunjuk" in x.label for x in at.expander)
        assert "Diagnosis" in [b.label for b in at.button]
    periksa(1, syarat, aktual)


# ----------------------------------------------------------------- 2-7
def test_02_satu_aturan():
    at = diagnosis(buka(), "G09", "G10", "G11")
    def syarat():
        assert "P06" in at.success[0].value
        assert not [x for x in at.expander if "(P" in x.label]
        n, total = solusi_tampil(at, "P06")
        assert n == total > 0
    periksa(2, syarat, ringkas(at))


def test_03_bagian_dari_aturan_spesifik():
    at = diagnosis(buka(), "G01", "G04", "G05")
    def syarat():
        assert "P03" in at.success[0].value
        assert not [x for x in at.expander if "(P04)" in x.label]
    periksa(3, syarat, ringkas(at))


def test_04_dua_aturan():
    at = diagnosis(buka(), "G01", "G02", "G04")
    def syarat():
        assert "P01" in at.success[0].value
        assert [x for x in at.expander if "(P04)" in x.label]
    periksa(4, syarat, ringkas(at))


def test_05_satu_gejala():
    at = diagnosis(buka(), "G01")
    def syarat():
        assert any("belum teridentifikasi" in w.value for w in at.warning)
        assert len(at.success) == 0
    periksa(5, syarat, ringkas(at))


def test_06_tanpa_gejala():
    at = diagnosis(buka())
    def syarat():
        assert any("belum teridentifikasi" in w.value for w in at.warning)
    periksa(6, syarat, ringkas(at))


def test_07_alamat_ip():
    at = diagnosis(buka(), "G13", "G14")
    def syarat():
        assert "P08" in at.success[0].value
        n, total = solusi_tampil(at, "P08")
        assert n == total > 0
    periksa(7, syarat, ringkas(at))


# ----------------------------------------------------------------- 8
def test_08_mengulang_diagnosis():
    at = diagnosis(buka(), "G09", "G10", "G11")
    pertama = at.success[0].value
    versi = at.session_state["versi"]
    at.radio(key=f"G09_{versi}").set_value("Tidak")   # ubah jawaban -> hasil lama hilang
    at.run()
    hilang = len(at.success) == 0 and len(at.warning) == 0
    at.radio(key=f"G13_{versi}").set_value("Ya")
    at.radio(key=f"G14_{versi}").set_value("Ya")
    tombol(at, "Diagnosis").click()
    at.run()
    aktual = f"Hasil pertama: {pertama}; setelah ubah jawaban hasil lama dihapus: {hilang}; hasil baru: {ringkas(at)}"

    def syarat():
        assert "P06" in pertama
        assert hilang
        assert "P08" in at.success[0].value
    periksa(8, syarat, aktual)


# ----------------------------------------------------------------- 9
def test_09_halaman_istilah():
    at = AppTest.from_file(ISTILAH, default_timeout=60).run()
    aktual = f"Halaman terbuka tanpa galat; {len(at.tabs)} tab: {[t.label for t in at.tabs]}"
    def syarat():
        assert not at.exception
        assert len(at.tabs) >= 3
    periksa(9, syarat, aktual)


# ----------------------------------------------------------------- 10
def test_10_login_admin():
    at = AppTest.from_file(ADMIN, default_timeout=60).run()
    at.text_input(key="pw").input("kata-sandi-salah")
    [b for b in at.button if b.label == "Masuk"][0].click()
    at.run()
    salah_ditolak = len(at.error) == 1 and len(at.tabs) == 0

    at.text_input(key="pw").input("admin123")
    [b for b in at.button if b.label == "Masuk"][0].click()
    at.run()
    masuk = not at.exception and len(at.tabs) == 6
    aktual = (f"Kata sandi salah: {'pesan galat tampil, halaman tertutup' if salah_ditolak else 'TIDAK ditolak'}; "
              f"kata sandi benar: {'halaman admin tampil (6 tab)' if masuk else 'gagal masuk'}")
    periksa(10, lambda: (_assert(salah_ditolak), _assert(masuk)), aktual)


def _assert(x):
    assert x


# ----------------------------------------------------------------- 11
def test_11_riwayat():
    conn = db.get_connection("sqlite")[0]
    sebelum = len(db.baca_riwayat(conn))
    at = diagnosis(buka(), "G06", "G07", "G08")
    baru = db.baca_riwayat(conn)
    conn.close()
    terbaru = baru[0] if baru else {}

    adm = AppTest.from_file(ADMIN, default_timeout=60).run()
    adm.text_input(key="pw").input("admin123")
    [b for b in adm.button if b.label == "Masuk"][0].click()
    adm.run()
    total_admin = adm.metric[0].value if adm.metric else "?"
    aktual = (f"Riwayat bertambah {len(baru) - sebelum}; baris terbaru: gejala {terbaru.get('gejala')}, "
              f"diagnosis {terbaru.get('diagnosis_utama')}, status {terbaru.get('status')}; "
              f"Admin menampilkan total konsultasi {total_admin}")

    def syarat():
        assert len(baru) == sebelum + 1
        assert terbaru["gejala"] == "G06,G07,G08" and terbaru["diagnosis_utama"] == "P05"
        assert str(total_admin) == str(len(baru))
    periksa(11, syarat, aktual)