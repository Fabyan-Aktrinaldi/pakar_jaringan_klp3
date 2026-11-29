"""Koneksi basis data: MySQL (Laragon) dengan cadangan otomatis ke SQLite.

Urutan: coba MySQL dengan batas waktu singkat. Bila MySQL tidak terpasang,
tidak berjalan, atau databasenya belum diisi, aplikasi memakai SQLite
(pakar.db) yang strukturnya sama. Berkas SQLite dibuat otomatis bila belum ada.

Pengaturan lewat variabel lingkungan (semuanya opsional):
    PAKAR_DB          auto (bawaan) | mysql | sqlite
    PAKAR_MYSQL_HOST  127.0.0.1     PAKAR_MYSQL_PORT  3306
    PAKAR_MYSQL_USER  root          PAKAR_MYSQL_PASSWORD  (kosong, bawaan Laragon)
    PAKAR_MYSQL_TIMEOUT 3 (detik)   PAKAR_MYSQL_SSL_CA  jalur sertifikat CA (MySQL online)
    PAKAR_MYSQL_DB    pakar_jaringan
    PAKAR_SQLITE      jalur berkas SQLite
"""
import os
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))


def _muat_env():
    """Baca berkas .env (KEY=nilai) di folder proyek ke variabel lingkungan.
    Variabel yang sudah diatur di sistem tidak ditimpa. Berkas .env tidak ikut Git."""
    jalur = os.path.join(BASE, ".env")
    if not os.path.isfile(jalur):
        return
    with open(jalur, encoding="utf-8-sig") as f:
        for baris in f:
            baris = baris.strip()
            if not baris or baris.startswith("#") or "=" not in baris:
                continue
            k, v = baris.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_muat_env()


def konfigurasi_mysql():
    return {
        "host": os.environ.get("PAKAR_MYSQL_HOST", "127.0.0.1"),
        "port": int(os.environ.get("PAKAR_MYSQL_PORT", "3306")),
        "user": os.environ.get("PAKAR_MYSQL_USER", "root"),
        "password": os.environ.get("PAKAR_MYSQL_PASSWORD", ""),
        "database": os.environ.get("PAKAR_MYSQL_DB", "pakar_jaringan"),
        "timeout": int(os.environ.get("PAKAR_MYSQL_TIMEOUT", "3")),
    }


def opsi_koneksi():
    """Argumen koneksi MySQL (tanpa nama database). Untuk MySQL online (mis. TiDB Cloud):
    isi PAKAR_MYSQL_HOST/PORT/USER/PASSWORD, PAKAR_MYSQL_TIMEOUT=10, dan bila perlu
    PAKAR_MYSQL_SSL_CA=/etc/ssl/certs/ca-certificates.crt (Linux) untuk memverifikasi sertifikat."""
    cfg = konfigurasi_mysql()
    opsi = {"host": cfg["host"], "port": cfg["port"], "user": cfg["user"],
            "password": cfg["password"], "connection_timeout": cfg["timeout"]}
    ca = os.environ.get("PAKAR_MYSQL_SSL_CA", "").strip()
    if ca:
        opsi.update(ssl_ca=ca, ssl_verify_cert=True)
    return opsi


def _sqlite_path():
    return os.environ.get("PAKAR_SQLITE", os.path.join(BASE, "pakar.db"))


def _coba_mysql():
    import mysql.connector  # galat impor ditangkap pemanggil -> cadangan SQLite
    cfg = konfigurasi_mysql()
    conn = mysql.connector.connect(database=cfg["database"], **opsi_koneksi())
    cur = conn.cursor()
    cur.execute("SELECT pertanyaan FROM gejala LIMIT 1")  # pastikan skema versi terbaru
    cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM aturan")  # pastikan tabel ada dan terisi
    jumlah = cur.fetchone()[0]
    cur.close()
    if jumlah == 0:
        conn.close()
        raise RuntimeError("tabel aturan kosong; jalankan: python seed.py mysql")
    return conn


def _sqlite():
    path = _sqlite_path()
    import seed
    if not os.path.exists(path):
        seed.seed_sqlite(path)
    conn = sqlite3.connect(path)
    try:  # berkas lama dengan skema lama dibuat ulang otomatis
        conn.execute("SELECT pertanyaan, cara_cek FROM gejala LIMIT 1").fetchall()
    except sqlite3.OperationalError:
        conn.close()
        seed.seed_sqlite(path)
        conn = sqlite3.connect(path)
    return conn


def get_connection(pilihan=None):
    """Mengembalikan (koneksi, nama_db, catatan).

    nama_db berisi "MySQL" atau "SQLite". catatan menjelaskan alasan bila
    memakai cadangan, supaya bisa ditampilkan di aplikasi dan dicatat saat uji.
    """
    pilihan = (pilihan or os.environ.get("PAKAR_DB", "auto")).lower()
    if pilihan == "sqlite":
        return _sqlite(), "SQLite", "dipilih manual"
    try:
        return _coba_mysql(), "MySQL", ""
    except Exception as e:  # noqa: BLE001 - semua kegagalan -> cadangan
        if pilihan == "mysql":
            raise
        return _sqlite(), "SQLite", f"MySQL tidak tersedia ({type(e).__name__}: {e})"


def muat_pengetahuan(conn):
    """Membaca seluruh basis pengetahuan. Hanya SELECT tanpa parameter,
    sehingga identik untuk MySQL dan SQLite."""
    cur = conn.cursor()

    cur.execute("SELECT kode, nama, pertanyaan, cara_cek, sumber FROM gejala ORDER BY kode")
    gejala = {k: {"nama": n, "pertanyaan": q, "cara_cek": c, "sumber": s}
              for k, n, q, c, s in cur.fetchall()}

    cur.execute("SELECT kode, nama, sumber FROM gangguan ORDER BY kode")
    gangguan = {k: {"nama": n, "sumber": s, "solusi": []} for k, n, s in cur.fetchall()}

    cur.execute("SELECT kode_gangguan, teks, sumber FROM solusi ORDER BY kode_gangguan, urutan")
    for kode, teks, sumber in cur.fetchall():
        gangguan[kode]["solusi"].append({"teks": teks, "sumber": sumber})

    cur.execute("SELECT kode_aturan, kode_gejala FROM aturan_gejala ORDER BY kode_aturan, kode_gejala")
    kondisi = {}
    for ka, kg in cur.fetchall():
        kondisi.setdefault(ka, []).append(kg)

    cur.execute("SELECT kode, urutan, kode_gangguan, sumber FROM aturan ORDER BY urutan")
    aturan = [{"kode": k, "urutan": int(u), "gangguan": p, "sumber": s,
               "jika": kondisi.get(k, [])} for k, u, p, s in cur.fetchall()]

    cur.close()
    return {"gejala": gejala, "gangguan": gangguan, "aturan": aturan}


# ---------------------------------------------------------------------------
# Riwayat konsultasi (dipakai halaman Admin). Tabel riwayat sengaja TIDAK ada di
# seed.py supaya riwayat tidak ikut terhapus saat basis pengetahuan diisi ulang.
# ---------------------------------------------------------------------------
def _is_sqlite(conn):
    return isinstance(conn, sqlite3.Connection)


def siapkan_riwayat(conn):
    """Membuat tabel riwayat bila belum ada (MySQL dan SQLite)."""
    kunci = "INTEGER PRIMARY KEY AUTOINCREMENT" if _is_sqlite(conn) else "INT AUTO_INCREMENT PRIMARY KEY"
    cur = conn.cursor()
    cur.execute(f"""CREATE TABLE IF NOT EXISTS riwayat (
        id {kunci},
        waktu VARCHAR(19) NOT NULL,
        gejala VARCHAR(255) NOT NULL,
        status VARCHAR(30) NOT NULL,
        diagnosis_utama VARCHAR(10),
        kemungkinan_lain VARCHAR(100),
        aturan_terpenuhi VARCHAR(100),
        basis_data VARCHAR(10) NOT NULL
    )""")
    conn.commit()
    cur.close()


def simpan_riwayat(conn, hasil, nama_db):
    """Menyimpan satu hasil diagnosis (keluaran inferensi.diagnosa)."""
    from datetime import datetime
    siapkan_riwayat(conn)
    ph = "?" if _is_sqlite(conn) else "%s"
    utama = hasil["utama"]["gangguan"] if hasil["utama"] else None
    baris = (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             ",".join(hasil["gejala"]), hasil["status"], utama,
             ",".join(x["gangguan"] for x in hasil["lainnya"]),
             ",".join(a["aturan"] for a in hasil["terpenuhi"]), nama_db)
    cur = conn.cursor()
    cur.execute("INSERT INTO riwayat (waktu, gejala, status, diagnosis_utama, "
                "kemungkinan_lain, aturan_terpenuhi, basis_data) "
                f"VALUES ({', '.join([ph] * 7)})", baris)
    conn.commit()
    cur.close()


def baca_riwayat(conn):
    """Semua riwayat, terbaru dulu. Setiap baris berupa dict."""
    siapkan_riwayat(conn)
    kolom = ("id", "waktu", "gejala", "status", "diagnosis_utama",
             "kemungkinan_lain", "aturan_terpenuhi", "basis_data")
    cur = conn.cursor()
    cur.execute(f"SELECT {', '.join(kolom)} FROM riwayat ORDER BY id DESC")
    hasil = [dict(zip(kolom, r)) for r in cur.fetchall()]
    cur.close()
    return hasil


def hapus_riwayat(conn):
    siapkan_riwayat(conn)
    cur = conn.cursor()
    cur.execute("DELETE FROM riwayat")
    conn.commit()
    cur.close()
