# Panduan Upload ke GitHub & Deploy ke Streamlit Community Cloud

## 1. File yang Wajib Diunggah Langsung ke Root Repository GitHub
Unggah **semua isi** folder `01_Siap_Upload_Github_Streamlit` (atau `05_Upload_Langsung_Root_Github_Tanpa_Subfolder`) langsung ke **root** repository GitHub Anda (tanpa membungkusnya ke dalam subfolder lagi):

- `app.py` (Aplikasi utama Multi-Role UI)
- `config_regulasi.py` (Konstanta KepmenPANRB No. 674 Tahun 2026)
- `database.py` (Database SQLite WAL + Auto `init_db()` + Admin Utama)
- `cat_engine.py` (Pengacakan soal CAT BKN & Analisis Diagnostik)
- `ui_styles.py` (Desain Plus Jakarta Sans & Inter)
- `ui_admin_panel.py` (Panel Operator & Admin lengkap)
- `ui_cat_bkn.py` (Layar Simulasi CAT Sistem BKN)
- `requirements.txt` (Daftar library Python)
- `.streamlit/config.toml` (Konfigurasi tema & jaringan ringan)

## 2. Langkah Deploy di Streamlit Community Cloud
1. Buat repository baru di GitHub (misalnya `sahabat-tryout-cpns-2026`).
2. Upload seluruh file di atas langsung ke root repository tersebut.
3. Buka [share.streamlit.io](https://share.streamlit.io) → klik **New app**.
4. Pilih repository Anda, branch `main`, dan **Main file path**: `app.py`.
5. Klik **Advanced settings → Secrets** dan masukkan kredensial Gmail App Password agar fitur Lupa Password otomatis mengirim OTP ke email user:
   ```toml
   SMTP_EMAIL_SENDER = "idihermansyah677@gmail.com"
   SMTP_APP_PASSWORD = "xxxx xxxx xxxx xxxx"
   ```
6. Klik **Deploy!**. Akun Admin Utama (`idihermansyah677@gmail.com` / `Ped2nncdba*`) langsung aktif otomatis.
