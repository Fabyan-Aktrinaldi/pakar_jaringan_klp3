-- Basis data sistem pakar diagnosis gangguan jaringan (dibuat oleh seed.py)
CREATE DATABASE IF NOT EXISTS pakar_jaringan CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE pakar_jaringan;
SET NAMES utf8mb4;

DROP TABLE IF EXISTS aturan_gejala;
DROP TABLE IF EXISTS aturan;
DROP TABLE IF EXISTS solusi;
DROP TABLE IF EXISTS gangguan;
DROP TABLE IF EXISTS gejala;

CREATE TABLE gangguan (
    kode   VARCHAR(10)  NOT NULL PRIMARY KEY,
    nama   VARCHAR(150) NOT NULL,
    sumber VARCHAR(255)
);

CREATE TABLE gejala (
    kode       VARCHAR(10)  NOT NULL PRIMARY KEY,
    nama       VARCHAR(150) NOT NULL,
    pertanyaan VARCHAR(255) NOT NULL,
    cara_cek   VARCHAR(500) NOT NULL,
    sumber     VARCHAR(255)
);

CREATE TABLE aturan (
    kode           VARCHAR(10) NOT NULL PRIMARY KEY,
    urutan         INT         NOT NULL,
    kode_gangguan  VARCHAR(10) NOT NULL,
    sumber         VARCHAR(255),
    FOREIGN KEY (kode_gangguan) REFERENCES gangguan (kode)
);

CREATE TABLE aturan_gejala (
    kode_aturan VARCHAR(10) NOT NULL,
    kode_gejala VARCHAR(10) NOT NULL,
    PRIMARY KEY (kode_aturan, kode_gejala),
    FOREIGN KEY (kode_aturan) REFERENCES aturan (kode),
    FOREIGN KEY (kode_gejala) REFERENCES gejala (kode)
);

CREATE TABLE solusi (
    kode_gangguan VARCHAR(10)  NOT NULL,
    urutan        INT          NOT NULL,
    teks          VARCHAR(500) NOT NULL,
    sumber        VARCHAR(255),
    PRIMARY KEY (kode_gangguan, urutan),
    FOREIGN KEY (kode_gangguan) REFERENCES gangguan (kode)
);

INSERT INTO gangguan (kode, nama, sumber) VALUES
  ('P01', 'Gangguan jalur penyedia layanan (kabel fiber)', 'Zaki dkk. (2023), PG01'),
  ('P02', 'Modem mati atau rusak', 'Zaki dkk. (2023), PG03'),
  ('P03', 'Router mati atau rusak', 'Zaki dkk. (2023), PG05'),
  ('P04', 'Modem atau router hang', 'Zaki dkk. (2023), PG08'),
  ('P05', 'Kabel LAN bermasalah', 'Zaki dkk. (2023), PG04, PG06, PG15; Rizky dkk. (2019), aturan 3'),
  ('P06', 'Access point mati atau rusak', 'Zaki dkk. (2023), PG11'),
  ('P07', 'Access point hang', 'Zaki dkk. (2023), PG12'),
  ('P08', 'Gagal memperoleh alamat IP otomatis (DHCP)', 'Zaki dkk. (2023), GG34 dan GG35; Kurose & Ross (2021), hlm. 341'),
  ('P09', 'Konflik alamat IP', 'Rizky dkk. (2019), aturan 4'),
  ('P10', 'Bandwidth penuh (internet lambat)', 'Zaki dkk. (2023), PG17; Rizky dkk. (2019), aturan 2');

INSERT INTO gejala (kode, nama, pertanyaan, cara_cek, sumber) VALUES
  ('G01', 'Koneksi internet mati total pada semua perangkat', 'Apakah internet mati total di semua perangkat (HP, laptop, TV, dan lain-lain)?', 'Coba buka internet di lebih dari satu perangkat. Bila semuanya tidak bisa, jawab Ya.', 'Zaki dkk. (2023), GG01'),
  ('G02', 'Lampu indikator LOS pada modem menyala', 'Apakah ada lampu bertuliskan LOS pada modem yang menyala (biasanya merah)?', 'Lihat lampu-lampu di bagian depan modem dari penyedia internet dan cari yang berlabel LOS. Jawab Ya bila lampu itu menyala.', 'Zaki dkk. (2023), GG03'),
  ('G03', 'Lampu power modem tidak menyala', 'Apakah lampu power pada modem mati?', 'Lihat lampu berlabel Power di modem. Bila padam padahal kabel daya sudah terpasang, jawab Ya.', 'Zaki dkk. (2023), GG05'),
  ('G04', 'Tidak bisa melakukan ping ke router', 'Apakah komputer tidak bisa menghubungi router saat dites dengan perintah ping?', 'Di Windows, buka Command Prompt lalu ketik ipconfig dan catat angka di Default Gateway (alamat router). Ketik ping, spasi, lalu alamat itu, tekan Enter. Bila muncul Request timed out atau Destination host unreachable, jawab Ya.', 'Zaki dkk. (2023), GG06; konsep ping: Kurose & Ross (2021), hlm. 423'),
  ('G05', 'Lampu power router tidak menyala atau menyala tidak normal', 'Apakah lampu power router mati atau menyala tidak normal (misalnya berkedip terus)?', 'Lihat lampu Power di router. Bila mati atau berkedip terus-menerus, jawab Ya.', 'Zaki dkk. (2023), GG07'),
  ('G06', 'Lampu indikator LAN card pada komputer tidak menyala', 'Apakah lampu kecil di lubang kabel LAN pada komputer/laptop mati padahal kabel LAN sudah dicolokkan?', 'Lihat lubang kabel LAN di komputer atau laptop. Biasanya ada lampu kecil yang menyala atau berkedip saat tersambung. Bila padam, jawab Ya.', 'Zaki dkk. (2023), GG16; Rizky dkk. (2019), G7'),
  ('G07', 'Lampu indikator port LAN pada hub, switch, atau router tidak menyala', 'Apakah lampu pada lubang (port) LAN di router atau switch mati padahal kabel sudah dicolokkan?', 'Lihat lubang LAN di router atau switch tempat kabel dicolokkan. Lampu di sampingnya normalnya menyala atau berkedip. Bila padam, jawab Ya.', 'Zaki dkk. (2023), GG15; Rizky dkk. (2019), G8'),
  ('G08', 'Kabel LAN tidak terpasang dengan baik atau rusak', 'Apakah kabel LAN longgar, tidak terpasang rapi, atau terlihat rusak?', 'Periksa kedua ujung kabel sampai berbunyi klik, dan lihat apakah kabel terkelupas, tertekuk tajam, atau konektornya patah.', 'Zaki dkk. (2023), GG18; Rizky dkk. (2019), G9'),
  ('G09', 'Tidak mendapat akses internet saat memakai WiFi', 'Apakah HP/laptop sudah tersambung ke WiFi tetapi tidak bisa membuka internet?', 'Perhatikan apakah WiFi sudah berstatus Terhubung, namun halaman web atau aplikasi tidak mau terbuka.', 'Zaki dkk. (2023), GG11'),
  ('G10', 'Nama WiFi (SSID) tidak terbaca oleh perangkat', 'Apakah nama WiFi tidak muncul di daftar WiFi pada HP/laptop?', 'Buka daftar WiFi di HP atau laptop. Bila nama WiFi Anda tidak ada, jawab Ya.', 'Zaki dkk. (2023), GG12'),
  ('G11', 'Lampu power access point tidak menyala', 'Apakah lampu power pada access point (pemancar WiFi tambahan) mati?', 'Lihat lampu Power di access point. Bila padam padahal kabel daya terpasang, jawab Ya. Bila Anda tidak memakai access point terpisah, jawab Tidak.', 'Zaki dkk. (2023), GG13'),
  ('G12', 'Access point tidak merespons', 'Apakah access point tidak merespons (tidak bisa disambungi padahal lampu power menyala)?', 'Coba sambungkan HP ke WiFi dari access point itu. Bila terus gagal padahal lampu power menyala, jawab Ya.', 'Zaki dkk. (2023), GG14'),
  ('G13', 'Perangkat tidak mendapat alamat IP otomatis (DHCP) dari router', 'Apakah perangkat gagal mendapat alamat IP otomatis dari router?', 'Di Windows, buka Command Prompt lalu ketik ipconfig. Bila IPv4 Address berawalan 169.254 atau kosong, jawab Ya.', 'Zaki dkk. (2023), GG34; Kurose & Ross (2021), hlm. 341'),
  ('G14', 'Perangkat bisa terhubung ke internet setelah dipasang IP statis', 'Apakah internet bisa dipakai setelah alamat IP diatur manual di perangkat?', 'Jawab hanya bila Anda sudah mencoba mengisi IP manual (statis) di pengaturan jaringan. Bila setelah itu internet bisa dipakai, jawab Ya. Bila belum pernah mencoba, jawab Tidak.', 'Zaki dkk. (2023), GG35'),
  ('G15', 'Simbol WiFi muncul dengan tanda seru kuning', 'Apakah ikon WiFi di komputer muncul dengan tanda seru kuning?', 'Lihat ikon WiFi di pojok kanan bawah layar Windows, dekat jam.', 'Rizky dkk. (2019), G10'),
  ('G16', 'Terdapat alamat IP yang sama pada beberapa perangkat', 'Apakah ada dua perangkat atau lebih yang memakai alamat IP yang sama?', 'Windows biasanya menampilkan peringatan IP address conflict. Atau jalankan ipconfig di tiap komputer. Bila IPv4 Address-nya sama, jawab Ya.', 'Rizky dkk. (2019), G11'),
  ('G17', 'Perangkat memakai alamat IP statis', 'Apakah komputer ini memakai alamat IP yang diatur manual (statis)?', 'Buka Settings, Network & internet, pilih properti jaringan Anda, lihat IP assignment. Bila tertulis Manual, jawab Ya. Bila Automatic (DHCP), jawab Tidak.', 'Rizky dkk. (2019), G12'),
  ('G18', 'Internet lambat dan halaman lama terbuka', 'Apakah internet terasa lambat dan halaman web lama terbuka?', 'Perhatikan saat membuka beberapa situs atau video. Bila terus-menerus lambat dalam waktu lama, jawab Ya.', 'Zaki dkk. (2023), GG29 dan GG30; Rizky dkk. (2019), G5'),
  ('G19', 'Terlalu banyak perangkat atau pengguna yang terhubung', 'Apakah terlalu banyak perangkat atau pengguna yang tersambung ke jaringan?', 'Hitung perangkat yang tersambung atau lihat daftar perangkat di halaman pengaturan router. Bila sangat banyak atau ada yang sedang mengunduh besar, jawab Ya.', 'Rizky dkk. (2019), G6');

INSERT INTO aturan (kode, urutan, kode_gangguan, sumber) VALUES
  ('R1', 1, 'P01', 'Zaki dkk. (2023), aturan 1; GG02 dan GG04 tidak dipakai'),
  ('R2', 2, 'P02', 'Zaki dkk. (2023), aturan 3; GG02 tidak dipakai'),
  ('R3', 3, 'P03', 'Zaki dkk. (2023), aturan 5; GG08 (switch) tidak dipakai'),
  ('R4', 4, 'P04', 'Zaki dkk. (2023), aturan 8'),
  ('R5', 5, 'P05', 'Rizky dkk. (2019), aturan 3; juga termuat dalam Zaki dkk. (2023), aturan 15'),
  ('R6', 6, 'P06', 'Zaki dkk. (2023), aturan 11'),
  ('R7', 7, 'P07', 'Zaki dkk. (2023), aturan 12'),
  ('R8', 8, 'P08', 'Zaki dkk. (2023), aturan 13; GG29 tidak dipakai'),
  ('R9', 9, 'P09', 'Rizky dkk. (2019), aturan 4'),
  ('R10', 10, 'P10', 'Rizky dkk. (2019), aturan 2 (G4 tidak dipakai); Zaki dkk. (2023), aturan 17');

INSERT INTO aturan_gejala (kode_aturan, kode_gejala) VALUES
  ('R1', 'G01'),
  ('R1', 'G02'),
  ('R2', 'G01'),
  ('R2', 'G03'),
  ('R3', 'G01'),
  ('R3', 'G04'),
  ('R3', 'G05'),
  ('R4', 'G01'),
  ('R4', 'G04'),
  ('R5', 'G06'),
  ('R5', 'G07'),
  ('R5', 'G08'),
  ('R6', 'G09'),
  ('R6', 'G10'),
  ('R6', 'G11'),
  ('R7', 'G09'),
  ('R7', 'G12'),
  ('R8', 'G13'),
  ('R8', 'G14'),
  ('R9', 'G15'),
  ('R9', 'G16'),
  ('R9', 'G17'),
  ('R10', 'G18'),
  ('R10', 'G19');

INSERT INTO solusi (kode_gangguan, urutan, teks, sumber) VALUES
  ('P01', 1, 'Menghubungi penyedia layanan internet untuk perbaikan jalur atau kabel fiber', 'Zaki dkk. (2023), Tabel 5'),
  ('P02', 1, 'Memeriksa kabel daya dan adaptor modem, lalu mengganti modem bila tetap mati', 'Zaki dkk. (2023), hlm. 228 dan Tabel 5 (penggantian perangkat); perlu dilengkapi panduan produsen'),
  ('P03', 1, 'Memeriksa kabel daya dan adaptor router, lalu mengganti router bila tetap mati', 'Sama dengan P02'),
  ('P04', 1, 'Memulai ulang (restart) modem atau router', 'Zaki dkk. (2023), Tabel 5 (restart access point); perlu dilengkapi panduan produsen'),
  ('P05', 1, 'Memeriksa status LAN card, memastikan kabel dalam kondisi baik, dan memperbaiki atau mengganti kabel yang tidak layak', 'Rizky dkk. (2019), Tabel 1; Zaki dkk. (2023), Tabel 5'),
  ('P06', 1, 'Mengganti perangkat access point', 'Zaki dkk. (2023), Tabel 5'),
  ('P07', 1, 'Memulai ulang access point', 'Zaki dkk. (2023), Tabel 5'),
  ('P08', 1, 'Menjalankan perintah ipconfig /release lalu ipconfig /renew agar komputer memperoleh informasi baru dari modem atau router', 'Rizky dkk. (2019), Tabel 1'),
  ('P09', 1, 'Mengubah pengaturan IP dari statis ke otomatis (Obtain an IP address automatically), lalu menjalankan ipconfig /release dan ipconfig /renew', 'Rizky dkk. (2019), Tabel 1'),
  ('P10', 1, 'Mengurangi aktivitas unduhan besar, membatasi jumlah pengguna, dan memantau pemakaian bandwidth secara rutin', 'Rizky dkk. (2019), Tabel 1');
