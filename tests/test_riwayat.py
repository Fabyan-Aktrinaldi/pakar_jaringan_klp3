"""Menguji pencatatan riwayat konsultasi (SQLite sementara)."""
import os
import tempfile
import unittest

import db
import inferensi
import seed


class TestRiwayat(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "uji.db")
        seed.seed_sqlite(self.path)
        os.environ["PAKAR_SQLITE"] = self.path
        os.environ["PAKAR_DB"] = "sqlite"
        self.conn, self.nama, _ = db.get_connection()
        self.kb = db.muat_pengetahuan(self.conn)

    def tearDown(self):
        self.conn.close()

    def catat(self, *gejala):
        h = inferensi.diagnosa(self.kb, gejala)
        db.simpan_riwayat(self.conn, h, self.nama)
        return h

    def test_simpan_dan_baca(self):
        self.catat("G01", "G02", "G04")
        self.catat("G01")
        self.catat()
        r = db.baca_riwayat(self.conn)
        self.assertEqual(len(r), 3)
        self.assertEqual(r[2]["diagnosis_utama"], "P01")       # terlama paling bawah
        self.assertEqual(r[2]["kemungkinan_lain"], "P04")
        self.assertEqual(r[2]["aturan_terpenuhi"], "R1,R4")
        self.assertEqual(r[1]["status"], "belum_teridentifikasi")
        self.assertIsNone(r[1]["diagnosis_utama"])
        self.assertEqual(r[0]["gejala"], "")                     # tanpa gejala
        self.assertEqual(r[0]["basis_data"], "SQLite")

    def test_riwayat_tidak_hilang_saat_seed_ulang(self):
        self.catat("G13", "G14")
        seed.seed_sqlite(self.path)                              # isi ulang basis pengetahuan
        c, _, _ = db.get_connection()
        try:
            self.assertEqual(len(db.baca_riwayat(c)), 1)
        finally:
            c.close()

    def test_hapus(self):
        self.catat("G09", "G12")
        db.hapus_riwayat(self.conn)
        self.assertEqual(db.baca_riwayat(self.conn), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
