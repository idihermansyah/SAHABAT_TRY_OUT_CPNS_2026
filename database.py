# ==============================================================================
# MODUL DATABASE SQLITE WAL + AUTO INIT_DB() + SEEDER BANK SOAL & DATA INDUK
# ==============================================================================
import os
import sqlite3
import hashlib
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data_persistent")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "sahabat_cpns_2026.db")


def hash_password(password: str) -> str:
    """Enkripsi kata sandi dengan SHA-256 salted."""
    salt = "SAHABAT_CPNS_2026_KEPMENPANRB_674"
    return hashlib.sha256(f"{salt}:{password}".encode("utf-8")).hexdigest()


def get_connection() -> sqlite3.Connection:
    """Membuka koneksi SQLite mode WAL agar cepat & aman pada jaringan tidak stabil."""
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def init_and_migrate_db():
    """
    Membangun seluruh tabel inti (users, packages, questions, master_settings,
    news_announcements, exam_sessions, audit_logs), memastikan akun Admin Utama
    (idihermansyah677@gmail.com / Ped2nncdba*) langsung terdaftar & aktif,
    serta mengisi data induk, paket default, dan bank soal awal secara idempoten.
    """
    conn = get_connection()
    cur = conn.cursor()

    # 1. Tabel Users (Tanpa NIK & Tanpa Nilai TPK demi kenyamanan pendaftar)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        no_wa TEXT,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'member_gratis',
        paket_nama TEXT NOT NULL DEFAULT 'Member Gratis',
        mode_waktu_cat TEXT NOT NULL DEFAULT 'Reguler (100 Menit SKD / 90 Menit SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        skor_skd_2024 INTEGER DEFAULT 0,
        reset_token TEXT,
        reset_expires TEXT,
        created_at TEXT NOT NULL
    )
    """)

    # Migrasi aman jika database lama belum memiliki kolom tertentu
    existing_user_cols = [r[1] for r in cur.execute("PRAGMA table_info(users)").fetchall()]
    for col_name, col_def in [
        ("paket_nama", "TEXT NOT NULL DEFAULT 'Member Gratis'"),
        ("mode_waktu_cat", "TEXT NOT NULL DEFAULT 'Reguler (100 Menit SKD / 90 Menit SKB)'"),
        ("jenis_formasi", "TEXT NOT NULL DEFAULT 'Umum'"),
        ("reset_token", "TEXT"),
        ("reset_expires", "TEXT"),
    ]:
        if col_name not in existing_user_cols:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")

    # 2. Tabel Paket Try Out & Keanggotaan
    cur.execute("""
    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_paket TEXT UNIQUE NOT NULL,
        nama_paket TEXT NOT NULL,
        role_target TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL,
        jumlah_tryout INTEGER NOT NULL DEFAULT 1,
        jumlah_soal INTEGER NOT NULL DEFAULT 110,
        durasi_menit INTEGER NOT NULL DEFAULT 100,
        difficulty_level TEXT NOT NULL DEFAULT 'Basic / Standard (Dasar)',
        harga_rp INTEGER NOT NULL DEFAULT 0,
        status_paket TEXT NOT NULL DEFAULT 'Aktif',
        deskripsi TEXT
    )
    """)

    # 3. Tabel Bank Soal SKD & SKB
    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_ujian TEXT NOT NULL,
        kategori_subtes TEXT NOT NULL,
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
        pembahasan TEXT,
        status_soal TEXT NOT NULL DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    )
    """)

    # 4. Tabel Pengaturan Data Induk Sistem (Master Settings Terintegrasi)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS master_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        grup_induk TEXT NOT NULL,
        kode_item TEXT NOT NULL,
        label_item TEXT NOT NULL,
        nilai_konfigurasi TEXT,
        urutan INTEGER DEFAULT 1,
        status_aktif TEXT NOT NULL DEFAULT 'Aktif',
        UNIQUE(grup_induk, kode_item)
    )
    """)

    # 5. Tabel Berita & Pengumuman Resmi
    cur.execute("""
    CREATE TABLE IF NOT EXISTS news_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipe TEXT NOT NULL DEFAULT 'Pengumuman',
        judul TEXT NOT NULL,
        ringkasan TEXT NOT NULL,
        konten TEXT NOT NULL,
        penulis TEXT NOT NULL,
        status_publish TEXT NOT NULL DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    )
    """)

    # 6. Tabel Riwayat Sesi Ujian & Analisis Diagnostik CAT BKN
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_email TEXT NOT NULL,
        nama_peserta TEXT NOT NULL,
        judul_simulasi TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb INTEGER DEFAULT 0,
        skor_total INTEGER DEFAULT 0,
        status_kelulusan TEXT NOT NULL,
        analisis_json TEXT,
        created_at TEXT NOT NULL
    )
    """)

    # 7. Tabel Log Audit Aktivitas
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT,
        aksi TEXT,
        detail TEXT,
        created_at TEXT NOT NULL
    )
    """)

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ==========================================================================
    # SEEDER AKUN ADMIN UTAMA (WAJIB LANGSUNG TERDAFTAR & AKTIF OTOMATIS)
    # ==========================================================================
    admin_email = "idihermansyah677@gmail.com"
    admin_pass_hash = hash_password("Ped2nncdba*")
    cur.execute(
        """
        INSERT INTO users (
            nama_lengkap, email, no_wa, password_hash, role, paket_nama,
            mode_waktu_cat, jenis_formasi, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(email) DO UPDATE SET
            password_hash = excluded.password_hash,
            role = 'admin',
            status_akun = 'Aktif'
        """,
        (
            "Idi Hermansyah (Administrator Utama)",
            admin_email,
            "085290324023",
            admin_pass_hash,
            "admin",
            "Administrator & Operator Utama",
            "Reguler (100 Menit SKD / 90 Menit SKB)",
            "Umum",
            "Aktif",
            now_str,
        ),
    )

    # Akun Operator Pendamping
    cur.execute(
        """
        INSERT OR IGNORE INTO users (
            nama_lengkap, email, no_wa, password_hash, role, paket_nama,
            mode_waktu_cat, jenis_formasi, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            "Operator Bank Soal CPNS 2026",
            "operator@sahabatcpns.id",
            "085290324023",
            hash_password("Operator2026!"),
            "operator",
            "Operator Validator Soal",
            "Reguler (100 Menit SKD / 90 Menit SKB)",
            "Umum",
            "Aktif",
            now_str,
        ),
    )

    # ==========================================================================
    # SEEDER PAKET KEANGGOTAAN & SIMULASI (SESUAI SPESIFIKASI)
    # ==========================================================================
    default_packages = [
        (
            "PKG-FREE-SKD",
            "Member Gratis",
            "member_gratis",
            "SKD",
            1,
            110,
            100,
            "Basic / Standard (Dasar)",
            0,
            "Aktif",
            "1 Paket Simulasi Penuh SKD 110 Soal (30 TWK, 35 TIU, 45 TKP) durasi 100 menit tingkat Basic.",
        ),
        (
            "PKG-PREM-SKD",
            "Member Premium SKD",
            "member_premium_skd",
            "SKD",
            5,
            110,
            100,
            "Intermediate (Menengah)",
            99000,
            "Aktif",
            "5 Paket Try Out SKD 110 Soal durasi 100 menit tingkat Intermediate + Pembahasan & Analisis Mendalam.",
        ),
        (
            "PKG-PREM-SKB",
            "Member Premium SKB",
            "member_premium_skb",
            "SKB",
            5,
            100,
            90,
            "Intermediate (Menengah)",
            119000,
            "Aktif",
            "5 Paket Try Out SKB 100 Soal durasi 90 menit tingkat Intermediate sesuai rumpun jabatan.",
        ),
        (
            "PKG-GOLD-SKD",
            "Member Gold (SKD & SKB) — Jalur SKD",
            "member_gold",
            "SKD",
            10,
            110,
            100,
            "HOTS & FR (Tinggi / Field Report)",
            179000,
            "Aktif",
            "10 Paket Try Out SKD HOTS & FR (110 Soal • 100 Menit) + Mentoring Prioritas.",
        ),
        (
            "PKG-GOLD-SKB",
            "Member Gold (SKD & SKB) — Jalur SKB",
            "member_gold",
            "SKB",
            5,
            100,
            90,
            "HOTS & FR (Tinggi / Field Report)",
            179000,
            "Aktif",
            "5 Paket Try Out SKB HOTS & FR (100 Soal • 90 Menit) bundling Member Gold.",
        ),
        (
            "PKG-MINI-10",
            "Simulasi Kilat CAT BKN (10 Soal)",
            "public",
            "SKD",
            1,
            10,
            10,
            "Basic / Standard (Dasar)",
            0,
            "Aktif",
            "1 Try Out Simulasi Kilat 10 Soal SKD durasi 10 menit pada Dashboard Utama.",
        ),
    ]
    for pkg in default_packages:
        cur.execute(
            """
            INSERT OR IGNORE INTO packages (
                kode_paket, nama_paket, role_target, kategori_ujian, jumlah_tryout,
                jumlah_soal, durasi_menit, difficulty_level, harga_rp, status_paket, deskripsi
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            pkg,
        )

    # ==========================================================================
    # SEEDER DATA INDUK TERINTEGRASI (MASTER SETTINGS)
    # ==========================================================================
    default_master = [
        # 1. Pilih Paket Keanggotaan
        ("PAKET_KEANGGOTAAN", "member_gratis", "Member Gratis (110 Soal • 100 Menit • Basic)", "0", 1),
        ("PAKET_KEANGGOTAAN", "member_premium_skd", "Member Premium SKD (5 Try Out • 110 Soal • Intermediate)", "99000", 2),
        ("PAKET_KEANGGOTAAN", "member_premium_skb", "Member Premium SKB (5 Try Out • 100 Soal • Intermediate)", "119000", 3),
        ("PAKET_KEANGGOTAAN", "member_gold", "Member Gold (10 SKD + 5 SKB • HOTS & FR)", "179000", 4),
        # 2. Mode Waktu CAT (Diktum F.2 & G.3 KepmenPANRB 674/2026)
        ("MODE_WAKTU_CAT", "REGULER", "Reguler (100 Menit SKD / 90 Menit SKB)", "100|90", 1),
        ("MODE_WAKTU_CAT", "DISABILITAS_NETRA", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)", "130|120", 2),
        # 3. Jenis Penetapan Formasi (Diktum F.6.a.4 & G.6)
        ("JENIS_FORMASI", "UMUM", "Formasi Umum (PG: TWK 65, TIU 80, TKP 166)", "65|80|166|0", 1),
        ("JENIS_FORMASI", "CUMLAUDE", "Cumlaude / Lulusan Terbaik (PG: TWK 65, TIU 85, TKP 166)", "65|85|166|0", 2),
        ("JENIS_FORMASI", "DIASPORA", "Diaspora (PG: TWK 65, TIU 85, TKP 166)", "65|85|166|0", 3),
        ("JENIS_FORMASI", "DISABILITAS", "Penyandang Disabilitas (PG: TWK 60, TIU 60, TKP 166)", "60|60|166|0", 4),
        ("JENIS_FORMASI", "PAPUA", "Putra/Putri Papua (PG: TWK 60, TIU 60, TKP 166)", "60|60|166|0", 5),
        ("JENIS_FORMASI", "KDKMP_KNMP", "SDM KDKMP & KNMP (Afirmasi SKB +10% Maksimal SKB)", "65|80|166|10", 6),
    ]
    for m in default_master:
        cur.execute(
            """
            INSERT OR IGNORE INTO master_settings (
                grup_induk, kode_item, label_item, nilai_konfigurasi, urutan, status_aktif
            ) VALUES (?, ?, ?, ?, ?, 'Aktif')
            """,
            m,
        )

    # ==========================================================================
    # SEEDER BERITA & PENGUMUMAN RESMI
    # ==========================================================================
    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        news_items = [
            (
                "Regulasi Resmi",
                "Pembaruan Kisi-Kisi SKD & SKB Sesuai KepmenPANRB Nomor 674 Tahun 2026",
                "Materi TWK kini mencakup Bahasa Indonesia dan TIU menambahkan Penalaran Induktif secara eksplisit.",
                "Seluruh bank soal pada Sahabat Try Out CPNS 2026 telah disesuaikan dengan KepmenPANRB Nomor 674 Tahun 2026: 110 soal SKD (30 TWK, 35 TIU, 45 TKP) dalam 100 menit (130 menit disabilitas sensorik netra) serta SKB 80/100 soal dalam 90 menit (120 menit disabilitas sensorik netra).",
                "Administrator Utama",
                "Terbit",
                now_str,
            ),
            (
                "Info Aktivasi",
                "Prosedur Verifikasi Cepat Paket Member Premium SKD, SKB, dan Gold",
                "Konfirmasi pembayaran ke WA 085290324023 atau email idihermansyah677@gmail.com.",
                "Pembayaran paket Member Premium SKD, Member Premium SKB, dan Member Gold dilakukan melalui Rekening BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah. Akun akan segera diaktifkan oleh admin setelah bukti transfer dikonfirmasi.",
                "Idi Hermansyah",
                "Terbit",
                now_str,
            ),
        ]
        for n in news_items:
            cur.execute(
                """
                INSERT INTO news_announcements (tipe, judul, ringkasan, konten, penulis, status_publish, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                n,
            )

    # ==========================================================================
    # SEEDER BANK SOAL LENGKAP (110 SKD + 100 SKB) AGAR SIAP SIMULASI LANGSUNG
    # ==========================================================================
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        seed_questions = []

        # Contoh Soal Kurasi Tingkat Tinggi (TWK, TIU, TKP, SKB)
        curated = [
            (
                "SOAL-TWK-001", "SKD", "TWK", "Bahasa Indonesia", "Basic / Standard (Dasar)",
                "Cermati kalimat berikut: 'Digitalisasi pelayanan publik terus diakselerasi guna meminimalisir praktik maladministrasi.' Perbaikan kata tidak baku sesuai EYD V adalah...",
                "Mengubah 'diakselerasi' menjadi 'di akselerasi'",
                "Mengubah 'meminimalisir' menjadi 'meminimalkan'",
                "Mengubah 'maladministrasi' menjadi 'mal-administrasi'",
                "Mengubah 'praktik' menjadi 'praktek'",
                "Mengubah 'publik' menjadi 'public'",
                "B", 0, 5, 0, 0, 0,
                "Bentuk baku dalam KBBI adalah 'meminimalkan' (bukan meminimalisir) dan 'praktik'."
            ),
            (
                "SOAL-TWK-002", "SKD", "TWK", "Empat Konsensus Kebangsaan", "Intermediate (Menengah)",
                "Lembaga negara yang berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD NRI Tahun 1945 adalah...",
                "Mahkamah Agung",
                "Mahkamah Konstitusi",
                "Komisi Yudisial",
                "Majelis Permusyawaratan Rakyat",
                "Dewan Perwakilan Rakyat",
                "B", 0, 5, 0, 0, 0,
                "Sesuai Pasal 24C ayat (1) UUD NRI Tahun 1945, Mahkamah Konstitusi berwenang memutus sengketa kewenangan lembaga negara."
            ),
            (
                "SOAL-TWK-003", "SKD", "TWK", "Integritas & Bela Negara", "HOTS & FR (Tinggi / Field Report)",
                "Seorang pejabat pengadaan menemukan bahwa rekanan pemenang tender adalah kerabat dekat pimpinannya dan dokumen penawarannya tidak memenuhi spesifikasi teknis. Sikap berintegritas tinggi adalah...",
                "Meloloskan rekanan tersebut atas dasar loyalitas kepada pimpinan",
                "Menggugurkan penawaran rekanan secara objektif sesuai aturan pengadaan dan mendokumentasikan berita acara evaluasi",
                "Meminta rekanan memperbaiki dokumen secara diam-diam setelah batas waktu",
                "Menyerahkan keputusan sepenuhnya kepada pimpinan tanpa catatan evaluasi",
                "Menunda pengumuman pemenang hingga pimpinan mutasi",
                "B", 0, 5, 0, 0, 0,
                "Integritas menuntut keselarasan prinsip kejujuran, objektivitas, dan kepatuhan peraturan perundang-undangan."
            ),
            (
                "SOAL-TIU-001", "SKD", "TIU", "Verbal - Silogisme", "Basic / Standard (Dasar)",
                "Semua ASN wajib menjunjung tinggi netralitas. Sebagian peserta rapat adalah ASN. Simpulan yang paling tepat adalah...",
                "Semua peserta rapat wajib menjunjung tinggi netralitas",
                "Sebagian peserta rapat wajib menjunjung tinggi netralitas",
                "Semua yang menjunjung netralitas adalah peserta rapat",
                "Tidak ada peserta rapat yang merupakan ASN",
                "Sebagian ASN tidak wajib netral",
                "B", 0, 5, 0, 0, 0,
                "Dari premis universal positif (Semua A adalah B) dan partikular positif (Sebagian C adalah A), ditarik simpulan Sebagian C adalah B."
            ),
            (
                "SOAL-TIU-002", "SKD", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR (Tinggi / Field Report)",
                "Evaluasi empat triwulan menunjukkan setiap waktu tunggu antrean digital dipangkas di bawah 10 menit, indeks kepuasan masyarakat naik rata-rata 14% dan pengaduan turun 35%. Generalisasi induktif paling berpeluang benar adalah...",
                "Seluruh keluhan masyarakat hanya disebabkan antrean loket fisik",
                "Efisiensi waktu tunggu layanan digital berkorelasi kuat dengan peningkatan kepuasan publik",
                "Loket fisik harus ditutup total di seluruh instansi",
                "Kepuasan publik pasti mencapai 100% tanpa antrean",
                "Pengaduan hanya muncul pada layanan non-digital",
                "B", 0, 5, 0, 0, 0,
                "Penalaran induktif merumuskan generalisasi berbasis tren data tanpa klaim mutlak ('pasti'/'seluruh') di luar data."
            ),
            (
                "SOAL-TKP-001", "SKD", "TKP", "Anti Radikalisme", "HOTS & FR (Tinggi / Field Report)",
                "Rekan kerja membagikan tautan berisi ajakan menolak dasar negara dan mendiskreditkan kelompok tertentu di grup kerja. Sikap Anda adalah...",
                "Mengingatkan secara santun dan objektif bahwa ruang kerja harus netral serta melaporkan konten bermuatan radikalisme kepada pimpinan unit",
                "Mendiamkan saja agar suasana grup tetap tenang",
                "Keluar dari grup kerja tanpa memberi penjelasan",
                "Menegur dengan kata-kata kasar di depan umum",
                "Ikut menyebarkan untuk mengetahui reaksi rekan lain",
                "A", 5, 3, 4, 2, 1,
                "Opsi A memperoleh skor maksimal 5 karena tegas menolak radikalisme, menjaga etika komunikasi, dan menempuh jalur pelaporan resmi."
            ),
            (
                "SOAL-SKB-001", "SKB", "SKB_UMUM", "Manajemen ASN & Tata Kelola", "Intermediate (Menengah)",
                "Dalam manajemen Talenta ASN berbasis sistem merit, penempatan jabatan fungsional didasarkan pada...",
                "Senioritas masa kerja semata",
                "Kualifikasi, kompetensi, dan kinerja secara adil dan wajar tanpa diskriminasi",
                "Kedekatan geografis dengan pusat pemerintahan",
                "Rekomendasi non-struktural",
                "Urutan nomor induk pegawai",
                "B", 0, 5, 0, 0, 0,
                "Sistem merit menekankan kualifikasi, kompetensi, dan kinerja secara objektif dan non-diskriminatif."
            ),
        ]
        for q in curated:
            seed_questions.append((*q, now_str))

        # Generate pelengkap agar tersedia minimal 35 TWK, 40 TIU, 50 TKP, dan 105 SKB
        twk_topics = ["Nasionalisme", "Integritas", "Bela Negara", "Empat Konsensus Kebangsaan", "Bahasa Indonesia"]
        tiu_topics = [
            "Verbal - Silogisme", "Verbal - Penalaran Induktif", "Verbal - Analitis",
            "Numerik - Berhitung", "Numerik - Deret Angka", "Numerik - Perbandingan Kuantitatif",
            "Numerik - Soal Cerita", "Figural - Serial", "Figural - Analogi", "Figural - Penalaran Matriks"
        ]
        tkp_topics = [
            "Pelayanan Publik", "Jejaring Kerja", "Sosial Budaya",
            "Adaptasi TIK", "Profesionalisme", "Anti Radikalisme"
        ]
        diff_cycle = [
            "Basic / Standard (Dasar)",
            "Intermediate (Menengah)",
            "HOTS & FR (Tinggi / Field Report)"
        ]

        for i in range(2, 36):
            topic = twk_topics[i % len(twk_topics)]
            diff = diff_cycle[i % 3]
            seed_questions.append((
                f"SOAL-TWK-{i:03d}", "SKD", "TWK", topic, diff,
                f"[TWK #{i} • {topic}] Implementasi nilai {topic} dalam penyelenggaraan pelayanan publik ASN sesuai KepmenPANRB 674/2026 ditunjukkan oleh tindakan...",
                f"Mengutamakan kepentingan golongan di atas kepentingan negara pada aspek {topic}",
                f"Melaksanakan tugas secara konsisten, akuntabel, dan menjunjung nilai {topic} sesuai konstitusi",
                f"Menunda pelaksanaan kebijakan publik apabila belum menguntungkan pribadi",
                f"Mengabaikan keragaman budaya masyarakat dalam pelayanan",
                f"Menggunakan kewenangan jabatan untuk kepentingan kelompok tertentu",
                "B", 0, 5, 0, 0, 0,
                f"Pembahasan TWK #{i}: Nilai {topic} mewajibkan ASN menempatkan kepentingan bangsa dan aturan hukum di atas kepentingan pribadi.",
                now_str
            ))

        for i in range(2, 41):
            topic = tiu_topics[i % len(tiu_topics)]
            diff = diff_cycle[i % 3]
            a_val = i * 3 + 4
            b_val = a_val + 7
            c_val = b_val + 9
            d_val = c_val + 11
            ans_val = d_val + 13
            seed_questions.append((
                f"SOAL-TIU-{i:03d}", "SKD", "TIU", topic, diff,
                f"[TIU #{i} • {topic}] Perhatikan pola hubungan kuantitatif & logika berikut: {a_val}, {b_val}, {c_val}, {d_val}, ... Nilai yang paling tepat melengkapi pola tersebut adalah...",
                f"{ans_val - 2}",
                f"{ans_val - 1}",
                f"{ans_val}",
                f"{ans_val + 2}",
                f"{ans_val + 4}",
                "C", 0, 0, 5, 0, 0,
                f"Pembahasan TIU #{i}: Selisih antar suku bertambah +2 secara bertingkat (+7, +9, +11, +13), sehingga suku berikutnya adalah {ans_val}.",
                now_str
            ))

        for i in range(2, 51):
            topic = tkp_topics[i % len(tkp_topics)]
            diff = diff_cycle[i % 3]
            seed_questions.append((
                f"SOAL-TKP-{i:03d}", "SKD", "TKP", topic, diff,
                f"[TKP #{i} • {topic}] Ketika menghadapi lonjakan permohonan layanan masyarakat menjelang batas akhir pelaporan unit kerja, langkah paling solutif yang Anda ambil adalah...",
                "Menyusun skala prioritas, memanfaatkan sistem digital unit kerja secara kolaboratif, dan tetap melayani masyarakat dengan ramah hingga tuntas",
                "Bekerja sama dengan rekan satu tim untuk membagi antrean sesuai standar operasional",
                "Tetap melayani masyarakat sesuai jam kerja dan mengarahkan sisanya ke hari berikutnya",
                "Menyelesaikan pekerjaan pribadi terlebih dahulu sebelum membantu tim pelayanan",
                "Mengeluhkan beban kerja kepada pemohon layanan yang sedang mengantre",
                "A", 5, 4, 3, 2, 1,
                f"Pembahasan TKP #{i} ({topic}): Opsi A meraih skor 5 karena menunjukkan inisiatif proaktif, kolaborasi, dan orientasi pelayanan prima.",
                now_str
            ))

        for i in range(2, 106):
            diff = diff_cycle[i % 3]
            sub = "Kompetensi Teknis Jabatan Fungsional" if i % 2 == 0 else "Analisis Kebijakan & Regulasi Bidang"
            seed_questions.append((
                f"SOAL-SKB-{i:03d}", "SKB", "SKB_UMUM", sub, diff,
                f"[SKB #{i} • {sub}] Dalam penyusunan standar operasional dan evaluasi kinerja jabatan fungsional sesuai ketentuan pembina JF, prinsip utama yang harus dipenuhi adalah...",
                "Subjektivitas penilaian atasan langsung tanpa indikator terukur",
                "Kesesuaian indikator kinerja terukur, akuntabilitas output, dan kepatuhan standar kompetensi jabatan",
                "Pengabaian dokumentasi hasil kerja teknis lapangan",
                "Penyamaan seluruh beban kerja tanpa mempertimbangkan jenjang jabatan",
                "Penundaan pelaporan capaian kinerja hingga akhir tahun anggaran",
                "B", 0, 5, 0, 0, 0,
                f"Pembahasan SKB #{i}: Evaluasi SKB mengukur kesesuaian kompetensi teknis dengan indikator kinerja jabatan yang terukur.",
                now_str
            ))

        cur.executemany(
            """
            INSERT OR IGNORE INTO questions (
                kode_soal, jenis_ujian, kategori_subtes, sub_materi, difficulty_level,
                pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, status_soal, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', ?)
            """,
            seed_questions,
        )

    conn.commit()
    conn.close()
    return True


def init_db():
    """
    Fungsi inisialisasi otomatis database SQLite.
    Menjamin akun admin awal (idihermansyah677@gmail.com / Ped2nncdba*)
    langsung terdaftar dan siap login kapan pun aplikasi dijalankan.
    """
    return init_and_migrate_db()


def _bootstrap_db_on_import():
    """Menjalankan init_db() secara otomatis saat modul diimpor."""
    try:
        init_db()
    except Exception:
        pass


# ==============================================================================
# OPERASI AUTENTIKASI, REGISTRASI & LUPA PASSWORD EMAIL OTP
# ==============================================================================
def authenticate_user(email: str, password: str):
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE LOWER(email) = ?",
        (email.strip().lower(),)
    ).fetchone()
    conn.close()

    if not row:
        return False, "Email tidak terdaftar dalam sistem.", None
    if row["password_hash"] != hash_password(password):
        return False, "Kata sandi yang Anda masukkan salah.", None
    if row["status_akun"] != "Aktif":
        return False, (
            f"Akun Anda berstatus '{row['status_akun']}'. Khusus paket berbayar menunggu verifikasi admin "
            "idihermansyah677@gmail.com / WA 085290324023 setelah transfer ke BRI 5733 0102 0163 535 An. Idi Hermansyah "
            "atau BSI 1171168879 An. Idi Hermansyah."
        ), None

    log_activity(row["email"], "LOGIN", f"Login berhasil sebagai {row['role']}")
    return True, "Login berhasil!", dict(row)


def register_new_member(nama: str, email: str, no_wa: str, password: str, paket_label: str, mode_waktu: str, jenis_formasi: str):
    init_db()
    email_clean = email.strip().lower()
    if not nama.strip() or not email_clean or len(password) < 6:
        return False, "Nama lengkap, email aktif, dan kata sandi (minimal 6 karakter) wajib diisi."

    # Tentukan role & status awal berdasarkan paket pilihan
    if "Gold" in paket_label:
        role = "member_gold"
        status_akun = "Menunggu Verifikasi Admin"
    elif "Premium SKB" in paket_label:
        role = "member_premium_skb"
        status_akun = "Menunggu Verifikasi Admin"
    elif "Premium SKD" in paket_label:
        role = "member_premium_skd"
        status_akun = "Menunggu Verifikasi Admin"
    else:
        role = "member_gratis"
        status_akun = "Aktif"

    conn = get_connection()
    cek = conn.execute("SELECT id FROM users WHERE LOWER(email) = ?", (email_clean,)).fetchone()
    if cek:
        conn.close()
        return False, "Alamat email tersebut sudah terdaftar. Silakan masuk atau gunakan fitur Lupa Password."

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        """
        INSERT INTO users (
            nama_lengkap, email, no_wa, password_hash, role, paket_nama,
            mode_waktu_cat, jenis_formasi, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            nama.strip(),
            email_clean,
            no_wa.strip(),
            hash_password(password),
            role,
            paket_label,
            mode_waktu,
            jenis_formasi,
            status_akun,
            now_str,
        ),
    )
    conn.commit()
    conn.close()
    log_activity(email_clean, "REGISTER", f"Registrasi paket {paket_label} ({status_akun})")

    if status_akun == "Aktif":
        return True, "Registrasi Member Gratis berhasil! Akun Anda langsung aktif dan siap digunakan."
    return True, (
        f"Registrasi paket '{paket_label}' berhasil dicatat! Status akun Anda saat ini: "
        "Menunggu Verifikasi Admin (idihermansyah677@gmail.com / WA 085290324023). "
        "Silakan selesaikan pembayaran melalui Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah "
        "atau BSI 1171168879 An. Idi Hermansyah."
    )


def request_password_reset_email(email: str):
    """
    Membuat kode OTP 6 digit berbatas waktu 15 menit dan mengirimkannya ke email user
    melalui gateway SMTP SSL (465) / STARTTLS (587) menggunakan kredensial st.secrets / env.
    """
    init_db()
    email_clean = email.strip().lower()
    if not email_clean:
        return False, "Masukkan alamat email terdaftar Anda.", None

    conn = get_connection()
    row = conn.execute("SELECT id, nama_lengkap, email FROM users WHERE LOWER(email) = ?", (email_clean,)).fetchone()
    if not row:
        conn.close()
        return False, "Alamat email tidak ditemukan dalam database sistem.", None

    otp_code = f"{random.randint(100000, 999999)}"
    expires_at = (datetime.now() + timedelta(minutes=15)).strftime("%Y-%m-%d %H:%M:%S")

    conn.execute(
        "UPDATE users SET reset_token = ?, reset_expires = ? WHERE LOWER(email) = ?",
        (otp_code, expires_at, email_clean)
    )
    conn.commit()
    conn.close()

    secret_sender = ""
    secret_pass = ""
    try:
        import streamlit as _st
        if "SMTP_EMAIL_SENDER" in _st.secrets:
            secret_sender = str(_st.secrets["SMTP_EMAIL_SENDER"])
        if "SMTP_APP_PASSWORD" in _st.secrets:
            secret_pass = str(_st.secrets["SMTP_APP_PASSWORD"])
    except Exception:
        pass

    sender_addr = secret_sender.strip() or os.environ.get("SMTP_EMAIL_SENDER", "idihermansyah677@gmail.com")
    sender_pass = (secret_pass.strip() or os.environ.get("SMTP_APP_PASSWORD", "")).replace(" ", "")

    if sender_pass:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"[Sahabat CPNS 2026] Kode Reset Kata Sandi: {otp_code}"
        msg["From"] = f"Sahabat Try Out CPNS 2026 <{sender_addr}>"
        msg["To"] = email_clean

        html_body = f"""
        <div style="font-family:Arial,sans-serif;max-width:520px;margin:auto;border:1px solid #E2E8F0;border-radius:14px;overflow:hidden;">
            <div style="background:#0A192F;color:#FFFFFF;padding:18px 22px;">
                <h2 style="margin:0;font-size:18px;">Sahabat Try Out CPNS 2026</h2>
                <p style="margin:4px 0 0 0;font-size:12px;color:#FBBF24;">Permintaan Reset Kata Sandi Akun</p>
            </div>
            <div style="padding:20px 22px;color:#0F172A;font-size:14px;line-height:1.6;">
                <p>Halo <strong>{row['nama_lengkap']}</strong>,</p>
                <p>Kami menerima permintaan pengaturan ulang kata sandi untuk akun <strong>{email_clean}</strong>. Gunakan kode verifikasi (OTP) berikut:</p>
                <div style="background:#EEF2FF;border:1px dashed #4F46E5;border-radius:10px;padding:14px;text-align:center;margin:16px 0;">
                    <span style="font-size:26px;font-weight:800;letter-spacing:6px;color:#4F46E5;">{otp_code}</span>
                </div>
                <p style="font-size:12px;color:#64748B;">Kode ini berlaku selama <strong>15 menit</strong> (hingga {expires_at}).</p>
            </div>
        </div>
        """
        msg.attach(MIMEText(html_body, "html"))

        sent_ok = False
        last_err = ""
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
                server.login(sender_addr, sender_pass)
                server.sendmail(sender_addr, email_clean, msg.as_string())
                sent_ok = True
        except Exception as e_ssl:
            last_err = str(e_ssl)
            try:
                with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
                    server.ehlo()
                    server.starttls()
                    server.ehlo()
                    server.login(sender_addr, sender_pass)
                    server.sendmail(sender_addr, email_clean, msg.as_string())
                    sent_ok = True
            except Exception as e_tls:
                last_err = f"SSL: {e_ssl} | TLS: {e_tls}"

        if sent_ok:
            log_activity(email_clean, "FORGOT_PASSWORD_EMAIL", "Kode OTP reset password terkirim ke email user")
            return True, f"Kode verifikasi (OTP) reset kata sandi telah berhasil dikirim ke email {email_clean}. Silakan cek Inbox atau folder Spam.", None
        else:
            log_activity(email_clean, "FORGOT_PASSWORD_FALLBACK", f"SMTP gagal ({last_err})")
            return True, f"Kode verifikasi reset kata sandi untuk {email_clean} telah diterbitkan (berlaku 15 menit hingga {expires_at}).", otp_code
    else:
        log_activity(email_clean, "FORGOT_PASSWORD_OTP", "Kode OTP reset password diterbitkan otomatis")
        return True, (
            f"Kode verifikasi reset kata sandi untuk {email_clean} telah diterbitkan (berlaku 15 menit hingga {expires_at}). "
            "Masukkan kode OTP di bawah untuk membuat kata sandi baru."
        ), otp_code


def verify_and_reset_password(email: str, otp_input: str, new_password: str):
    email_clean = email.strip().lower()
    if len(new_password) < 6:
        return False, "Kata sandi baru minimal harus 6 karakter."

    conn = get_connection()
    row = conn.execute(
        "SELECT reset_token, reset_expires FROM users WHERE LOWER(email) = ?",
        (email_clean,)
    ).fetchone()

    if not row or not row["reset_token"]:
        conn.close()
        return False, "Belum ada permintaan kode OTP untuk email tersebut."

    if row["reset_token"].strip() != otp_input.strip():
        conn.close()
        return False, "Kode verifikasi OTP tidak sesuai."

    if datetime.now().strftime("%Y-%m-%d %H:%M:%S") > str(row["reset_expires"]):
        conn.close()
        return False, "Kode verifikasi OTP telah kedaluwarsa (>15 menit). Silakan kirim ulang kode baru."

    conn.execute(
        "UPDATE users SET password_hash = ?, reset_token = NULL, reset_expires = NULL WHERE LOWER(email) = ?",
        (hash_password(new_password), email_clean)
    )
    conn.commit()
    conn.close()
    log_activity(email_clean, "PASSWORD_RESET_SUCCESS", "Kata sandi berhasil diperbarui")
    return True, "Kata sandi berhasil diperbarui! Silakan masuk menggunakan kata sandi baru Anda."


# ==============================================================================
# HELPER QUERY DATA INDUK, SOAL, PAKET, MEMBER & LOG
# ==============================================================================
def get_master_items(grup_induk: str):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM master_settings WHERE grup_induk = ? AND status_aktif = 'Aktif' ORDER BY urutan ASC, id ASC",
        (grup_induk,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_questions_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM questions ORDER BY id DESC", conn)
    conn.close()
    return df


def get_users_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn)
    conn.close()
    return df


def get_packages_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM packages ORDER BY id ASC", conn)
    conn.close()
    return df


def get_news_df() -> pd.DataFrame:
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM news_announcements ORDER BY id DESC", conn)
    conn.close()
    return df


def log_activity(actor_email: str, aksi: str, detail: str):
    try:
        conn = get_connection()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO audit_logs (actor_email, aksi, detail, created_at) VALUES (?, ?, ?, ?)",
            (actor_email, aksi, detail, now)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


_bootstrap_db_on_import()
