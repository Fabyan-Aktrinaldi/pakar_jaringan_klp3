"""Mengisi kolom gejala_diamati kasus simulasi dari riwayat aplikasi (hemat mengetik).

Alur:
  1. Halaman Admin > Riwayat konsultasi > Hapus semua riwayat (supaya bersih).
  2. Lakukan simulasi fisik SATU PER SATU sesuai urutan nomor kasus simulasi di
     data_uji/kasus_uji.csv. Tiap kasus: amati jaringan, jawab pertanyaan di aplikasi
     apa adanya, tekan Diagnosis SATU kali.
  3. Admin > Unduh riwayat (CSV) -> riwayat_konsultasi.csv.
  4. python alat/impor_riwayat.py riwayat_konsultasi.csv data_uji/kasus_uji.csv

Hasil: kasus_uji_terisi.csv. Jumlah baris riwayat harus sama dengan jumlah kasus
simulasi yang masih kosong; bila tidak, skrip berhenti dan tidak menulis apa pun.
Skrip hanya memindahkan apa yang Anda jawab di aplikasi; tidak menebak gejala.
"""
import csv
import sys


def main(f_riwayat, f_kasus, f_keluar="kasus_uji_terisi.csv"):
    with open(f_riwayat, encoding="utf-8-sig", newline="") as f:
        riw = sorted(csv.DictReader(f), key=lambda r: int(r["no"]))
    with open(f_kasus, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        kolom = rd.fieldnames
        kasus = list(rd)
    nomor = kolom[0]
    sim = [k for k in kasus if k["sumber_kasus"] == "Simulasi terkontrol" and not k["gejala_diamati"].strip()]
    if len(riw) != len(sim):
        sys.exit(f"Jumlah tidak sama: riwayat {len(riw)} baris, kasus simulasi kosong {len(sim)}. "
                 "Hapus riwayat lalu ulangi, atau hapus baris riwayat yang berlebih di CSV.")
    print(f"{'Kasus':<6}{'Kunci':<7}{'Gejala dari riwayat':<28}Waktu")
    for k, r in zip(sim, riw):
        k["gejala_diamati"] = r["gejala"]
        k["catatan"] = (k.get("catatan", "") + f" [dicatat dari riwayat aplikasi {r['waktu']}]").strip()
        print(f"{k[nomor]:<6}{k['kunci_jawaban']:<7}{r['gejala'] or '(kosong)':<28}{r['waktu']}")
    with open(f_keluar, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kolom)
        w.writeheader()
        w.writerows(kasus)
    print(f"\nDitulis: {f_keluar}  (periksa lalu ganti nama menjadi kasus_uji.csv)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(*sys.argv[1:4])
