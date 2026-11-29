"""Pengujian logika (tanpa Streamlit) terhadap Tabel 3.7 dan Tabel 3.8 proposal.

Jalankan:  pytest tests/test_inferensi.py -v
Basis data yang diuji bisa dipilih:  PAKAR_DB=sqlite (bawaan di sini) atau mysql.
Skenario 1 (halaman utama) dan 8 (mengulang diagnosis) berkaitan dengan tampilan
dan diuji manual di aplikasi; skenario 2-7 diuji di sini.
"""
import os
import sys
import tempfile
import unittest

import data
import db
import inferensi
import seed


class TestBasisPengetahuan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pilihan = os.environ.get("PAKAR_DB", "sqlite")
        if pilihan == "sqlite":
            cls.tmp = tempfile.mkdtemp()
            path = os.path.join(cls.tmp, "uji.db")
            seed.seed_sqlite(path)
            os.environ["PAKAR_SQLITE"] = path
        cls.conn, cls.nama_db, cls.catatan = db.get_connection(pilihan)
        cls.kb = db.muat_pengetahuan(cls.conn)
        print(f"\n[Basis data yang diuji: {cls.nama_db}]")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def diag(self, *gejala):
        return inferensi.diagnosa(self.kb, gejala)

    # ---- isi basis pengetahuan sama dengan proposal ----
    def test_jumlah_data(self):
        self.assertEqual(len(self.kb["gangguan"]), 10)
        self.assertEqual(len(self.kb["gejala"]), 19)
        self.assertEqual(len(self.kb["aturan"]), 10)
        self.assertTrue(all(len(g["solusi"]) >= 1 for g in self.kb["gangguan"].values()))

    def test_aturan_sama_dengan_tabel_3_5(self):
        dari_db = {a["kode"]: (a["jika"], a["gangguan"]) for a in self.kb["aturan"]}
        dari_data = {k: (sorted(gs), p) for k, _, gs, p, _ in data.ATURAN}
        self.assertEqual({k: (sorted(j), p) for k, (j, p) in dari_db.items()}, dari_data)

    def test_setiap_gejala_punya_bahasa_awam_dan_cara_cek(self):
        self.assertEqual(set(data.AWAM), {k for k, _, _ in data.GEJALA})
        for kode, g in self.kb["gejala"].items():
            self.assertTrue(g["pertanyaan"].endswith("?"), kode)
            self.assertGreater(len(g["cara_cek"]), 20, kode)

    def test_urutan_prioritas(self):
        self.assertEqual([a["kode"] for a in self.kb["aturan"]],
                         [f"R{i}" for i in range(1, 11)])

    # ---- Tabel 3.7: contoh penelusuran ----
    def test_kasus_A(self):
        h = self.diag("G01", "G04", "G05")
        self.assertEqual(h["utama"]["gangguan"], "P03")
        self.assertEqual([a["aturan"] for a in h["terpenuhi"]], ["R3", "R4"])

    def test_kasus_B(self):
        h = self.diag("G09", "G10", "G11")
        self.assertEqual(h["utama"]["gangguan"], "P06")

    def test_kasus_C_satu_gejala(self):
        h = self.diag("G01")
        self.assertEqual(h["status"], "belum_teridentifikasi")

    # ---- Tabel 3.8: skenario black box (sisi logika) ----
    def test_skenario_2_satu_aturan_terpenuhi(self):
        h = self.diag("G09", "G10", "G11")
        self.assertEqual(h["utama"]["gangguan"], "P06")
        self.assertEqual(h["lainnya"], [])
        self.assertTrue(h["utama"]["solusi"])

    def test_skenario_3_aturan_bagian_dari_yang_spesifik(self):
        h = self.diag("G01", "G04", "G05")
        self.assertEqual(h["utama"]["gangguan"], "P03")
        self.assertNotIn("P04", [x["gangguan"] for x in h["lainnya"]])

    def test_skenario_4_dua_aturan_terpenuhi(self):
        h = self.diag("G01", "G02", "G04")
        self.assertEqual(h["utama"]["gangguan"], "P01")
        self.assertEqual([x["gangguan"] for x in h["lainnya"]], ["P04"])

    def test_skenario_5_satu_gejala(self):
        self.assertEqual(self.diag("G01")["status"], "belum_teridentifikasi")

    def test_skenario_6_tanpa_gejala(self):
        self.assertEqual(self.diag()["status"], "belum_teridentifikasi")

    def test_skenario_7_alamat_ip(self):
        h = self.diag("G13", "G14")
        self.assertEqual(h["utama"]["gangguan"], "P08")
        self.assertTrue(h["utama"]["solusi"])

    # ---- setiap aturan bisa dicapai dan tidak saling merusak ----
    def test_setiap_aturan_menghasilkan_gangguannya_bila_gejala_lengkap(self):
        for a in self.kb["aturan"]:
            h = self.diag(*a["jika"])
            kode_terpenuhi = [x["aturan"] for x in h["terpenuhi"]]
            self.assertIn(a["kode"], kode_terpenuhi, a["kode"])

    def test_gejala_tidak_dikenal_diabaikan(self):
        self.assertEqual(self.diag("G99")["status"], "belum_teridentifikasi")


if __name__ == "__main__":
    unittest.main(verbosity=2, argv=[sys.argv[0]])
