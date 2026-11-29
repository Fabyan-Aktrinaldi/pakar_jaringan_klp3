"""Membuat tabel dan mengisi basis pengetahuan dari data.py.

Pemakaian:
    python seed.py sqlite   -> membuat/mengisi ulang berkas pakar.db (SQLite)
    python seed.py mysql    -> membuat/mengisi ulang database MySQL (Laragon)
    python seed.py sql      -> menulis sql/pakar_jaringan_mysql.sql (untuk diimpor
                               lewat HeidiSQL/phpMyAdmin tanpa Python)
    python seed.py semua    -> sqlite + mysql (mysql dilewati bila gagal)

Skema dan data identik untuk kedua DBMS karena memakai satu sumber (data.py)
dan satu DDL yang kompatibel dengan MySQL dan SQLite.
"""
import os
import sys
import textwrap

import data

NAMA_DB = os.environ.get("PAKAR_MYSQL_DB", "pakar_jaringan")
BASE = os.path.dirname(os.path.abspath(__file__))
SQLITE_PATH = os.environ.get("PAKAR_SQLITE", os.path.join(BASE, "pakar.db"))

# Urutan hapus: tabel anak dulu.
DROP = ["aturan_gejala", "aturan", "solusi", "gangguan", "gejala"]

DDL = [
    """CREATE TABLE gangguan (
        kode   VARCHAR(10)  NOT NULL PRIMARY KEY,
        nama   VARCHAR(150) NOT NULL,
        sumber VARCHAR(255)
    )""",
    """CREATE TABLE gejala (
        kode       VARCHAR(10)  NOT NULL PRIMARY KEY,
        nama       VARCHAR(150) NOT NULL,
        pertanyaan VARCHAR(255) NOT NULL,
        cara_cek   VARCHAR(500) NOT NULL,
        sumber     VARCHAR(255)
    )""",
    """CREATE TABLE aturan (
        kode           VARCHAR(10) NOT NULL PRIMARY KEY,
        urutan         INT         NOT NULL,
        kode_gangguan  VARCHAR(10) NOT NULL,
        sumber         VARCHAR(255),
        FOREIGN KEY (kode_gangguan) REFERENCES gangguan (kode)
    )""",
    """CREATE TABLE aturan_gejala (
        kode_aturan VARCHAR(10) NOT NULL,
        kode_gejala VARCHAR(10) NOT NULL,
        PRIMARY KEY (kode_aturan, kode_gejala),
        FOREIGN KEY (kode_aturan) REFERENCES aturan (kode),
        FOREIGN KEY (kode_gejala) REFERENCES gejala (kode)
    )""",
    """CREATE TABLE solusi (
        kode_gangguan VARCHAR(10)  NOT NULL,
        urutan        INT          NOT NULL,
        teks          VARCHAR(500) NOT NULL,
        sumber        VARCHAR(255),
        PRIMARY KEY (kode_gangguan, urutan),
        FOREIGN KEY (kode_gangguan) REFERENCES gangguan (kode)
    )""",
]


def baris_insert():
    """Daftar (tabel, kolom, baris) dalam urutan yang aman terhadap foreign key."""
    aturan_gejala = [(k, g) for k, _, gs, _, _ in data.ATURAN for g in gs]
    return [
        ("gangguan", ("kode", "nama", "sumber"), data.GANGGUAN),
        ("gejala", ("kode", "nama", "pertanyaan", "cara_cek", "sumber"),
         [(k, n, data.AWAM[k][0], data.AWAM[k][1], sm) for k, n, sm in data.GEJALA]),
        ("aturan", ("kode", "urutan", "kode_gangguan", "sumber"),
         [(k, u, p, s) for k, u, _, p, s in data.ATURAN]),
        ("aturan_gejala", ("kode_aturan", "kode_gejala"), aturan_gejala),
        ("solusi", ("kode_gangguan", "urutan", "teks", "sumber"), data.SOLUSI),
    ]


def isi(conn, placeholder):
    cur = conn.cursor()
    for tabel in DROP:
        cur.execute(f"DROP TABLE IF EXISTS {tabel}")
    for ddl in DDL:
        cur.execute(ddl)
    for tabel, kolom, baris in baris_insert():
        sql = (f"INSERT INTO {tabel} ({', '.join(kolom)}) "
               f"VALUES ({', '.join([placeholder] * len(kolom))})")
        cur.executemany(sql, baris)
    conn.commit()
    cur.close()


def seed_sqlite(path=SQLITE_PATH):
    import sqlite3
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON")
    isi(conn, "?")
    conn.close()
    return path


def seed_mysql():
    import db
    cfg = db.konfigurasi_mysql()
    import mysql.connector
    server = mysql.connector.connect(
        host=cfg["host"], port=cfg["port"], user=cfg["user"],
        password=cfg["password"], connection_timeout=cfg["timeout"])
    cur = server.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {NAMA_DB} "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    server.database = NAMA_DB
    # Hapus anak -> induk; DROP IF EXISTS aman bila tabel belum ada.
    isi(server, "%s")
    server.close()


def _lit(v):
    if isinstance(v, int):
        return str(v)
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def _rapikan(ddl):
    """Menghapus indentasi kode agar dump SQL rapi."""
    baris = ddl.strip().splitlines()
    sisa = textwrap.dedent("\n".join(baris[1:]))
    return baris[0] + "\n" + sisa


def tulis_sql(path=os.path.join(BASE, "sql", "pakar_jaringan_mysql.sql")):
    """Dump MySQL (siap diimpor) dari data yang sama."""
    out = [f"-- Basis data sistem pakar diagnosis gangguan jaringan (dibuat oleh seed.py)",
           f"CREATE DATABASE IF NOT EXISTS {NAMA_DB} "
           "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
           f"USE {NAMA_DB};", "SET NAMES utf8mb4;", ""]
    out += [f"DROP TABLE IF EXISTS {t};" for t in DROP]
    out.append("")
    out += [_rapikan(d) + ";\n" for d in DDL]
    for tabel, kolom, baris in baris_insert():
        out.append(f"INSERT INTO {tabel} ({', '.join(kolom)}) VALUES")
        out.append(",\n".join("  (" + ", ".join(_lit(v) for v in b) + ")" for b in baris) + ";\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return path


if __name__ == "__main__":
    perintah = sys.argv[1] if len(sys.argv) > 1 else "semua"
    if perintah in ("sqlite", "semua"):
        print("SQLite  :", seed_sqlite())
    if perintah in ("mysql", "semua"):
        try:
            seed_mysql()
            print("MySQL   : database", NAMA_DB, "terisi")
        except Exception as e:  # noqa: BLE001
            print("MySQL   : dilewati ->", e)
            if perintah == "mysql":
                sys.exit(1)
    if perintah in ("sql", "semua"):
        print("Dump SQL:", tulis_sql())
    if perintah not in ("sqlite", "mysql", "sql", "semua"):
        print(__doc__)
