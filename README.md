# Sistem Pakar Diagnosis Gangguan Jaringan Internet (WiFi dan LAN skala kecil)

Aplikasi web sistem pakar dengan metode **forward chaining**, dibuat dengan Python dan Streamlit.
Basis pengetahuan: 10 gangguan, 19 gejala, 10 aturan IF-THEN. Pengguna menjawab Ya/Tidak pada
daftar gejala, lalu sistem menampilkan diagnosis dan solusi awal. Riwayat konsultasi dapat dilihat
di halaman Admin.

Tugas mata kuliah Sistem Pakar, UHO Ilmu Komputer. Kelompok: Muh. Aksal Prasdion Aditya,
Fabyan Aktrinaldi, Muh. Rafi'u Fajar.

## Menjalankan
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
- **Tanpa MySQL:** langsung jalan. Aplikasi memakai SQLite (`pakar.db` dibuat otomatis).
- **Dengan MySQL (Laragon):** *Start All* di Laragon, isi database dengan `python seed.py mysql`
  (atau impor `sql/pakar_jaringan_mysql.sql`), lalu `streamlit run app.py`. Menu samping
  menampilkan database yang aktif.
- Akun MySQL selain `root` tanpa kata sandi: atur `PAKAR_MYSQL_USER`, `PAKAR_MYSQL_PASSWORD`,
  `PAKAR_MYSQL_HOST`, `PAKAR_MYSQL_PORT`. Paksa database tertentu dengan `PAKAR_DB=mysql|sqlite`.

## Pengaturan lewat `.env`
Salin `.env.contoh` menjadi `.env` lalu isi. Berkas ini **tidak ikut Git**.
Kata sandi Admin: `PAKAR_ADMIN_PASSWORD` (bawaan `admin123`, hanya untuk uji lokal; wajib diganti bila
aplikasi dibuka untuk umum).

## Tautan publik (ngrok + QR)
Agar aplikasi bisa dibuka dari HP lewat QR: isi `NGROK_AUTHTOKEN` dan `NGROK_DOMAIN` di `.env`, lalu
```
.\jalankan_publik.ps1
```

atau
```
streamlit run app.py
```

Tautan dan QR muncul di menu samping. Laptop dan MySQL harus tetap menyala selama dipakai.

## Pengujian
```
pip install -r requirements-dev.txt
pytest                                  # logika (18 uji) dan black box (11 skenario)
pytest tests/test_blackbox.py -v -s     # hanya black box; laporan ke hasil/hasil_blackbox.csv
python alat/uji_akurasi.py              # akurasi pada data_uji/kasus_uji_gpt.csv
```

## Struktur folder
| Jalur | Isi |
|---|---|
| `app.py`, `pages/` | Halaman diagnosis, Istilah Jaringan, dan Admin (Streamlit) |
| `inferensi.py` | Mesin inferensi forward chaining (prioritas R1-R10) |
| `data.py`, `seed.py`, `db.py` | Sumber data basis pengetahuan, pengisi basis data, koneksi MySQL/SQLite |
| `tampilan.py`, `.streamlit/` | Gaya tampilan dan tema |
| `tunnel.py`, `jalankan_publik.ps1` | Tautan publik ngrok dan QR (opsional) |
| `tests/` | Uji logika, pencatatan riwayat, dan black box otomatis |
| `alat/` | Skrip bantu: `uji_akurasi.py`, `impor_riwayat.py` |
| `data_uji/` | Lembar kasus uji akurasi (`kasus_uji_gpt.csv` dipakai di laporan) |
| `hasil/` | Hasil pengujian (black box dan akurasi) |
| `sql/`, `docs/` | Skrip SQL MySQL; ERD (`erd.png`, `erd.mmd`) |
