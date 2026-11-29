# Menjalankan aplikasi dengan tautan publik ngrok + QR.
# Nilai token/domain/sandi dibaca dari berkas .env (salin dari .env.contoh).
# Cara pakai (PowerShell, di folder proyek):  .\jalankan_publik.ps1
# Bila muncul "running scripts is disabled":  Set-ExecutionPolicy -Scope Process Bypass
if (-not (Test-Path ".env")) { Write-Host "Berkas .env belum ada. Salin .env.contoh menjadi .env lalu isi."; exit 1 }
pip install --quiet -r requirements-publik.txt
streamlit run app.py
