# 🚀 Panduan Upload ke GitHub & Share di Streamlit Cloud

## 📋 Daftar File yang Wajib Di-upload Langsung ke Root Repositori GitHub

Unggah seluruh isi folder **`01_Siap_Upload_Github_Streamlit`** langsung ke direktori utama (*root*) repositori GitHub Anda (tanpa dibungkus folder induk tambahan):

1. **`app.py`** — Aplikasi web utama Streamlit (9 Navigasi Multi-Role UI, Login/Registrasi nyaman tanpa NIK, Simulasi CAT BKN Acak Random, Diagnostik Skor & Rekomendasi, Panel Admin & Operator + Data Induk Terintegrasi).
2. **`config_regulasi.py`** — Konstanta resmi KepmenPANRB Nomor 674 Tahun 2026 & klasifikasi tingkat kesulitan soal.
3. **`database.py`** — Mesin database SQLite WAL persisten, enkripsi SHA-256, auto-migrasi aman, dan pengacak soal/opsi jawaban.
4. **`cat_engine.py`** — Mesin penilaian SKD (TWK, TIU, TKP 1–5) & SKB (80/100 soal + afirmasi KDKMP/KNMP +10%).
5. **`requirements.txt`** — Daftar pustaka Python (`streamlit`, `pandas`, `openpyxl`, `plotly`).
6. **`.streamlit/config.toml`** — Konfigurasi tema warna profesional (*Deep Navy #0A192F, Indigo #4F46E5, Gold #F59E0B*).
7. **`Template_Soal_CPNS_2026.xlsx` & `Template_Soal_CPNS_2026.csv`** — Template unggah bank soal massal.
8. **`.gitignore` & `README.md`** — Konfigurasi Git dan dokumentasi aplikasi.

## 🌐 Langkah Deploy di Streamlit Community Cloud
1. Buat repositori publik baru di GitHub dan unggah seluruh file di atas.
2. Buka [https://share.streamlit.io](https://share.streamlit.io) $ightarrow$ klik **Create app**.
3. Pilih repositori Anda, branch `main`, dan **Main file path**: `app.py`.
4. Klik **Deploy!** dan bagikan tautan `.streamlit.app` kepada peserta.
