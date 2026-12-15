# Panduan Update Sistem Tanpa Mengganggu Data yang Sudah Masuk

Gunakan folder ini setiap kali Anda memperbarui kode aplikasi (`app.py`, `cat_engine.py`, `ui_admin_panel.py`, `ui_cat_bkn.py`, dll.) agar seluruh data **Member, Bank Soal, Riwayat Ujian, Paket, Data Induk, dan Berita** tetap utuh:

1. **Jangan menimpa/menghapus file database `sahabat_cpns_2026.db`** (atau folder `data/` pada Docker/Hostinger).
2. Salin seluruh file kode terbaru dari folder `01_Siap_Upload_Github_Streamlit` ke direktori aplikasi Anda.
3. Jalankan perintah berikut sebelum menyalakan ulang server:
   ```bash
   python migrate_safe.py
   ```
4. Skrip `migrate_safe.py` akan otomatis menyalin cadangan database ke `backups_otomatis/` terlebih dahulu sebelum menyelaraskan struktur tabel baru.
