# 🚀 Panduan Lengkap Upload ke GitHub & Share di Streamlit Cloud

Ikuti langkah-langkah terstruktur berikut untuk mempublikasikan website **Sahabat Try Out CPNS 2026** dari folder `01_Siap_Upload_Github_Streamlit` ke GitHub dan menayangkannya secara gratis melalui **Streamlit Community Cloud**.

---

## 📋 Daftar File & Folder yang Wajib Di-upload ke GitHub

Pastikan Anda mengunggah **seluruh file dan subfolder langsung** yang berada di dalam folder `01_Siap_Upload_Github_Streamlit/` ke direktori root repositori GitHub Anda (tanpa membungkusnya lagi dengan folder induk luar), dengan susunan sebagai berikut:

| Nama File / Folder | Fungsi Utama | Wajib? |
| :--- | :--- | :---: |
| **`app.py`** | File utama aplikasi web Streamlit (Multi-Role RBAC UI, Login/Registrasi, CAT BKN, Operator, Diagnostik). | ✅ **Wajib** |
| **`config_regulasi.py`** | Modul konstanta resmi KepmenPANRB Nomor 674 Tahun 2026 & klasifikasi tingkat kesulitan soal. | ✅ **Wajib** |
| **`database.py`** | Mesin database SQLite ERD, enkripsi SHA-256, serta pengacak soal & opsi jawaban CAT. | ✅ **Wajib** |
| **`cat_engine.py`** | Mesin penilaian SKD/SKB, afirmasi KDKMP/KNMP (+10%), dan diagnostik rekomendasi belajar. | ✅ **Wajib** |
| **`requirements.txt`** | Daftar pustaka Python (`streamlit`, `pandas`, `openpyxl`, `plotly`) agar diinstal otomatis oleh server. | ✅ **Wajib** |
| **`.streamlit/config.toml`** | Konfigurasi tema warna profesional (*Deep Navy & Gold*) serta pengaturan server Streamlit. | ✅ **Wajib** |
| **`.gitignore`** | Mencegah file *cache* Python (`__pycache__`) dan folder *backup* sementara ikut terunggah. | ✅ **Wajib** |
| **`templates/`** | Berisi `Template_Soal_CPNS_2026.xlsx` dan `Template_Soal_CPNS_2026.csv` untuk Operator. | ✅ **Wajib** |
| **`docs/schema_erd_2026.sql`** | Skema SQL ERD lengkap yang ditampilkan pada menu dokumentasi arsitektur sistem. | ✅ **Wajib** |
| **`README.md` & `PANDUAN_UPLOAD_GITHUB_STREAMLIT.md`** | Dokumentasi proyek & panduan operasional. | ⭐ Disarankan |

---

## 🛠️ Langkah 1: Membuat Repositori & Upload File ke GitHub

### Cara A: Upload Langsung via Browser Web GitHub (Paling Mudah)
1. Buka [https://github.com](https://github.com) dan masuk ke akun GitHub Anda.
2. Klik ikon **`+`** di pojok kanan atas $ightarrow$ pilih **New repository**.
3. Isi **Repository name**, misalnya: `sahabat-tryout-cpns-2026`.
4. Pilih visibilitas **Public** (agar mudah di-deploy di Streamlit Cloud gratis), lalu klik **Create repository**.
5. Pada halaman repositori baru, klik tautan **uploading an existing file**.
6. Buka folder `01_Siap_Upload_Github_Streamlit` di komputer Anda (hasil ekstraksi ZIP dari Google Drive), pilih **semua file dan subfolder** (`app.py`, `config_regulasi.py`, `database.py`, `cat_engine.py`, `requirements.txt`, `.streamlit`, `templates`, `docs`, `README.md`), lalu seret (*drag & drop*) ke area unggah GitHub.
7. Tulis pesan commit, misalnya `Initial commit: Sahabat Try Out CPNS 2026`, lalu klik tombol hijau **Commit changes**.

### Cara B: Upload Menggunakan Git CLI (Terminal / VS Code)
```bash
cd 01_Siap_Upload_Github_Streamlit
git init
git add .
git commit -m "Deploy Sahabat Try Out CPNS 2026 (KepmenPANRB 674/2026)"
git branch -M main
git remote add origin https://github.com/USERNAME_ANDA/sahabat-tryout-cpns-2026.git
git push -u origin main
```

---

## 🌐 Langkah 2: Deploy & Share Website di Streamlit Community Cloud

1. Buka [https://share.streamlit.io](https://share.streamlit.io) dan klik **Sign in with GitHub**.
2. Klik tombol **Create app** (atau **New app**) di pojok kanan atas.
3. Pilih opsi **Deploy a public app from GitHub** dan isi formulir berikut:
   * **Repository:** `USERNAME_ANDA/sahabat-tryout-cpns-2026`
   * **Branch:** `main`
   * **Main file path:** `app.py`
   * **App URL (Custom Subdomain):** `sahabat-tryout-cpns-2026` *(sehingga alamat web menjadi `https://sahabat-tryout-cpns-2026.streamlit.app`)*
4. Klik tombol **Deploy!** dan tunggu sekitar 1–2 menit hingga proses instalasi `requirements.txt` selesai.
5. Setelah aplikasi aktif, salin tautan `.streamlit.app` Anda dan bagikan kepada mahasiswa maupun peserta Try Out CPNS!
