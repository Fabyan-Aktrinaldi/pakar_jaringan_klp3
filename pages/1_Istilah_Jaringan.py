"""Halaman Istilah Jaringan: pengenalan perangkat dan istilah untuk pengguna awam."""
import streamlit as st

st.set_page_config(page_title="Istilah Jaringan", page_icon="📖", layout="centered")
import tampilan  # noqa: E402

tampilan.pasang_gaya()

# (perangkat, fungsi dalam bahasa awam, di mana bisa dilihat)
PERANGKAT = [
    ("Modem", "Penghubung jaringan Anda ke penyedia internet (ISP).",
     "Kotak kecil dari penyedia internet, kabelnya menuju jalur luar rumah."),
    ("Router", "Membagikan internet dari modem ke semua perangkat di rumah, lewat kabel maupun WiFi.",
     "Kotak dengan beberapa lubang kabel LAN dan biasanya antena. Sering menyatu dengan modem."),
    ("Switch", "Memperbanyak lubang kabel LAN dan meneruskan data hanya ke perangkat yang dituju.",
     "Kotak dengan banyak lubang LAN, biasa dipakai di laboratorium atau kantor."),
    ("Access point", "Pemancar WiFi yang menghubungkan HP dan laptop ke router.",
     "Perangkat kecil di dinding atau plafon, atau bagian WiFi pada router."),
    ("Kabel LAN (UTP)", "Kabel yang menghubungkan komputer, router, dan switch.",
     "Kabel dengan konektor plastik kecil (RJ45) di kedua ujungnya."),
]

# (istilah, arti, di mana ditemui)
ISTILAH = [
    ("ISP", "Internet Service Provider: perusahaan penyedia layanan internet.",
     "Tagihan internet dan modem yang Anda pakai."),
    ("LAN", "Local Area Network: jaringan perangkat di area kecil seperti rumah, kantor kecil, atau laboratorium.",
     "Komputer yang dicolok kabel ke router atau switch."),
    ("WiFi", "Jaringan lokal tanpa kabel (nirkabel).",
     "Daftar WiFi pada HP atau laptop."),
    ("SSID", "Nama WiFi yang tampil di daftar WiFi.",
     "Daftar WiFi di HP atau laptop."),
    ("Port LAN", "Lubang tempat kabel LAN dicolokkan.",
     "Di belakang router, switch, komputer, dan laptop."),
    ("Alamat IP", "Nomor pengenal setiap perangkat di jaringan, seperti alamat rumah.",
     "Perintah ipconfig di Windows (baris IPv4 Address)."),
    ("DHCP", "Fitur router yang memberi alamat IP otomatis ke perangkat yang baru tersambung.",
     "Pengaturan IP bertuliskan Automatic (DHCP)."),
    ("IP statis", "Alamat IP yang diisi manual dan tidak berubah.",
     "Pengaturan IP bertuliskan Manual."),
    ("Konflik IP", "Dua perangkat atau lebih memakai alamat IP yang sama sehingga saling mengganggu.",
     "Peringatan IP address conflict di Windows."),
    ("169.254.x.x", "Alamat yang muncul di Windows bila perangkat gagal mendapat IP otomatis.",
     "Perintah ipconfig di Windows."),
    ("Default Gateway", "Alamat router yang dipakai perangkat untuk keluar ke internet.",
     "Perintah ipconfig di Windows (baris Default Gateway)."),
    ("Ping", "Tes sederhana untuk melihat apakah sebuah perangkat bisa dihubungi dan seberapa cepat balasannya.",
     "Command Prompt: ketik ping lalu alamat tujuan."),
    ("Bandwidth", "Kapasitas jalur data. Bila terpakai penuh, internet terasa lambat.",
     "Terasa saat banyak perangkat mengunduh atau streaming bersamaan."),
    ("LOS", "Lampu pada modem yang menyala (biasanya merah) bila sinyal dari penyedia internet terputus.",
     "Lampu berlabel LOS di modem."),
    ("Hang", "Perangkat tetap menyala tetapi tidak merespons.",
     "Lampu menyala namun perangkat tidak bisa dipakai. Biasanya diatasi dengan restart."),
]


def tabel_md(kepala, baris):
    """Membuat tabel markdown (teks panjang otomatis turun baris)."""
    out = ["| " + " | ".join(kepala) + " |", "|" + "---|" * len(kepala)]
    out += ["| " + " | ".join(b) + " |" for b in baris]
    return "\n".join(out)


st.title("Istilah Jaringan")
st.caption("Pengenalan perangkat dan istilah yang muncul pada pertanyaan diagnosis.")

tab1, tab2, tab3 = st.tabs(["Perangkat jaringan", "Istilah umum", "Alur jaringan"])

with tab1:
    st.markdown(tabel_md(["Perangkat", "Fungsi", "Di mana bisa dilihat"], PERANGKAT))

with tab2:
    kata = st.text_input("Cari istilah", placeholder="Contoh: IP, LAN, ping")
    hasil = [x for x in ISTILAH if kata.strip().lower() in (x[0] + " " + x[1]).lower()]
    if hasil:
        st.markdown(tabel_md(["Istilah", "Arti", "Di mana ditemui"], hasil))
    else:
        st.info("Istilah tidak ditemukan.")

with tab3:
    st.markdown("Gambaran sederhana jalur internet pada jaringan skala kecil:")
    st.code(
        "Internet\n"
        "   |\n"
        "Penyedia internet (ISP)\n"
        "   |\n"
        "Modem\n"
        "   |\n"
        "Router\n"
        "   |-- kabel LAN --> Komputer\n"
        "   |-- kabel LAN --> Switch --> Komputer lain\n"
        "   |-- Access point (WiFi) --> HP dan laptop",
        language=None)
    st.caption("Bila satu bagian pada jalur ini bermasalah, bagian di bawahnya ikut terdampak. "
               "Karena itu aturan diagnosis memeriksa dari penyedia internet (hulu) ke perangkat pengguna (hilir).")
