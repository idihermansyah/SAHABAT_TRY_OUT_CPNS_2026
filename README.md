# 🏛️ Sahabat Try Out CPNS 2026 — Multi-Role Enterprise CAT System

Sistem simulasi Computer Assisted Test (CAT) berstandar BKN berdasarkan **Keputusan Menteri PANRB Nomor 674 Tahun 2026** dengan antarmuka **Plus Jakarta Sans & Inter** serta palet warna eksekutif (**Deep Navy `#0A192F`**, **Indigo `#4F46E5`**, **Gold `#F59E0B`**, **Teal `#0D9488`**).

## ✨ Fitur Utama Multi-Role
1. **Pengunjung Umum (Guest):** Simulasi Kilat CAT SKD 10 Soal gratis, informasi Kisi-Kisi & Passing Grade 2026, Pendaftaran Member, Login, dan Pemulihan Password OTP.
2. **Member Premium SKD / SKB / Gold VIP:** Ruang Try Out terjadwal (110 Soal SKD / 100 Soal SKB), mode waktu Reguler & Disabilitas Sensorik Netra (130 Menit), grafik evaluasi skor Plotly, dan pembahasan lengkap.
3. **Operator & Administrator Utama:** Verifikasi pembayaran member, pengaturan paket Try Out terintegrasi, impor massal bank soal via Excel (`.xlsx`), serta manajemen pengumuman.

## 🚀 Cara Menjalankan Secara Lokal / VPS Hostinger
```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```
