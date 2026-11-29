"""Menghitung akurasi diagnosis dari lembar kasus uji (data_uji/*.csv).

Pemakaian:   python alat/uji_akurasi.py [data_uji/kasus_uji_gpt.csv]

Isi kolom `gejala_diamati` (kode gejala dipisah koma, mis. G01,G03) HANYA dari
hasil pengamatan nyata saat simulasi/kasus. Baris yang kolom itu masih kosong
dilewati dan dilaporkan sebagai "belum diisi" (tidak dihitung).

Sesuai Tabel 3.9 proposal:
  - "Simulasi terkontrol" dan "Kasus nyata terkonfirmasi" -> akurasi utama
  - "Skenario literatur" -> dilaporkan terpisah
Keluaran: ringkasan di layar dan hasil/hasil_uji_akurasi.csv (bahan Tabel Bab 4).
"""
import csv
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import db  # noqa: E402
import inferensi  # noqa: E402

UTAMA = ("Simulasi terkontrol", "Kasus nyata terkonfirmasi", "Skenario pakar (AI)")


def baca_kode(teks):
    return [k for k in re.split(r"[,\s;]+", (teks or "").strip().upper()) if k]


def main(path):
    conn, nama_db, _ = db.get_connection()
    kb = db.muat_pengetahuan(conn)
    conn.close()
    with open(path, encoding="utf-8-sig", newline="") as f:
        baris = list(csv.DictReader(f))

    hasil, belum = [], 0
    for r in baris:
        gejala = baca_kode(r["gejala_diamati"])
        if not gejala:
            belum += 1
            continue
        tak_dikenal = [g for g in gejala if g not in kb["gejala"]]
        if tak_dikenal:
            sys.exit(f"Kasus {r['no']}: kode gejala tidak dikenal {tak_dikenal}")
        kunci = r["kunci_jawaban"].strip().upper()
        if kunci not in kb["gangguan"]:
            sys.exit(f"Kasus {r['no']}: kunci jawaban {kunci!r} tidak dikenal")
        h = inferensi.diagnosa(kb, gejala)
        sistem = h["utama"]["gangguan"] if h["utama"] else "-"
        hasil.append({
            "no": r["no"], "sumber_kasus": r["sumber_kasus"], "gejala": ",".join(sorted(gejala)),
            "kunci_jawaban": kunci, "diagnosis_sistem": sistem,
            "kemungkinan_lain": ",".join(x["gangguan"] for x in h["lainnya"]),
            "sesuai": "Ya" if sistem == kunci else "Tidak"})

    os.makedirs(os.path.join(ROOT, "hasil"), exist_ok=True)
    keluar = os.path.join(ROOT, "hasil", "hasil_uji_akurasi.csv")
    with open(keluar, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(hasil[0].keys()) if hasil else ["no"])
        w.writeheader()
        w.writerows(hasil)

    def ringkas(judul, kumpulan):
        n = len(kumpulan)
        ok = sum(1 for x in kumpulan if x["sesuai"] == "Ya")
        pct = f"{100 * ok / n:.2f}%" if n else "-"
        print(f"{judul:<34} {ok}/{n}  akurasi {pct}")
        return ok, n

    print(f"Basis data: {nama_db} | kasus terisi: {len(hasil)} dari {len(baris)} | belum diisi: {belum}\n")
    ok, n = ringkas("AKURASI UTAMA (simulasi, nyata, skenario pakar AI)", [x for x in hasil if x["sumber_kasus"] in UTAMA])
    ringkas("Sumber lain, mis. literatur (terpisah)", [x for x in hasil if x["sumber_kasus"] not in UTAMA])
    ringkas("Semua kasus", hasil)
    if n and 100 * ok / n >= 80:
        print("\nAkurasi utama >= 80% (kriteria kelayakan 3.6 terpenuhi untuk kasus yang sudah diisi).")
    elif n:
        print("\nAkurasi utama < 80%.")

    print("\nPer jenis gangguan (kunci jawaban):")
    per = defaultdict(lambda: [0, 0])
    for x in hasil:
        per[x["kunci_jawaban"]][1] += 1
        per[x["kunci_jawaban"]][0] += x["sesuai"] == "Ya"
    for k in sorted(kb["gangguan"]):
        ok_k, n_k = per[k]
        print(f"  {k} {kb['gangguan'][k]['nama'][:42]:<42} {ok_k}/{n_k}")

    salah = [x for x in hasil if x["sesuai"] == "Tidak"]
    if salah:
        print("\nKasus tidak sesuai (bahan analisis di pembahasan):")
        for x in salah:
            print(f"  No {x['no']}: gejala {x['gejala']} | kunci {x['kunci_jawaban']} | sistem {x['diagnosis_sistem']}")
    print(f"\nHasil rinci disimpan: {keluar}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data_uji", "kasus_uji_gpt.csv"))