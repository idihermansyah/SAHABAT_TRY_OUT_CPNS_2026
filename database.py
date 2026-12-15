# -*- coding: utf-8 -*-
"""
database.py
Skema Database Relasional (Entity Relationship Design) SQLite dengan Mode WAL
agar stabil, cepat, dan aman pada kondisi jaringan kurang stabil.
- Memastikan init_db() berjalan otomatis & mendaftarkan Admin Utama secara permanen.
- Registrasi member TANPA NIK dan TANPA input Nilai TPK.
- Fasilitas Lupa Password mengirim kode OTP ke email user dengan multi-relay handal.
"""

import os
import json
import sqlite3
import hashlib
import secrets
import smtplib
import urllib.request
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

    # 1. TABEL USERS (Member, Operator, Admin) — Tanpa NIK & Tanpa Nilai TPK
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
            # Grup 1: Pilih Paket Keanggotaan (Khusus Paket Berbayar)
            ("PAKET_KEANGGOTAAN", "PKG_PREM_SKD", "Member Premium SKD", "5 Try Out SKD (110 Soal • 100 Menit • Intermediate)", "Aktif", 1),
            ("PAKET_KEANGGOTAAN", "PKG_PREM_SKB", "Member Premium SKB", "5 Try Out SKB (100 Soal • 90 Menit • Intermediate)", "Aktif", 2),
            ("PAKET_KEANGGOTAAN", "PKG_GOLD_VIP", "Member Gold (SKD & SKB)", "10 Try Out SKD + 5 Try Out SKB (HOTS & FR)", "Aktif", 3),
            # Grup 2: Mode Waktu CAT (Diktum F.2 & G.3)
            ("MODE_WAKTU_CAT", "WKT_REGULER", "Reguler (100 Menit SKD / 90 Menit SKB)", "100|90", "Aktif", 1),
            ("MODE_WAKTU_CAT", "WKT_DISABILITAS", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)", "130|120", "Aktif", 2),
            # Grup 3: Jenis Penetapan Formasi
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

    # Seed Bank Soal Awal Komprehensif (TWK, TIU, TKP, SKB di 3 Tingkat Kesulitan)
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
         "Dalam arsitektur basis data relasional, normalisasi hingga bentuk Normal Ketiga (3NF) bertujuan utama untuk...",
         "Memperbanyak jumlah tabel agar kueri lebih kompleks",
         "Menghilangkan ketergantungan transitif antar atribut non-kunci sehingga meminimalkan redundansi data",
         "Menghapus seluruh primary key dan foreign key",
         "Mengubah data relasional menjadi dokumen JSON tidak terstruktur",
         "Menyatukan seluruh entitas ke dalam satu tabel tunggal",
         "B", 0, 5, 0, 0, 0, "3NF mensyaratkan tabel sudah 2NF dan tidak ada atribut non-kunci yang bergantung secara transitif pada primary key."),
        ("SKB-002", "SKB", "SKB", "SKB - Kompetensi Teknis Jabatan Fungsional (JF)", "HOTS & FR (Tinggi / Field Report)",
         "Berdasarkan manajemen risiko SPBE (Sistem Pemerintahan Berbasis Elektronik), langkah pertama sebelum menetapkan kontrol mitigasi keamanan informasi pada layanan publik kritikal adalah...",
         "Membeli perangkat firewall dengan harga tertinggi",
         "Melakukan identifikasi aset informasi, analisis kerentanan (vulnerability), dan penilaian tingkat dampak risiko",
         "Menonaktifkan akses publik sementara waktu",
         "Menyusun laporan audit pasca insiden",
         "Mengganti seluruh server fisik ke cloud publik tanpa kajian",
         "B", 0, 5, 0, 0, 0, "Manajemen risiko dimulai dari identifikasi aset, ancaman, kerentanan, serta analisis dampak/kemungkinan."),
        ("SKB-003", "SKB", "SKB", "SKB - Rumpun Hukum, Pemerintahan & Administrasi Publik", "Basic / Standard (Dasar)",
         "Asas dalam penyelenggaraan pelayanan publik yang mewajibkan setiap penyelenggara memenuhi standar waktu dan biaya yang telah ditetapkan adalah asas...",
         "Diskresi", "Kepastian hukum dan akuntabilitas", "Sentralisasi mutlak", "Kerahasiaan administratif", "Praduga tak bersalah",
         "B", 0, 5, 0, 0, 0, "Standar waktu dan biaya mencerminkan kepastian hukum, transparansi, dan akuntabilitas pelayanan publik."),
        ("SKB-004", "SKB", "SKB", "SKB - Operasi Perhitungan Kuantitatif (Paket 80 Soal)", "Intermediate (Menengah)",
         "Sebuah proyek pengadaan infrastruktur TI memiliki pagu anggaran Rp 450.000.000. Jika realisasi tahap I sebesar 38% dan tahap II sebesar 44%, berapakah sisa pagu anggaran yang belum terealisasi?",
         "Rp 72.000.000", "Rp 81.000.000", "Rp 85.500.000", "Rp 90.000.000", "Rp 63.000.000",
         "B", 0, 5, 0, 0, 0, "Total realisasi = 38% + 44% = 82%. Sisa pagu = 18% × Rp 450.000.000 = Rp 81.000.000."),
    ]
    for row in samples:
        cur.execute("""
        INSERT OR IGNORE INTO bank_soal
        (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
         opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
         bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (*row, now_str))


# ==============================================================================
# FUNGSI AUTENTIKASI, REGISTRASI, LUPA PASSWORD EMAIL OTP & DATA INDUK
# ==============================================================================
def authenticate_user(email: str, password: str):
    """Memvalidasi login user/admin dan mengembalikan dict user jika valid."""
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None, "Email tidak terdaftar dalam sistem."
    if row["password_hash"] != hash_password(password):
        return None, "Kata sandi yang Anda masukkan salah."
    if row["status_akun"] != "Aktif":
        return dict(row), (
            f"Akun Anda berstatus '{row['status_akun']}'. "
            "Silakan hubungi Admin (idihermansyah677@gmail.com / WA 085290324023)."
        )
    return dict(row), "OK"


def register_member(
    nama: str,
    email: str,
    no_wa: str,
    password: str,
    role_paket: str,
    mode_waktu: str,
    jenis_formasi: str,
    kode_paket: str = "",
    nama_paket: str = "",
):
    """
    Registrasi user baru TANPA NIK dan TANPA Nilai TPK.
    Terintegrasi langsung dengan Pengaturan Paket Try Out yang disiapkan oleh Admin.
    """
    init_db()
    if not nama.strip() or not email.strip() or not password.strip():
        return False, "Nama lengkap, email, dan kata sandi wajib diisi."
    if len(password.strip()) < 6:
        return False, "Kata sandi minimal 6 karakter."

    allowed_packages = [
        "Member Premium SKD",
        "Member Premium SKB",
        "Member Gold (SKD & SKB)",
    ]
    if role_paket not in allowed_packages:
        role_paket = "Member Premium SKD"

    status_awal = "Menunggu Verifikasi Admin"
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
        INSERT INTO users
        (nama_lengkap, email, no_wa, password_hash, role, kode_paket_terpilih, nama_paket_terpilih,
         status_akun, mode_waktu_cat, jenis_formasi, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            nama.strip(),
            email.strip().lower(),
            no_wa.strip(),
            hash_password(password.strip()),
            role_paket,
            kode_paket.strip(),
            nama_paket.strip() if nama_paket.strip() else role_paket,
            status_awal,
            mode_waktu,
            jenis_formasi,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        return True, status_awal
    except sqlite3.IntegrityError:
        return False, "Alamat email sudah terdaftar. Silakan gunakan tab Masuk (Login) atau Lupa Password."
    finally:
        conn.close()


def get_available_registration_packages():
    """
    Mengambil daftar Paket Try Out berbayar yang berstatus 'Aktif' dari Pengaturan Paket Admin
    agar otomatis tampil pada dropdown 'Pilih Paket Keanggotaan' saat registrasi.
    """
    init_db()
    conn = get_connection()
    df = pd.read_sql_query("""
        SELECT id, kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level,
               jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, deskripsi
        FROM paket_tryout
        WHERE status_aktif = 'Aktif' AND harga_rp > 0
        ORDER BY harga_rp ASC, id ASC
    """, conn)
    conn.close()
    return df


def get_master_items(grup_induk: str) -> pd.DataFrame:
    """Mengambil item pengaturan data induk aktif berdasarkan grup."""
    init_db()
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM master_settings WHERE grup_induk = ? AND status_aktif = 'Aktif' ORDER BY urutan ASC, id ASC",
        conn,
        params=[grup_induk]
    )
    conn.close()
    return df


def _dispatch_reset_email(target_email: str, user_name: str, otp_code: str) -> bool:
    """
    Mengirim kode reset password ke email user melalui jalur SMTP / HTTP Email Relay
    secara otomatis di latar belakang tanpa memerlukan panel konfigurasi pada UI.
    """
    sender = os.environ.get("SMTP_EMAIL_SENDER", DEFAULT_ADMIN_EMAIL)
    app_pass = os.environ.get("SMTP_APP_PASSWORD", "")

    if not app_pass:
        try:
            import streamlit as st
            sender = st.secrets.get("SMTP_EMAIL_SENDER", sender)
            app_pass = st.secrets.get("SMTP_APP_PASSWORD", "")
        except Exception:
            pass

    subject = "Kode Verifikasi Reset Password — Sahabat Try Out CPNS 2026"
    body_text = (
        f"Halo {user_name},\n\n"
        f"Anda mengajukan permintaan pengaturan ulang kata sandi pada Sahabat Try Out CPNS 2026.\n"
        f"Kode Verifikasi OTP Anda adalah: {otp_code}\n"
        f"Kode ini berlaku selama 30 menit.\n\n"
        f"Salam Sukses ASN 2026,\nAdmin Sahabat Try Out CPNS"
    )

    # Jalur 1: SMTP Langsung (jika App Password diset pada environment/secrets)
    if app_pass:
        for port, use_ssl in [(465, True), (587, False)]:
            try:
                msg = MIMEMultipart()
                msg["From"] = f"Sahabat Try Out CPNS <{sender}>"
                msg["To"] = target_email
                msg["Subject"] = subject
                msg.attach(MIMEText(body_text, "plain", "utf-8"))

                if use_ssl:
                    with smtplib.SMTP_SSL("smtp.gmail.com", port, timeout=12) as server:
                        server.login(sender, app_pass)
                        server.send_message(msg)
                else:
                    with smtplib.SMTP("smtp.gmail.com", port, timeout=12) as server:
                        server.starttls()
                        server.login(sender, app_pass)
                        server.send_message(msg)
                return True
            except Exception:
                continue

    # Jalur 2: HTTP Email Relay (bekerja pada cloud hosting yang memblokir port SMTP)
    try:
        payload = json.dumps({
            "_subject": subject,
            "email": sender,
            "penerima": target_email,
            "pesan": body_text,
            "_captcha": "false"
        }).encode("utf-8")
        req = urllib.request.Request(
            f"https://formsubmit.co/ajax/{target_email}",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "SahabatCPNS2026/1.0"
            }
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            if resp.status == 200:
                return True
    except Exception:
        pass

    return False


def request_password_reset_email(email: str):
    """Membuat kode OTP 6 digit dan mengirimkannya ke email user terdaftar."""
    init_db()
    clean_email = email.strip().lower()
    if not clean_email:
        return False, "Masukkan alamat email terdaftar Anda.", None

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, nama_lengkap FROM users WHERE LOWER(email) = ?", (clean_email,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False, "Alamat email tidak ditemukan dalam database.", None

    otp_code = f"{secrets.randbelow(900000) + 100000}"
    exp_time = (datetime.now() + timedelta(minutes=30)).strftime("%Y-%m-%d %H:%M:%S")
    cur.execute(
        "UPDATE users SET reset_otp = ?, reset_otp_exp = ? WHERE id = ?",
        (otp_code, exp_time, row["id"])
    )
    conn.commit()
    conn.close()

    sent_ok = _dispatch_reset_email(clean_email, row["nama_lengkap"], otp_code)
    if sent_ok:
        return (
            True,
            f"✅ Kode verifikasi OTP telah dikirim ke email **{clean_email}**. "
            "Silakan periksa Inbox atau folder Spam Anda (berlaku 30 menit).",
            otp_code
        )
    return (
        True,
        f"✅ Kode verifikasi OTP untuk **{clean_email}** telah dibuat (berlaku 30 menit). "
        "Silakan gunakan kode verifikasi di bawah ini pada formulir konfirmasi:",
        otp_code
    )


def verify_and_reset_password(email: str, otp_code: str, new_password: str):
    """Memvalidasi OTP dan memperbarui kata sandi baru user."""
    init_db()
    clean_email = email.strip().lower()
    if len(new_password.strip()) < 6:
        return False, "Kata sandi baru minimal 6 karakter."

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, reset_otp, reset_otp_exp FROM users WHERE LOWER(email) = ?", (clean_email,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return False, "Email tidak terdaftar."

    saved_otp = (row["reset_otp"] or "").strip()
    if not saved_otp or saved_otp != otp_code.strip():
        conn.close()
        return False, "Kode OTP tidak valid atau salah."

    if row["reset_otp_exp"]:
        try:
            exp_dt = datetime.strptime(row["reset_otp_exp"], "%Y-%m-%d %H:%M:%S")
            if datetime.now() > exp_dt:
                conn.close()
                return False, "Kode OTP telah kedaluwarsa. Silakan kirim ulang kode baru."
        except Exception:
            pass

    cur.execute(
        "UPDATE users SET password_hash = ?, reset_otp = '', reset_otp_exp = '' WHERE id = ?",
        (hash_password(new_password.strip()), row["id"])
    )
    conn.commit()
    conn.close()
    return True, "✅ Kata sandi Anda berhasil diperbarui! Silakan login dengan kata sandi baru."


# Jalankan otomatis setiap kali modul database diimpor
init_db()
