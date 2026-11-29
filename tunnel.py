"""Tautan publik opsional lewat ngrok, lengkap dengan kode QR di sidebar.

Aktif HANYA bila variabel lingkungan NGROK_AUTHTOKEN diisi (token pribadi Anda;
jangan pernah menulis token di kode). Tanpa token, modul ini tidak melakukan apa-apa.

Pemakaian (PowerShell):  .\\jalankan_publik.ps1
Atau manual:
    $env:NGROK_AUTHTOKEN = "token-anda"
    $env:PAKAR_ADMIN_PASSWORD = "kata-sandi-admin"
    streamlit run app.py
Pasang sekali:  pip install pyngrok "qrcode[pil]"
"""
import io
import os

import streamlit as st


def _jalur_ngrok():
    """Cari ngrok.exe: bawaan pyngrok bila ada, kalau tidak yang ada di PATH."""
    import shutil
    try:
        from pyngrok import conf
        jalur = conf.get_default().ngrok_path
        if jalur and os.path.isfile(jalur):
            return jalur
    except Exception:  # noqa: BLE001
        pass
    return shutil.which("ngrok")


@st.cache_resource(show_spinner=False)
def _buka(token, port, domain=""):
    """Menjalankan agen ngrok langsung (tanpa pyngrok) sekali per proses.
    Mengembalikan (url, galat)."""
    import re
    import subprocess
    import tempfile
    import time
    jalur = _jalur_ngrok()
    if not jalur:
        return None, "ngrok tidak ditemukan. Jalankan: pip install pyngrok lalu python -c \"from pyngrok import ngrok; ngrok.install_ngrok()\""
    perintah = [jalur, "http", str(port), "--log=stdout", "--log-format=logfmt"]
    if domain:
        perintah.append(f"--url=https://{domain}")
    log = tempfile.NamedTemporaryFile("w+", suffix=".log", delete=False, encoding="utf-8")
    env = dict(os.environ, NGROK_AUTHTOKEN=token)
    try:
        proses = subprocess.Popen(perintah, stdout=log, stderr=subprocess.STDOUT, env=env)
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {e}"
    isi = ""
    for _ in range(40):                      # tunggu sampai 20 detik
        time.sleep(0.5)
        with open(log.name, encoding="utf-8", errors="replace") as f:
            isi = f.read()
        m = re.search(r'msg="started tunnel".*?url=(https://\S+)', isi)
        if m:
            return m.group(1), ""
        if proses.poll() is not None:
            break
    proses.kill()
    galat = [b for b in isi.splitlines() if "lvl=eror" in b or "lvl=crit" in b or "ERR_NGROK" in b]
    return None, (galat[-1] if galat else (isi.strip()[-300:] or "tidak ada respons dari ngrok"))


def _qr_png(url):
    try:
        import qrcode
        buf = io.BytesIO()
        qrcode.make(url).save(buf, format="PNG")
        return buf.getvalue()
    except Exception:  # noqa: BLE001 - tanpa pustaka qrcode cukup tampilkan tautan
        return None


def tampilkan_akses_publik():
    """Panggil di dalam `with st.sidebar:`."""
    token = os.environ.get("NGROK_AUTHTOKEN", "").strip()
    if not token:
        return
    domain = os.environ.get("NGROK_DOMAIN", "").strip()
    url, galat = _buka(token, int(os.environ.get("PAKAR_PORT", "8501")), domain)
    st.markdown("### Akses publik")
    if not url:
        st.caption(f"Tunnel ngrok gagal dibuka: {galat}")
        st.caption(f"Diagnosis: token terbaca {len(token)} karakter, diawali \"{token[:4]}\", "
                   f"mengandung spasi: {any(c.isspace() for c in token)}, domain: {domain or '(kosong)'}.")
        return
    st.markdown(f"[{url}]({url})")
    png = _qr_png(url)
    if png:
        st.image(png, caption="Pindai untuk membuka aplikasi", width=190)
    st.caption("Tautan aktif selama laptop dan aplikasi ini berjalan. "
               "Bila muncul halaman peringatan ngrok, pilih Visit Site.")
