# 🚀 Panduan Upload ke GitHub & Share di Streamlit Cloud

## 📋 Daftar File yang Wajib Di-upload Langsung ke Root Repositori GitHub
Unggah seluruh isi folder **`01_Siap_Upload_Github_Streamlit`** langsung ke direktori utama (*root*) repositori GitHub Anda (tanpa dibungkus folder induk tambahan):

1. **`app.py`** — Aplikasi web utama Streamlit (8 Navigasi Multi-Role UI bersih, Login/Registrasi tanpa NIK, Pemulihan Lupa Password via Email, & Dashboard Member).
2. **`config_regulasi.py`** — Konstanta resmi KepmenPANRB Nomor 674 Tahun 2026 & klasifikasi tingkat kesulitan soal.
3. **`database.py`** — Mesin database SQLite WAL persisten, auto-inisialisasi akun admin `idihermansyah677@gmail.com`, enkripsi SHA-256, dan pengacak soal/opsi jawaban.
4. **`cat_engine.py`** — Mesin penilaian SKD (TWK, TIU, TKP 1–5) & SKB (80/100 soal + afirmasi KDKMP/KNMP +10%) serta diagnostik sub-materi.
5. **`ui_styles.py`** — Sistem desain Plus Jakarta Sans & Inter dengan palet Deep Navy `#0A192F`, Indigo `#4F46E5`, Gold `#F59E0B`, dan Teal `#0D9488`.
6. **`ui_admin_panel.py`** — Panel Admin & Operator (Bank Soal Excel/CSV & CRUD, Manajemen Member, Pengaturan Paket, Pengaturan Data Induk Terintegrasi, dan Berita/Pengumuman).
7. **`ui_cat_bkn.py`** — Antarmuka simulasi CAT BKN acak random (Hijau/Merah) + analisis diagnostik mendalam.
8. **`requirements.txt`** & **`.streamlit/config.toml`** — Dependensi Python dan konfigurasi server tahan jaringan lambat.
9. **`Template_Soal_CPNS_2026.xlsx` & `Template_Soal_CPNS_2026.csv`** — Template unggah bank soal massal.
10. **`.gitignore` & `README.md`** — Konfigurasi Git dan dokumentasi aplikasi.

## 🌐 Langkah Deploy di Streamlit Community Cloud
1. Buat repositori publik baru di GitHub dan unggah seluruh file di atas langsung ke *root* repositori.
2. Buka [https://share.streamlit.io](https://share.streamlit.io) -> klik **Create app**.
3. Pilih repositori Anda, branch `main`, dan **Main file path**: `app.py`.
4. Klik **Deploy!** dan bagikan tautan `.streamlit.app` kepada peserta.
