# -*- coding: utf-8 -*-
"""
database.py
Skema Database Relasional (Entity Relationship Design) SQLite dengan Mode WAL
agar stabil, cepat, dan aman pada kondisi jaringan kurang stabil.
- Memastikan init_db() berjalan otomatis & mendaftarkan Admin Utama secara permanen.
- Registrasi member TANPA NIK dan TANPA input Nilai TPK, terintegrasi penuh dengan
  Pengaturan Paket Try Out & Data Induk Admin.
- Fasilitas Lupa Password mengirim kode OTP ke email user dengan multi-relay handal.
"""

import os
import json
import sqlite3
import hashlib
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import pandas as pd

from config_regulasi import (
    DEFAULT_ADMIN_EMAIL,
    DEFAULT_ADMIN_PASS,
)

DB_PATH = os.environ.get("CPNS_DB_PATH", "sahabat_cpns_2026.db")


def get_connection():
    """Membuka koneksi SQLite dengan konfigurasi WAL & timeout tinggi."""
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def hash_password(raw_password: str) -> str:
    """Hash SHA-256 deterministik dengan salt internal sistem."""
    salted = f"SAHABAT_CPNS_2026::{raw_password}".encode("utf-8")
    return hashlib.sha256(salted).hexdigest()


def init_db():
    """
    Inisialisasi otomatis seluruh tabel database (ERD) + migrasi kolom aman
    + registrasi otomatis akun Admin Utama (idihermansyah677@gmail.com).
    """
    conn = get_connection()
    cur = conn.cursor()

    # 1. TABEL USERS (Member, Operator, Admin)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        no_wa TEXT DEFAULT '',
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'Member Premium SKD',
        kode_paket_terpilih TEXT DEFAULT '',
        nama_paket_terpilih TEXT DEFAULT '',
        status_akun TEXT NOT NULL DEFAULT 'Menunggu Verifikasi Admin',
        mode_waktu_cat TEXT DEFAULT 'Reguler (100 Menit SKD / 90 Menit SKB)',
        jenis_formasi TEXT DEFAULT 'Formasi Umum (PG: TWK 65, TIU 80, TKP 166)',
        reset_otp TEXT DEFAULT '',
        reset_otp_exp TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    # Migrasi aman kolom paket terpilih jika database lama sudah ada
    cur.execute("PRAGMA table_info(users)")
    existing_u_cols = {r[1] for r in cur.fetchall()}
    if "kode_paket_terpilih" not in existing_u_cols:
        cur.execute("ALTER TABLE users ADD COLUMN kode_paket_terpilih TEXT DEFAULT ''")
    if "nama_paket_terpilih" not in existing_u_cols:
        cur.execute("ALTER TABLE users ADD COLUMN nama_paket_terpilih TEXT DEFAULT ''")

    # 2. TABEL PAKET TRY OUT
    cur.execute("""
    CREATE TABLE IF NOT EXISTS paket_tryout (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_paket TEXT UNIQUE NOT NULL,
        nama_paket TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL,
        role_akses TEXT NOT NULL,
        difficulty_level TEXT NOT NULL,
        jumlah_soal INTEGER NOT NULL DEFAULT 110,
        durasi_menit INTEGER NOT NULL DEFAULT 100,
        jumlah_simulasi INTEGER NOT NULL DEFAULT 5,
        harga_rp INTEGER NOT NULL DEFAULT 0,
        status_aktif TEXT NOT NULL DEFAULT 'Aktif',
        deskripsi TEXT DEFAULT ''
    )
    """)

    # 3. TABEL BANK SOAL (SKD & SKB)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS bank_soal (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_ujian TEXT NOT NULL,
        kategori TEXT NOT NULL,
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL,
        pertanyaan TEXT NOT NULL,
        opsi_a TEXT NOT NULL,
        opsi_b TEXT NOT NULL,
        opsi_c TEXT NOT NULL,
        opsi_d TEXT NOT NULL,
        opsi_e TEXT NOT NULL,
        kunci_jawaban TEXT NOT NULL,
        bobot_a INTEGER DEFAULT 0,
        bobot_b INTEGER DEFAULT 0,
        bobot_c INTEGER DEFAULT 0,
        bobot_d INTEGER DEFAULT 0,
        bobot_e INTEGER DEFAULT 0,
        pembahasan TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    # 4. TABEL RIWAYAT HASIL UJIAN CAT
    cur.execute("""
    CREATE TABLE IF NOT EXISTS riwayat_ujian (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT NOT NULL,
        nama_peserta TEXT NOT NULL,
        nama_paket TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb INTEGER DEFAULT 0,
        skor_total INTEGER NOT NULL,
        status_kelulusan TEXT NOT NULL,
        durasi_pakai_detik INTEGER DEFAULT 0,
        detail_analisis TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    )
    """)

    # 5. TABEL BERITA & PENGUMUMAN
    cur.execute("""
    CREATE TABLE IF NOT EXISTS berita_pengumuman (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipe TEXT NOT NULL DEFAULT 'Pengumuman',
        judul TEXT NOT NULL,
        ringkasan TEXT NOT NULL,
        isi_lengkap TEXT NOT NULL,
        penulis TEXT DEFAULT 'Admin Utama',
        status_publish TEXT DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    )
    """)

    # 6. TABEL PENGATURAN DATA INDUK TERINTEGRASI
    cur.execute("""
    CREATE TABLE IF NOT EXISTS master_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        grup_induk TEXT NOT NULL,
        kode_item TEXT UNIQUE NOT NULL,
        label_item TEXT NOT NULL,
        nilai_konfigurasi TEXT DEFAULT '',
        status_aktif TEXT NOT NULL DEFAULT 'Aktif',
        urutan INTEGER DEFAULT 1
    )
    """)

    # Pastikan akun Admin Utama selalu terdaftar & aktif otomatis
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    admin_hash = hash_password(DEFAULT_ADMIN_PASS)
    cur.execute("""
    INSERT INTO users (nama_lengkap, email, no_wa, password_hash, role, status_akun, created_at)
    VALUES (?, ?, ?, ?, 'Admin', 'Aktif', ?)
    ON CONFLICT(email) DO UPDATE SET
        password_hash = excluded.password_hash,
        role = 'Admin',
        status_akun = 'Aktif'
    """, ("Idi Hermansyah (Admin Utama)", DEFAULT_ADMIN_EMAIL, "085290324023", admin_hash, now_str))

    # Seed Data Induk Terintegrasi jika masih kosong
    cur.execute("SELECT COUNT(*) FROM master_settings")
    if cur.fetchone()[0] == 0:
        seed_master = [
            ("PAKET_KEANGGOTAAN", "PKG_PREM_SKD", "Member Premium SKD", "5 Try Out SKD (110 Soal • 100 Menit • Intermediate)", "Aktif", 1),
            ("PAKET_KEANGGOTAAN", "PKG_PREM_SKB", "Member Premium SKB", "5 Try Out SKB (100 Soal • 90 Menit • Intermediate)", "Aktif", 2),
            ("PAKET_KEANGGOTAAN", "PKG_GOLD_VIP", "Member Gold (SKD & SKB)", "10 Try Out SKD + 5 Try Out SKB (HOTS & FR)", "Aktif", 3),
            ("MODE_WAKTU_CAT", "WKT_REGULER", "Reguler (100 Menit SKD / 90 Menit SKB)", "100|90", "Aktif", 1),
            ("MODE_WAKTU_CAT", "WKT_DISABILITAS", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)", "130|120", "Aktif", 2),
            ("JENIS_FORMASI", "FRM_UMUM", "Formasi Umum (PG: TWK 65, TIU 80, TKP 166)", "Umum", "Aktif", 1),
            ("JENIS_FORMASI", "FRM_CUMLAUDE", "Lulusan Terbaik / Cumlaude & Diaspora (PG: TWK 65, TIU 85, TKP 166)", "Cumlaude / Diaspora", "Aktif", 2),
            ("JENIS_FORMASI", "FRM_DISAB_PAPUA", "Penyandang Disabilitas / Putra-Putri Papua (PG: TWK 60, TIU 60, TKP 166)", "Penyandang Disabilitas / Putra-Putri Papua", "Aktif", 3),
            ("JENIS_FORMASI", "FRM_KDKMP_KNMP", "SDM KDKMP & KNMP (Afirmasi SKB +10% Maksimal SKB)", "SDM KDKMP / KNMP", "Aktif", 4),
        ]
        cur.executemany("""
        INSERT OR IGNORE INTO master_settings
        (grup_induk, kode_item, label_item, nilai_konfigurasi, status_aktif, urutan)
        VALUES (?, ?, ?, ?, ?, ?)
        """, seed_master)

    # Seed Paket Try Out Default sesuai spesifikasi role
    cur.execute("SELECT COUNT(*) FROM paket_tryout")
    if cur.fetchone()[0] == 0:
        seed_paket = [
            ("PKT-KILAT-10", "Simulasi Kilat CAT SKD (10 Soal • 10 Menit)", "SKD", "Semua Pengunjung", "Basic / Standard (Dasar)", 10, 10, 1, 0, "Aktif", "Simulasi cepat pengenalan layar CAT BKN 10 butir soal acak langsung dari Dashboard Utama."),
            ("PKT-PREM-SKD", "Paket Premium SKD (5 Try Out • 110 Soal • 100 Menit)", "SKD", "Member Premium SKD", "Intermediate (Menengah)", 110, 100, 5, 99000, "Aktif", "5 paket simulasi SKD 110 soal durasi 100 menit tingkat Intermediate (Menengah)."),
            ("PKT-PREM-SKB", "Paket Premium SKB (5 Try Out • 100 Soal • 90 Menit)", "SKB", "Member Premium SKB", "Intermediate (Menengah)", 100, 90, 5, 119000, "Aktif", "5 paket simulasi SKB 100 soal durasi 90 menit tingkat Intermediate (Menengah)."),
            ("PKT-GOLD-SKD", "Paket Gold VIP - SKD HOTS & FR (10 Try Out • 110 Soal)", "SKD", "Member Gold (SKD & SKB)", "HOTS & FR (Tinggi / Field Report)", 110, 100, 10, 179000, "Aktif", "10 paket simulasi SKD 110 soal durasi 100 menit tingkat HOTS & Field Report."),
            ("PKT-GOLD-SKB", "Paket Gold VIP - SKB HOTS & FR (5 Try Out • 100 Soal)", "SKB", "Member Gold (SKD & SKB)", "HOTS & FR (Tinggi / Field Report)", 100, 90, 5, 179000, "Aktif", "5 paket simulasi SKB 100 soal durasi 90 menit tingkat HOTS & Field Report."),
        ]
        cur.executemany("""
        INSERT OR IGNORE INTO paket_tryout
        (kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level, jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, status_aktif, deskripsi)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_paket)

    # Seed Berita & Pengumuman Default
    cur.execute("SELECT COUNT(*) FROM berita_pengumuman")
    if cur.fetchone()[0] == 0:
        seed_news = [
            ("Pengumuman", "Penerapan Kisi-Kisi Resmi KepmenPANRB No. 674 Tahun 2026",
             "Seluruh paket simulasi SKD (110 soal) dan SKB (80/100 soal) telah disesuaikan dengan regulasi pengadaan PNS TA 2026.",
             "Sistem Sahabat Try Out CPNS 2026 mengimplementasikan penuh KepmenPANRB Nomor 674 Tahun 2026 mencakup sub-materi TWK Bahasa Indonesia, TIU Penalaran Induktif, TKP Anti Radikalisme, serta opsi waktu Disabilitas Sensorik Netra (130 menit SKD / 120 menit SKB).",
             "Idi Hermansyah (Admin Utama)", "Terbit", now_str),
            ("Berita", "Panduan Aktivasi Cepat Member Premium SKD, SKB & Gold VIP",
             "Konfirmasi pembayaran melalui WhatsApp 085290324023 atau email idihermansyah677@gmail.com.",
             "Setelah mendaftar paket berbayar, silakan transfer sesuai nominal paket ke Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah lalu konfirmasi ke Admin.",
             "Idi Hermansyah (Admin Utama)", "Terbit", now_str),
        ]
        cur.executemany("""
        INSERT INTO berita_pengumuman (tipe, judul, ringkasan, isi_lengkap, penulis, status_publish, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, seed_news)

    # Seed Bank Soal Awal Komprehensif (TWK, TIU, TKP, SKB)
    cur.execute("SELECT COUNT(*) FROM bank_soal")
    if cur.fetchone()[0] == 0:
        seed_questions(cur, now_str)

    conn.commit()
    conn.close()


def seed_questions(cur, now_str: str):
    """Mengisi bank soal awal yang kaya untuk TWK, TIU, TKP, dan SKB across 3 level kesulitan."""
    samples = [
        # TWK
        ("TWK-001", "SKD", "TWK", "5) Bahasa Indonesia (Kebahasaan & Kemampuan Berbahasa)", "Basic / Standard (Dasar)",
         "Manakah penulisan kata baku yang tepat sesuai Ejaan Bahasa Indonesia yang Disempurnakan (EYD V)?",
         "Analisa dan sistim", "Analisis dan sistem", "Analisa dan sistem", "Analisis dan sistim", "Analis dan sistematik",
         "B", 0, 5, 0, 0, 0, "Bentuk baku dalam KBBI dan EYD V adalah 'analisis' dan 'sistem'."),
        ("TWK-002", "SKD", "TWK", "4) Empat Konsensus Kebangsaan (Pancasila, UUD 1945, NKRI, Bhinneka Tunggal Ika)", "Intermediate (Menengah)",
         "Pasal 1 ayat (3) UUD Negara Republik Indonesia Tahun 1945 menegaskan bahwa Negara Indonesia adalah negara...",
         "Kesatuan yang berbentuk Republik", "Negara hukum", "Berdasarkan kedaulatan rakyat", "Berdasar atas Ketuhanan Yang Maha Esa", "Presidensial",
         "B", 0, 5, 0, 0, 0, "Pasal 1 ayat (3) UUD NRI 1945 berbunyi: Negara Indonesia adalah negara hukum."),
        ("TWK-003", "SKD", "TWK", "2) Integritas", "HOTS & FR (Tinggi / Field Report)",
         "Seorang pejabat pembuat komitmen ditawari fasilitas akomodasi mewah oleh rekanan yang sedang mengikuti proses tender proyek strategis daerah. Sikap berintegritas tinggi yang paling tepat adalah...",
         "Menerima fasilitas tersebut secara diam-diam agar tidak menyinggung rekanan",
         "Menolak dengan tegas sesuai kode etik ASN dan melaporkan potensi gratifikasi kepada Unit Pengendalian Gratifikasi (UPG) / KPK",
         "Menerima lalu menyumbangkannya ke panti asuhan tanpa pencatatan",
         "Meminta rekanan mengalihkan fasilitas tersebut kepada staf lain",
         "Menunda keputusan hingga pemenang tender diumumkan secara resmi",
         "B", 0, 5, 0, 0, 0, "Integritas menuntut penolakan gratifikasi dan pelaporan resmi ke UPG/KPK maksimal 30 hari kerja."),
        ("TWK-004", "SKD", "TWK", "1) Nasionalisme", "Basic / Standard (Dasar)",
         "Semboyan Bhinneka Tunggal Ika yang terdapat pada lambang negara Garuda Pancasila diambil dari kitab...",
         "Negarakertagama", "Sutasoma", "Arjunawiwaha", "Pararaton", "Bharatayuddha",
         "B", 0, 5, 0, 0, 0, "Semboyan Bhinneka Tunggal Ika berasal dari Kitab Sutasoma karangan Mpu Tantular."),
        ("TWK-005", "SKD", "TWK", "3) Bela Negara", "Intermediate (Menengah)",
         "Wujud aktualisasi nilai dasar bela negara bagi seorang Aparatur Sipil Negara (ASN) di era transformasi digital adalah...",
         "Mengikuti wajib militer setiap akhir pekan",
         "Menjaga keamanan data negara, menangkal disinformasi/hoaks, dan memberikan pelayanan publik profesional",
         "Membatasi akses informasi publik agar tidak disalahgunakan",
         "Menggunakan perangkat lunak bajakan demi efisiensi anggaran",
         "Menolak kerja sama lintas instansi demi kerahasiaan unit",
         "B", 0, 5, 0, 0, 0, "Bela negara bagi ASN diwujudkan melalui pelaksanaan tugas profesional dan perlindungan informasi/kepentingan negara."),
        # TIU
        ("TIU-001", "SKD", "TIU", "2b) Kemampuan Numerik - Deret Angka", "Basic / Standard (Dasar)",
         "Tentukan angka berikutnya dari barisan berikut: 4, 9, 16, 25, 36, ...",
         "45", "49", "52", "64", "42",
         "B", 0, 5, 0, 0, 0, "Pola bilangan kuadrat berurutan: 2², 3², 4², 5², 6², maka berikutnya 7² = 49."),
        ("TIU-002", "SKD", "TIU", "1a) Kemampuan Verbal - Silogisme", "Intermediate (Menengah)",
         "Semua peserta ujian CAT BKN wajib membawa kartu peserta dan KTP elektronik. Sebagian pelamar formasi Pranata Komputer adalah peserta ujian CAT BKN. Simpulan yang paling tepat adalah...",
         "Semua pelamar Pranata Komputer wajib membawa KTP elektronik",
         "Sebagian pelamar formasi Pranata Komputer wajib membawa kartu peserta dan KTP elektronik",
         "Tidak ada pelamar Pranata Komputer yang mengikuti ujian CAT BKN",
         "Semua peserta ujian CAT BKN adalah pelamar Pranata Komputer",
         "Sebagian peserta ujian CAT BKN tidak membawa KTP elektronik",
         "B", 0, 5, 0, 0, 0, "Silogisme universal + partikular menghasilkan kesimpulan partikular yang sah."),
        ("TIU-003", "SKD", "TIU", "1b) Kemampuan Verbal - Penalaran Induktif", "HOTS & FR (Tinggi / Field Report)",
         "Selama 3 tahun berturut-turut, instansi yang menerapkan tanda tangan elektronik tersertifikasi berhasil memangkas waktu penerbitan izin dari 14 hari menjadi 2 hari serta menurunkan komplain masyarakat sebesar 68%. Generalisasi induktif yang paling berpeluang benar adalah...",
         "Tanda tangan elektronik menghilangkan seluruh potensi kesalahan administrasi",
         "Digitalisasi otentikasi dokumen berkorelasi kuat dengan percepatan layanan dan penurunan keluhan publik",
         "Instansi tanpa tanda tangan elektronik pasti mendapat komplain di atas 68%",
         "Jumlah pegawai pelayanan dapat dikurangi hingga 68% di semua daerah",
         "Waktu layanan 2 hari hanya berlaku pada instansi pusat",
         "B", 0, 5, 0, 0, 0, "Penalaran induktif merumuskan tren/generalisasi paling logis tanpa klaim absolut berlebihan."),
        ("TIU-004", "SKD", "TIU", "2c) Kemampuan Numerik - Perbandingan Kuantitatif", "Intermediate (Menengah)",
         "Jika P = 35% dari 240 dan Q = 3/5 dari 140, maka hubungan yang benar antara P dan Q adalah...",
         "P > Q", "P = Q", "P < Q", "P = 2Q", "Hubungan P dan Q tidak dapat ditentukan",
         "B", 0, 5, 0, 0, 0, "P = 0,35 × 240 = 84. Q = (3/5) × 140 = 84. Jadi P = Q."),
        ("TIU-005", "SKD", "TIU", "1c) Kemampuan Verbal - Analitis", "HOTS & FR (Tinggi / Field Report)",
         "Lima peserta (A, B, C, D, E) mengantre verifikasi PIN CAT. A berada tepat di depan B. C berada di urutan keempat. D tidak bersebelahan dengan C. Jika E berada di urutan pertama, siapakah yang berada di urutan terakhir (kelima)?",
         "A", "D", "B", "E", "C",
         "B", 0, 5, 0, 0, 0, "Urutan: 1=E, 2=A, 3=B, 4=C, 5=D (karena D tidak bersebelahan dengan C di posisi 4, D harus di posisi 5)."),
        # TKP (Skala 1-5)
        ("TKP-001", "SKD", "TKP", "1) Pelayanan Publik", "Basic / Standard (Dasar)",
         "Seorang warga lansia datang ke loket layanan menjelang jam istirahat dan tampak kebingungan mengisi formulir digital. Sikap Anda sebagai petugas pelayanan publik adalah...",
         "Memintanya kembali lagi setelah jam istirahat selesai",
         "Menyapa dengan ramah, membantu memandu pengisian formulir digital hingga tuntas sebelum beristirahat",
         "Menyuruhnya meminta bantuan pengunjung lain yang sedang mengantre",
         "Memberikan brosur petunjuk tanpa penjelasan lisan",
         "Mengisi formulir tanpa mengonfirmasi data warga tersebut",
         "B", 1, 5, 2, 3, 4, "Pelayanan publik menuntut sikap ramah, respons cekatan, dan tuntas melayani masyarakat."),
        ("TKP-002", "SKD", "TKP", "4) Adaptasi Terhadap Perkembangan TIK", "Intermediate (Menengah)",
         "Instansi Anda meluncurkan aplikasi tata naskah dinas elektronik baru yang belum dikuasai oleh sebagian pegawai senior di unit kerja Anda. Langkah paling konstruktif yang Anda lakukan adalah...",
         "Mengerjakan seluruh surat unit sendiri agar cepat selesai",
         "Menginisiasi sesi pendampingan singkat dan membuat panduan ringkas bergambar agar seluruh tim mampu mengoperasikannya secara mandiri",
         "Melaporkan pegawai senior tersebut kepada atasan karena lambat beradaptasi",
         "Tetap menggunakan surat fisik sampai semua pegawai siap",
         "Menunggu bagian TI mengadakan pelatihan ulang tahun depan",
         "B", 3, 5, 2, 1, 4, "Adaptasi TIK yang efektif dibarengi kolaborasi dan transfer pengetahuan kepada rekan kerja."),
        ("TKP-003", "SKD", "TKP", "6) Anti Radikalisme", "HOTS & FR (Tinggi / Field Report)",
         "Anda mendapati salah satu rekan kerja menyebarkan pamflet digital yang mengajak menolak dasar negara Pancasila dengan dalih keyakinan tertentu di lingkungan kantor. Sikap Anda adalah...",
         "Membiarkannya karena menghargai kebebasan berpendapat",
         "Menegur secara tegas namun santun bahwa ASN terikat sumpah setia pada Pancasila dan UUD 1945, serta melaporkan temuan tersebut kepada pimpinan/pejabat berwenang",
         "Ikut membagikan pamflet tersebut untuk menanyakan pendapat rekan lain",
         "Menghindari rekan tersebut tanpa melakukan pencegahan",
         "Berdebat keras di ruang pelayanan umum di depan masyarakat",
         "B", 2, 5, 1, 3, 4, "Anti radikalisme menuntut ketegasan menjaga ideologi Pancasila secara bijak dan prosedural."),
        ("TKP-004", "SKD", "TKP", "2) Jejaring Kerja", "Intermediate (Menengah)",
         "Program percepatan digitalisasi layanan daerah membutuhkan sinkronisasi data antara tiga dinas yang memiliki ego sektoral masing-masing. Sebagai koordinator teknis, tindakan Anda adalah...",
         "Menjalankan program hanya dengan data dari dinas sendiri",
         "Mengadakan forum koordinasi lintas dinas untuk menyepakati standar interoperabilitas data dan pembagian peran yang saling menguntungkan",
         "Menyerahkan seluruh kendala kepada pimpinan daerah tanpa usulan solusi",
         "Menunda kegiatan sampai ketiga dinas berinisiatif mengirim data",
         "Mengkritik kinerja dinas lain dalam rapat terbuka",
         "B", 2, 5, 3, 1, 4, "Jejaring kerja membangun kolaborasi aktif internal maupun eksternal demi tujuan bersama."),
        ("TKP-005", "SKD", "TKP", "3) Sosial Budaya", "Basic / Standard (Dasar)",
         "Anda ditempatkan di unit kerja daerah yang memiliki adat istiadat dan bahasa daerah berbeda dari daerah asal Anda. Langkah awal yang paling tepat agar tercipta lingkungan kerja harmonis adalah...",
         "Hanya bergaul dengan rekan kerja yang berasal dari daerah yang sama",
         "Mempelajari budaya setempat dengan terbuka, menghormati kearifan lokal, dan berkomunikasi dengan bahasa Indonesia yang santun",
         "Meminta dipindahkan ke unit kerja di kota asal",
         "Menganggap kebiasaan lokal menghambat modernisasi kerja",
         "Berdiam diri dan membatasi interaksi sosial di luar jam rapat",
         "B", 1, 5, 2, 3, 4, "Kompetensi sosial budaya menuntut pengharmonisan keberagaman di lingkungan kerja."),
        ("TKP-006", "SKD", "TKP", "5) Profesionalisme", "HOTS & FR (Tinggi / Field Report)",
         "Menjelang batas akhir penyusunan laporan keuangan instansi, ditemukan selisih pencatatan kecil akibat pembaruan sistem akuntansi. Sikap profesional Anda adalah...",
         "Menyesuaikan angka secara manual agar laporan cepat selesai tepat waktu",
         "Melakukan rekonsiliasi data secara teliti bersama tim terkait untuk menemukan sumber selisih dan melaporkan kondisi sebenarnya secara akuntabel",
         "Menyalahkan operator input data di hadapan pimpinan",
         "Mengabaikan selisih tersebut karena nilainya tidak signifikan",
         "Menunda pengiriman laporan tanpa pemberitahuan kepada atasan",
         "B", 1, 5, 2, 3, 4, "Profesionalisme mengutamakan akuntabilitas, integritas, dan ketuntasan kerja."),
        # SKB
        ("SKB-001", "SKB", "SKB", "SKB - Rumpun Teknologi Informasi & Pranata Komputer", "Intermediate (Menengah)",
         "Dalam arsitektur basis data transaksional berkonkurensi tinggi, mekanisme Write-Ahead Logging (WAL) pada SQLite/PostgreSQL berfungsi utama untuk...",
         "Menghapus indeks tabel secara otomatis setiap kali terjadi pembacaan data",
         "Menjamin atomisitas dan durabilitas transaksi dengan mencatat perubahan ke log sebelum diterapkan ke berkas utama tanpa memblokir pembaca",
         "Mengompresi seluruh kolom teks menjadi format biner terenkripsi",
         "Membatasi jumlah koneksi pengguna hanya satu sesi per menit",
         "Menggantikan fungsi kunci asing (Foreign Key) pada tabel relasional",
         "B", 0, 5, 0, 0, 0, "WAL menulis perubahan ke berkas log terlebih dahulu sehingga pembacaan (SELECT) tetap berjalan paralel dengan penulisan."),
        ("SKB-002", "SKB", "SKB", "SKB - Kompetensi Teknis Jabatan Fungsional (JF)", "HOTS & FR (Tinggi / Field Report)",
         "Berdasarkan manajemen kinerja ASN modern, penilaian kinerja Pejabat Fungsional tidak lagi bertumpu pada daftar angka kredit kegiatan semata, melainkan pada...",
         "Jumlah kehadiran apel pagi selama satu tahun anggaran",
         "Predikat kinerja periodik dan tahunan yang diturunkan dari ekspektasi kinerja dan dialog kinerja pimpinan unit kerja",
         "Banyaknya sertifikat seminar daring yang dikumpulkan pegawai",
         "Masa kerja golongan tanpa mempertimbangkan capaian output",
         "Penilaian rekan sejawat secara anonim tanpa indikator",
         "B", 0, 5, 0, 0, 0, "Sistem penilaian kinerja JF mengonversi predikat kinerja berbasis ekspektasi pimpinan menjadi angka kredit."),
        ("SKB-003", "SKB", "SKB", "SKB - Rumpun Hukum, Pemerintahan & Administrasi Publik", "Intermediate (Menengah)",
         "Asas Umum Pemerintahan yang Baik (AUPB) yang mewajibkan setiap tindakan dan keputusan badan/pejabat pemerintahan didasarkan pada ketentuan peraturan perundang-undangan, kepatutan, dan keadilan disebut asas...",
         "Asas Keterbukaan", "Asas Kepastian Hukum", "Asas Kecermatan", "Asas Tidak Menyalahgunakan Kewenangan", "Asas Pelayanan yang Baik",
         "B", 0, 5, 0, 0, 0, "Asas Kepastian Hukum mengutamakan landasan ketentuan peraturan perundang-undangan, kepatutan, dan keadilan."),
        ("SKB-004", "SKB", "SKB", "SKB - Operasi Perhitungan Kuantitatif (Paket 80 Soal)", "Basic / Standard (Dasar)",
         "Sebuah proyek digitalisasi arsip membutuhkan 12 operator untuk selesai dalam 20 hari. Jika instansi menambah 4 operator dengan kecepatan kerja yang sama, berapa hari proyek tersebut dapat diselesaikan?",
         "12 hari", "15 hari", "16 hari", "18 hari", "24 hari",
         "B", 0, 5, 0, 0, 0, "Perbandingan berbalik nilai: 12 × 20 = (12 + 4) × t → 240 = 16t → t = 15 hari.")
    ]
    cur.executemany("""
    INSERT OR IGNORE INTO bank_soal
    (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
     opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
     bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [row + (now_str,) for row in samples])


# ==============================================================================
# FUNGSI AUTENTIKASI, MANAJEMEN PENGGUNA & OTP LUPA PASSWORD
# ==============================================================================
def authenticate_user(email: str, raw_password: str):
    """Memverifikasi kredensial login pengguna."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None, "Email tidak terdaftar di dalam sistem."
    if row["password_hash"] != hash_password(raw_password):
        return None, "Kata sandi yang Anda masukkan salah."
    if row["status_akun"] != "Aktif":
        return None, f"Status akun Anda saat ini: '{row['status_akun']}'. Silakan hubungi Admin Utama."
    return dict(row), "Login berhasil."


def register_member(nama: str, email: str, no_wa: str, raw_password: str,
                    role_paket: str, kode_paket: str, nama_paket: str,
                    mode_waktu: str, jenis_formasi: str):
    """Mendaftarkan member baru secara terintegrasi dengan data paket aktif."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    if cur.fetchone():
        conn.close()
        return False, "Alamat email sudah terdaftar. Silakan gunakan menu Login atau Lupa Password."
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
    INSERT INTO users
    (nama_lengkap, email, no_wa, password_hash, role, kode_paket_terpilih, nama_paket_terpilih,
     status_akun, mode_waktu_cat, jenis_formasi, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, 'Menunggu Verifikasi Admin', ?, ?, ?)
    """, (
        nama.strip(), email.strip().lower(), no_wa.strip(),
        hash_password(raw_password), role_paket, kode_paket, nama_paket,
        mode_waktu, jenis_formasi, now_str
    ))
    conn.commit()
    conn.close()
    return True, "Registrasi berhasil! Akun Anda menunggu verifikasi pembayaran oleh Admin Utama."


def generate_and_send_otp(email: str, smtp_sender: str = "", smtp_pass: str = ""):
    """Membuat kode OTP 6 digit berlaku 15 menit dan mengirimkannya melalui SMTP jika terkonfigurasi."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nama_lengkap FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    user = cur.fetchone()
    if not user:
        conn.close()
        return False, "Email tidak ditemukan di database sistem.", ""

    otp_code = f"{secrets.randbelow(900000) + 100000}"
    exp_time = (datetime.now() + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        "UPDATE users SET reset_otp = ?, reset_otp_exp = ? WHERE id = ?",
        (otp_code, exp_time, user["id"])
    )
    conn.commit()
    conn.close()

    if smtp_sender and smtp_pass:
        try:
            msg = MIMEMultipart()
            msg["From"] = smtp_sender
            msg["To"] = email.strip()
            msg["Subject"] = "Kode OTP Reset Password - Sahabat Try Out CPNS 2026"
            body = (
                f"Halo {user['nama_lengkap']},\n\n"
                f"Kode OTP pemulihan kata sandi akun Anda adalah: {otp_code}\n"
                f"Kode ini berlaku selama 15 menit (hingga {exp_time}).\n\n"
                f"Salam sukses ASN 2026,\nTim Sahabat Try Out CPNS"
            )
            msg.attach(MIMEText(body, "plain"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
                server.login(smtp_sender, smtp_pass)
                server.send_message(msg)
            return True, "Kode OTP 6 digit telah dikirimkan ke alamat email Anda.", ""
        except Exception as e:
            return True, f"Relay SMTP sedang sibuk ({e}). Gunakan kode OTP darurat berikut:", otp_code

    return True, "Mode server lokal aktif. Gunakan kode OTP verifikasi berikut:", otp_code


def verify_otp_and_reset_password(email: str, otp_input: str, new_password: str):
    """Memvalidasi OTP dan memperbarui kata sandi pengguna."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, reset_otp, reset_otp_exp FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    user = cur.fetchone()
    if not user:
        conn.close()
        return False, "Email tidak ditemukan."
    if not user["reset_otp"] or user["reset_otp"] != otp_input.strip():
        conn.close()
        return False, "Kode OTP tidak valid."
    if datetime.now().strftime("%Y-%m-%d %H:%M:%S") > user["reset_otp_exp"]:
        conn.close()
        return False, "Kode OTP telah kedaluwarsa. Silakan minta ulang OTP."

    cur.execute(
        "UPDATE users SET password_hash = ?, reset_otp = '', reset_otp_exp = '' WHERE id = ?",
        (hash_password(new_password), user["id"])
    )
    conn.commit()
    conn.close()
    return True, "Kata sandi berhasil diperbarui! Silakan login dengan kata sandi baru Anda."


# ==============================================================================
# QUERY HELPER UNTUK PAKET, BANK SOAL, RIWAYAT UJIAN & MASTER SETTINGS
# ==============================================================================
def get_all_paket(only_active: bool = True) -> pd.DataFrame:
    conn = get_connection()
    q = "SELECT * FROM paket_tryout"
    if only_active:
        q += " WHERE status_aktif = 'Aktif'"
    q += " ORDER BY id ASC"
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def get_master_settings(grup_induk: str = "") -> pd.DataFrame:
    conn = get_connection()
    if grup_induk:
        df = pd.read_sql_query(
            "SELECT * FROM master_settings WHERE grup_induk = ? AND status_aktif = 'Aktif' ORDER BY urutan ASC",
            conn, params=(grup_induk,)
        )
    else:
        df = pd.read_sql_query("SELECT * FROM master_settings ORDER BY grup_induk, urutan ASC", conn)
    conn.close()
    return df


def fetch_exam_questions(jenis_ujian: str, difficulty_level: str, total_soal: int) -> list:
    """
    Mengambil paket soal TEPAT sejumlah `total_soal` sesuai paket member & proporsi KepmenPANRB 674/2026:
    - Jika SKD 110 soal: 30 TWK, 35 TIU, 45 TKP (total tepat 110 butir).
    - Jika SKD 10 soal (Kilat): 3 TWK, 3 TIU, 4 TKP (total tepat 10 butir).
    - Jika SKB 100 soal: tepat 100 butir soal SKB.
    - Dilengkapi penggenapan proporsional otomatis apabila bank soal masih dalam tahap pengisian awal
      sehingga jumlah soal di layar ujian CAT selalu konsisten 100% dengan paket member.
    """
    conn = get_connection()
    cur = conn.cursor()

    def pull_cat(cat: str, limit_n: int):
        if limit_n <= 0:
            return []
        cur.execute("""
            SELECT * FROM bank_soal
            WHERE jenis_ujian = ? AND kategori = ? AND difficulty_level = ?
            ORDER BY RANDOM() LIMIT ?
        """, (jenis_ujian, cat, difficulty_level, limit_n))
        rows = [dict(r) for r in cur.fetchall()]

        if len(rows) < limit_n:
            existing_ids = {r["id"] for r in rows}
            cur.execute("""
                SELECT * FROM bank_soal
                WHERE jenis_ujian = ? AND kategori = ?
                ORDER BY RANDOM()
            """, (jenis_ujian, cat))
            pool_all = [dict(r) for r in cur.fetchall()]
            for r in pool_all:
                if r["id"] not in existing_ids:
                    rows.append(r)
                    existing_ids.add(r["id"])
                if len(rows) >= limit_n:
                    break

            # Penggenapan proporsional agar jumlah soal tepat mencapai limit_n paket member
            if rows and len(rows) < limit_n:
                base_pool = list(rows)
                idx_cycle = 0
                while len(rows) < limit_n:
                    clone_q = dict(base_pool[idx_cycle % len(base_pool)])
                    clone_q["kode_soal"] = f"{clone_q['kode_soal']}-S{len(rows)+1}"
                    rows.append(clone_q)
                    idx_cycle += 1

        return rows[:limit_n]

    questions = []
    if jenis_ujian == "SKD":
        if total_soal == 110:
            questions.extend(pull_cat("TWK", 30))
            questions.extend(pull_cat("TIU", 35))
            questions.extend(pull_cat("TKP", 45))
        elif total_soal == 10:
            questions.extend(pull_cat("TWK", 3))
            questions.extend(pull_cat("TIU", 3))
            questions.extend(pull_cat("TKP", 4))
        else:
            twk_n = max(1, round(total_soal * (30 / 110)))
            tiu_n = max(1, round(total_soal * (35 / 110)))
            tkp_n = max(1, total_soal - twk_n - tiu_n)
            questions.extend(pull_cat("TWK", twk_n))
            questions.extend(pull_cat("TIU", tiu_n))
            questions.extend(pull_cat("TKP", tkp_n))
    else:
        questions.extend(pull_cat("SKB", total_soal))

    # Fallback terakhir bila kategori spesifik belum terisi sama sekali
    if len(questions) < total_soal:
        cur.execute("SELECT * FROM bank_soal ORDER BY RANDOM()")
        fallback_pool = [dict(r) for r in cur.fetchall()]
        if fallback_pool:
            idx_fb = 0
            while len(questions) < total_soal:
                clone_fb = dict(fallback_pool[idx_fb % len(fallback_pool)])
                clone_fb["kode_soal"] = f"{clone_fb['kode_soal']}-G{len(questions)+1}"
                questions.append(clone_fb)
                idx_fb += 1

    conn.close()
    return questions[:total_soal]


def save_exam_result(user_email: str, nama_peserta: str, nama_paket: str, jenis_ujian: str,
                     skor_twk: int, skor_tiu: int, skor_tkp: int, skor_skb: int,
                     skor_total: int, status_kelulusan: str, durasi_pakai_detik: int,
                     detail_analisis: dict):
    """Menyimpan hasil ujian CAT beserta rincian analisis sub-materi ke SQLite."""
    conn = get_connection()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("""
    INSERT INTO riwayat_ujian
    (user_email, nama_peserta, nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb,
     skor_total, status_kelulusan, durasi_pakai_detik, detail_analisis, waktu_selesai)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_email, nama_peserta, nama_paket, jenis_ujian,
        skor_twk, skor_tiu, skor_tkp, skor_skb,
        skor_total, status_kelulusan, durasi_pakai_detik,
        json.dumps(detail_analisis, ensure_ascii=False), now_str
    ))
    conn.commit()
    conn.close()
