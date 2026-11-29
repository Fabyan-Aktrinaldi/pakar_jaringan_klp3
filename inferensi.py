"""Mesin inferensi forward chaining (sesuai subbab 3.7.4 proposal).

Tidak bergantung pada basis data: menerima basis pengetahuan hasil
db.muat_pengetahuan() dan himpunan gejala yang dipilih pengguna.
"""


def diagnosa(pengetahuan, gejala_dipilih):
    """Forward chaining satu siklus.

    1. Memori kerja diisi gejala berjawaban Ya.
    2. Aturan diperiksa berurutan R1..R10 (urutan prioritas). Aturan
       terpenuhi bila SEMUA syarat IF ada di memori kerja.
    3. Aturan terpenuhi dengan urutan terkecil menjadi diagnosis utama.
    4. Aturan terpenuhi lainnya menjadi "kemungkinan lain", kecuali aturan
       yang syaratnya hanya bagian dari aturan lain yang lebih spesifik dan
       sudah terpenuhi (contoh: R4 saat R3 terpenuhi).

    Mengembalikan dict:
        status        "teridentifikasi" | "belum_teridentifikasi"
        utama         dict aturan+gangguan, atau None
        lainnya       daftar dict kemungkinan lain
        terpenuhi     semua aturan yang terpenuhi (untuk penjelasan)
        gejala        gejala yang dipilih (memori kerja)
    """
    memori = set(gejala_dipilih)
    gangguan = pengetahuan["gangguan"]

    terpenuhi = [a for a in sorted(pengetahuan["aturan"], key=lambda a: a["urutan"])
                 if a["jika"] and set(a["jika"]) <= memori]

    def bungkus(a):
        return {"aturan": a["kode"], "jika": list(a["jika"]), "gangguan": a["gangguan"],
                "nama": gangguan[a["gangguan"]]["nama"],
                "solusi": gangguan[a["gangguan"]]["solusi"], "sumber": a["sumber"]}

    hasil = {"gejala": sorted(memori), "terpenuhi": [bungkus(a) for a in terpenuhi]}
    if not terpenuhi:
        hasil.update(status="belum_teridentifikasi", utama=None, lainnya=[])
        return hasil

    utama = terpenuhi[0]
    lainnya = []
    for a in terpenuhi[1:]:
        bagian_dari_lebih_spesifik = any(
            set(a["jika"]) < set(b["jika"]) for b in terpenuhi if b is not a)
        if not bagian_dari_lebih_spesifik:
            lainnya.append(bungkus(a))
    hasil.update(status="teridentifikasi", utama=bungkus(utama), lainnya=lainnya)
    return hasil
