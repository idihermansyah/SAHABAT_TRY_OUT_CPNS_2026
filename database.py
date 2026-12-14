"""
MODUL DATABASE SQLITE WAL PERSISTEN, AUTO-MIGRASI AMAN & PENGACAK SOAL CAT BKN
Menjamin seluruh data (User, Paket, Admin/Operator, Bank Soal, Data Induk, Berita, Sesi Ujian) tersimpan permanen.
"""
import os
import sqlite3
import hashlib
import random
from datetime import datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(APP_DIR, "data_persistent")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "sahabat_cpns_2026.db")


def hash_password(raw_password: str) -> str:
    """Menghasilkan hash SHA-256 tergaram (salted) untuk keamanan kata sandi."""
    salt = "SAHABAT_CPNS_2026_SALT"
    return hashlib.sha256(f"{salt}:{raw_password}".encode("utf-8")).hexdigest()


def get_connection():
    """Membuka koneksi SQLite mode WAL dengan proteksi concurrency dan foreign keys."""
    conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_database():
    """Inisialisasi skema 8 tabel inti, auto-migrasi aman, dan seeding data awal."""
    conn = get_connection()
    cur = conn.cursor()

    # 1. Tabel Users (Tanpa kolom input NIK KTP di registrasi demi kenyamanan peserta)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Kementerian / Pemerintah Daerah',
        role_tier TEXT NOT NULL DEFAULT 'Member Gratis',
        mode_disabilitas TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER NOT NULL DEFAULT 0,
        skor_skd_2024 INTEGER NOT NULL DEFAULT 0,
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        last_login TEXT DEFAULT NULL,
        draft_cat_json TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 2. Tabel Packages (Paket Try Out & Kuota)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_paket TEXT UNIQUE NOT NULL,
        nama_paket TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL,
        akses_tier TEXT NOT NULL,
        jumlah_tryout INTEGER NOT NULL DEFAULT 1,
        jumlah_soal INTEGER NOT NULL DEFAULT 110,
        durasi_menit INTEGER NOT NULL DEFAULT 100,
        harga_rp INTEGER NOT NULL DEFAULT 0,
        deskripsi_singkat TEXT DEFAULT '',
        status_paket TEXT NOT NULL DEFAULT 'Aktif',
        created_at TEXT NOT NULL
    )
    """)

    # 3. Tabel Questions (Bank Soal TWK, TIU, TKP, SKB)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_tes TEXT NOT NULL,
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL DEFAULT 'Basic / Standard',
        pertanyaan TEXT NOT NULL,
        opsi_a TEXT NOT NULL,
        opsi_b TEXT NOT NULL,
        opsi_c TEXT NOT NULL,
        opsi_d TEXT NOT NULL,
        opsi_e TEXT NOT NULL,
        bobot_a INTEGER NOT NULL DEFAULT 0,
        bobot_b INTEGER NOT NULL DEFAULT 0,
        bobot_c INTEGER NOT NULL DEFAULT 0,
        bobot_d INTEGER NOT NULL DEFAULT 0,
        bobot_e INTEGER NOT NULL DEFAULT 0,
        pembahasan TEXT DEFAULT '',
        status_soal TEXT NOT NULL DEFAULT 'Terbit',
        created_by TEXT DEFAULT 'system',
        created_at TEXT NOT NULL
    )
    """)

    # 4. Tabel Master Settings (Pengaturan Data Induk Terintegrasi ke Semua Sistem)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS master_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kategori_induk TEXT NOT NULL,
        kode_item TEXT UNIQUE NOT NULL,
        nama_item TEXT NOT NULL,
        nilai_numerik INTEGER NOT NULL DEFAULT 0,
        keterangan TEXT DEFAULT '',
        status_aktif TEXT NOT NULL DEFAULT 'Aktif',
        created_at TEXT NOT NULL
    )
    """)

    # 5. Tabel News & Announcements
    cur.execute("""
    CREATE TABLE IF NOT EXISTS news_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jenis_konten TEXT NOT NULL,
        judul TEXT NOT NULL,
        ringkasan TEXT NOT NULL,
        isi_lengkap TEXT NOT NULL,
        prioritas TEXT NOT NULL DEFAULT 'Normal',
        penulis_email TEXT NOT NULL,
        status_tayang TEXT NOT NULL DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    )
    """)

    # 6. Tabel Exam Sessions (Riwayat Hasil Ujian CAT)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_nik TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb_murni REAL DEFAULT 0,
        skor_skb_akhir REAL DEFAULT 0,
        status_pg TEXT DEFAULT 'MENUNGGU',
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    )
    """)

    # 7. Tabel Exam Session Answers (Log Jawaban & Kecepatan Detik per Butir)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_session_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        kode_soal TEXT NOT NULL,
        jawaban_user TEXT NOT NULL,
        skor_diperoleh INTEGER NOT NULL DEFAULT 0,
        durasi_detik INTEGER NOT NULL DEFAULT 0
    )
    """)

    # 8. Tabel Audit Logs (Jejak Audit Aktivitas Sistem)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # Auto-migrasi aman jika database berasal dari versi sebelumnya
    cur.execute("PRAGMA table_info(packages)")
    pkg_cols = [r[1] for r in cur.fetchall()]
    if "jumlah_tryout" not in pkg_cols:
        cur.execute("ALTER TABLE packages ADD COLUMN jumlah_tryout INTEGER NOT NULL DEFAULT 1")

    cur.execute("PRAGMA table_info(exam_sessions)")
    sess_cols = [r[1] for r in cur.fetchall()]
    for col_name, col_ddl in [
        ("user_nik", "TEXT NOT NULL DEFAULT 'GUEST'"),
        ("jenis_ujian", "TEXT NOT NULL DEFAULT 'SKD'"),
        ("skor_twk", "INTEGER DEFAULT 0"),
        ("skor_tiu", "INTEGER DEFAULT 0"),
        ("skor_tkp", "INTEGER DEFAULT 0"),
        ("skor_skb_murni", "REAL DEFAULT 0"),
        ("skor_skb_akhir", "REAL DEFAULT 0"),
        ("status_pg", "TEXT DEFAULT 'TERSIMPAN'"),
        ("rekomendasi_ringkas", "TEXT DEFAULT ''"),
        ("waktu_selesai", "TEXT NOT NULL DEFAULT ''"),
    ]:
        if col_name not in sess_cols:
            cur.execute(f"ALTER TABLE exam_sessions ADD COLUMN {col_name} {col_ddl}")

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Seed Admin Utama: idihermansyah677@gmail.com / Ped2nncdba*
    cur.execute("SELECT id FROM users WHERE email = ?", ("idihermansyah677@gmail.com",))
    if not cur.fetchone():
        cur.execute("""
        INSERT INTO users (
            nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
            role_tier, mode_disabilitas, jenis_formasi, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (
            "ADM-2026-0001",
            "Idi Hermansyah (Admin Utama)",
            "idihermansyah677@gmail.com",
            hash_password("Ped2nncdba*"),
            "085290324023",
            "Administrator Pusat Sahabat CPNS",
            "Admin Utama",
            "Reguler (100m SKD / 90m SKB)",
            "Umum",
            now
        ))

    # Seed Data Induk Sistem (Terintegrasi ke Registrasi, Manajemen Member, Paket & CAT)
    default_master = [
        ("PAKET_KEANGGOTAAN", "TIER-GRATIS", "Member Gratis", 1, "1x Try Out SKD Basic / Standard (110 Soal • 100 Menit)", "Aktif"),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKD", "Member Premium SKD", 5, "5x Try Out SKD Intermediate (110 Soal • 100 Menit)", "Aktif"),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKB", "Member Premium SKB", 5, "5x Try Out SKB Intermediate (100 Soal • 90 Menit)", "Aktif"),
        ("PAKET_KEANGGOTAAN", "TIER-GOLD-VIP", "Member Gold (SKD & SKB)", 15, "10x SKD HOTS & FR + 5x SKB HOTS & FR", "Aktif"),
        ("MODE_WAKTU_CAT", "WAKTU-REGULER", "Reguler (100m SKD / 90m SKB)", 100, "Diktum F.2.a & G.3.a KepmenPANRB 674/2026", "Aktif"),
        ("MODE_WAKTU_CAT", "WAKTU-DISABILITAS", "Disabilitas Netra (130m SKD / 120m SKB)", 130, "Diktum F.2.b & G.3.b Pelamar Disabilitas Sensorik Netra", "Aktif"),
        ("JENIS_FORMASI", "FORMASI-UMUM", "Umum", 0, "Penetapan Kebutuhan Umum CPNS TA 2026", "Aktif"),
        ("JENIS_FORMASI", "FORMASI-KDKMP-KNMP", "KDKMP / KNMP", 10, "Afirmasi +10% Nilai Maksimal SKB (Diktum G.6 KepmenPANRB 674/2026)", "Aktif"),
    ]
    for kat, kode, nama, val, ket, st_akt in default_master:
        cur.execute("""
        INSERT OR IGNORE INTO master_settings (kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (kat, kode, nama, val, ket, st_akt, now))

    # Seed Paket Try Out Default
    default_packages = [
        ("PKT-GRATIS-01", "Paket Simulasi Gratis SKD Dasar", "SKD", "Member Gratis", 1, 110, 100, 0, "1x Try Out SKD 110 soal (100 menit) tingkat Basic / Standard + Simulasi Kilat 10 soal.", "Aktif"),
        ("PKT-SKD-INT", "Paket Premium SKD (5 Try Out)", "SKD", "Member Premium SKD", 5, 110, 100, 99000, "5x Try Out SKD 110 soal (100 menit) tingkat Intermediate + Analisis Diagnostik Lengkap.", "Aktif"),
        ("PKT-SKB-INT", "Paket Premium SKB Formasi (5 Try Out)", "SKB_100", "Member Premium SKB", 5, 100, 90, 119000, "5x Try Out SKB 100 soal (90 menit) tingkat Intermediate + Evaluasi Formasi.", "Aktif"),
        ("PKT-GOLD-VIP", "Paket Gold VIP (10 SKD + 5 SKB HOTS & FR)", "BUNDLING_GOLD", "Member Gold (SKD & SKB)", 15, 110, 100, 179000, "10x Try Out SKD (110 soal) + 5x Try Out SKB (100 soal) tingkat HOTS & FR + Pembahasan Lengkap.", "Aktif"),
    ]
    for pk in default_packages:
        cur.execute("""
        INSERT OR IGNORE INTO packages (
            kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout,
            jumlah_soal, durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (*pk, now))

    # Seed Berita & Pengumuman Awal
    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        cur.execute("""
        INSERT INTO news_announcements (jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'Terbit', ?)
        """, (
            "Pengumuman",
            "Standar Resmi Simulasi CAT CPNS TA 2026 (KepmenPANRB No. 674/2026)",
            "Seluruh paket Try Out SKD (110 soal / 100 menit) dan SKB (80/100 soal / 90 menit) telah disesuaikan dengan KepmenPANRB No. 674 Tahun 2026.",
            "Materi SKD kini mencakup TWK Bahasa Indonesia dan TIU Penalaran Induktif dengan ambang batas TWK 65, TIU 80, dan TKP 166. Untuk aktivasi paket berbayar, lakukan transfer ke BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah dan konfirmasi ke WA 085290324023.",
            "Penting",
            "idihermansyah677@gmail.com",
            now
        ))

    # Seed Bank Soal Awal Representatif (TWK, TIU, TKP, SKB sesuai KepmenPANRB 674/2026)
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        sample_bank = [
            ("TWK-2026-001", "TWK", "Bahasa Indonesia", "Basic / Standard",
             "Perbaikan penulisan kata tidak baku pada kalimat 'Pemerintah terus meminimalisir praktik maladministrasi di unit layanan publik' sesuai EYD V adalah...",
             "Mengubah meminimalisir menjadi meminimalkan", "Mengubah praktik menjadi praktek", "Mengubah maladministrasi menjadi mal-administrasi",
             "Mengubah unit menjadi yunit", "Mengubah publik menjadi pubik", 5, 0, 0, 0, 0,
             "Bentuk baku sesuai KBBI dan EYD V adalah 'meminimalkan', bukan 'meminimalisir'."),
            ("TWK-2026-002", "TWK", "Empat Konsensus Kebangsaan", "Intermediate",
             "Lembaga negara yang berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD NRI Tahun 1945 adalah...",
             "Mahkamah Agung", "Mahkamah Konstitusi", "Komisi Yudisial", "Majelis Permusyawaratan Rakyat", "Dewan Perwakilan Daerah",
             0, 5, 0, 0, 0,
             "Pasal 24C ayat (1) UUD NRI Tahun 1945 menegaskan kewenangan Mahkamah Konstitusi memutus sengketa kewenangan antarlembaga negara."),
            ("TWK-2026-003", "TWK", "Integritas", "HOTS & FR",
             "Seorang pejabat pembuat komitmen menolak gratifikasi berupa fasilitas perjalanan dinas dari rekanan penyedia barang meskipun paket pengadaan telah selesai diaudit. Sikap tersebut mencerminkan dimensi integritas...",
             "Kepatuhan administratif semata", "Keteguhan moral dan kemandirian dari konflik kepentingan", "Kehati-hatian prosedural",
             "Loyalitas terhadap atasan langsung", "Efisiensi anggaran negara", 0, 5, 0, 0, 0,
             "Integritas sejati tetap dijaga baik saat diawasi maupun setelah proses pengawasan selesai guna mencegah konflik kepentingan."),
            ("TWK-2026-004", "TWK", "Nasionalisme", "Basic / Standard",
             "Pengutamaan penggunaan produk dalam negeri dalam pengadaan barang dan jasa pemerintah merupakan wujud nyata pengamalan nilai...",
             "Nasionalisme ekonomi untuk kemandirian bangsa", "Eksklusivisme daerah tertentu", "Sentralisasi kewenangan anggaran",
             "Liberalisasi perdagangan bebas", "Formalitas administratif pengadaan", 5, 0, 0, 0, 0,
             "Cinta tanah air dan penguatan kemandirian ekonomi nasional merupakan inti nilai nasionalisme ASN."),
            ("TWK-2026-005", "TWK", "Bela Negara", "Intermediate",
             "Kesadaran bela negara bagi ASN di era transformasi digital terutama diwujudkan melalui...",
             "Menjaga keamanan informasi negara serta menangkal disinformasi yang mengancam keutuhan NKRI",
             "Membagikan seluruh dokumen rapat internal ke media sosial demi transparansi",
             "Menolak seluruh teknologi asing tanpa evaluasi",
             "Menyerahkan keamanan data sepenuhnya kepada pihak ketiga",
             "Mengabaikan literasi keamanan siber", 5, 0, 0, 0, 0,
             "Kemampuan awal bela negara sesuai profesi ASN mencakup perlindungan informasi negara dan ketahanan siber."),
            ("TIU-2026-001", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR",
             "Evaluasi 4 triwulan menunjukkan setiap pemangkasan waktu antrean layanan digital di bawah 10 menit diikuti kenaikan indeks kepuasan publik rata-rata 14%. Generalisasi induktif yang paling berpeluang benar adalah...",
             "Seluruh keluhan masyarakat disebabkan antrean loket", "Efisiensi waktu tunggu layanan digital berkorelasi positif dengan kepuasan publik",
             "Loket fisik harus ditutup total di seluruh daerah", "Kepuasan masyarakat pasti 100% tanpa antrean", "Layanan manual selalu buruk",
             0, 5, 0, 0, 0,
             "Penalaran induktif menarik generalisasi yang paling didukung tren data tanpa melampaui batas bukti."),
            ("TIU-2026-002", "TIU", "Numerik - Deret Angka", "Basic / Standard",
             "Tentukan nilai suku berikutnya dari deret angka: 3, 8, 15, 24, 35, ...",
             "44", "46", "48", "50", "52", 0, 0, 5, 0, 0,
             "Selisih bertingkat +5, +7, +9, +11, maka berikutnya +13 sehingga 35 + 13 = 48."),
            ("TIU-2026-003", "TIU", "Verbal - Silogisme", "Intermediate",
             "Semua ASN wajib menjunjung netralitas dalam pemilu. Sebagian pegawai di instansi X adalah ASN. Kesimpulan yang sah adalah...",
             "Semua pegawai di instansi X wajib netral", "Sebagian pegawai di instansi X wajib menjunjung netralitas dalam pemilu",
             "Tidak ada pegawai instansi X yang menjadi ASN", "Semua yang netral adalah pegawai instansi X", "Sebagian ASN tidak wajib netral",
             0, 5, 0, 0, 0,
             "Premis universal positif + partikular positif menghasilkan kesimpulan partikular positif."),
            ("TIU-2026-004", "TIU", "Numerik - Perbandingan Kuantitatif", "Intermediate",
             "Jika P = 3/5 dari 150 dan Q = 45% dari 200, maka hubungan yang tepat antara P dan Q adalah...",
             "P = Q", "P > Q", "P < Q", "2P = Q", "Hubungan P dan Q tidak dapat ditentukan",
             5, 0, 0, 0, 0,
             "P = (3/5) x 150 = 90; Q = 0,45 x 200 = 90. Jadi P = Q."),
            ("TKP-2026-001", "TKP", "Anti Radikalisme", "HOTS & FR",
             "Rekan kerja membagikan tautan berisi narasi intoleran dan penolakan ideologi negara di grup diskusi internal unit. Tindakan paling tepat sebagai ASN adalah...",
             "Mengingatkan secara santun dan objektif agar ruang kerja tetap netral serta melaporkan konten tersebut kepada pimpinan unit",
             "Mengabaikan pesan agar tidak memicu perdebatan",
             "Keluar diam-diam dari grup diskusi kerja",
             "Membalas dengan nada keras agar rekan tersebut malu",
             "Meneruskan tautan ke grup lain untuk meminta pendapat",
             5, 2, 3, 4, 1,
             "TKP Anti Radikalisme menuntut sikap tegas menolak paham intoleran secara santun, objektif, dan melapor melalui jalur hierarki resmi."),
            ("TKP-2026-002", "TKP", "Pelayanan Publik", "Basic / Standard",
             "Seorang warga lanjut usia kebingungan mengisi formulir pendaftaran layanan daring yang baru diterapkan kantor Anda. Sikap Anda adalah...",
             "Memandu warga tersebut langkah demi langkah dengan ramah hingga permohonannya selesai diproses",
             "Memintanya membaca panduan di papan pengumuman",
             "Menyuruhnya pulang dan meminta bantuan keluarganya",
             "Memberikan brosur tanpa penjelasan lisan",
             "Memintanya menunggu sampai antrean kosong",
             5, 3, 1, 2, 4,
             "Pelayanan publik mengutamakan empati, keramahan, dan solusi nyata bagi kelompok rentan/lansia."),
            ("TKP-2026-003", "TKP", "Adaptasi TIK", "Intermediate",
             "Instansi Anda meluncurkan aplikasi tata naskah dinas elektronik baru yang masih terasa rumit bagi sebagian pegawai senior. Langkah Anda adalah...",
             "Mempelajari fitur aplikasi secara menyeluruh lalu menginisiasi sesi berbagi praktik baik bagi rekan kerja",
             "Tetap menggunakan cara manual selama belum ditegur",
             "Mengeluhkan kerumitan aplikasi di media sosial",
             "Menggunakan aplikasi seperlunya saja",
             "Menunggu pelatihan resmi tahun depan",
             5, 1, 2, 3, 4,
             "Adaptasi TIK menuntut penguasaan mandiri dan kolaborasi aktif membantu rekan sejawat bertransformasi digital."),
            ("TKP-2026-004", "TKP", "Jejaring Kerja", "Intermediate",
             "Proyek lintas bidang mengalami keterlambatan karena miskomunikasi jadwal antar tim teknis. Sebagai koordinator pelaksana, sikap Anda adalah...",
             "Mengadakan rapat sinkronisasi singkat untuk menyelaraskan tenggat waktu dan membagi peran secara transparan",
             "Menyalahkan tim lain dalam laporan kepada pimpinan",
             "Mengerjakan seluruh bagian tim lain sendirian tanpa koordinasi",
             "Menunggu tim lain menghubungi terlebih dahulu",
             "Menunda pelaporan progres hingga akhir bulan",
             5, 1, 3, 2, 4,
             "Jejaring kerja membutuhkan komunikasi proaktif, kolaborasi lintas unit, dan penyelarasan target bersama."),
            ("SKB-2026-001", "SKB", "Manajemen ASN & Regulasi", "Intermediate",
             "Berdasarkan Undang-Undang Nomor 20 Tahun 2023 tentang Aparatur Sipil Negara, pegawai ASN terdiri atas...",
             "PNS dan PPPK", "PNS dan Tenaga Honorer", "Pejabat Struktural dan Fungsional", "PNS Pusat dan Daerah", "PPPK dan Outsourcing",
             5, 0, 0, 0, 0,
             "Pasal 5 UU No. 20 Tahun 2023 menetapkan bahwa Pegawai ASN terdiri atas PNS dan PPPK."),
            ("SKB-2026-002", "SKB", "Sistem Merit & Kinerja ASN", "HOTS & FR",
             "Prinsip utama pengelolaan ASN berbasis Sistem Merit dalam UU No. 20 Tahun 2023 menekankan pada...",
             "Kualifikasi, kompetensi, dan kinerja secara adil serta wajar tanpa diskriminasi",
             "Senioritas masa kerja semata",
             "Kedekatan personal dengan pejabat pembina kepegawaian",
             "Asal daerah domisili pelamar",
             "Rekomendasi organisasi non-pemerintah",
             5, 0, 0, 0, 0,
             "Sistem Merit menempatkan kualifikasi, kompetensi, dan kinerja sebagai dasar utama manajemen ASN.")
        ]
        for q_row in sample_bank:
            cur.execute("""
            INSERT INTO questions (
                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                pembahasan, status_soal, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', 'idihermansyah677@gmail.com', ?)
            """, (*q_row, now))

    conn.commit()
    conn.close()


def get_master_options(kategori_induk: str, fallback_list: list) -> list:
    """Mengambil daftar pilihan aktif dari tabel Data Induk (master_settings)."""
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT nama_item FROM master_settings WHERE kategori_induk = ? AND status_aktif = 'Aktif' ORDER BY id ASC",
            (kategori_induk,)
        ).fetchall()
        conn.close()
        items = [r["nama_item"] for r in rows]
        return items if items else fallback_list
    except Exception:
        return fallback_list


def log_activity(actor_email: str, aksi: str, detail: str):
    """Mencatat jejak audit setiap aktivitas penting ke tabel audit_logs."""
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


def authenticate_user(email: str, password: str):
    """Memvalidasi login email & kata sandi serta status verifikasi akun."""
    if not email.strip() or not password.strip():
        return None, "Email dan kata sandi wajib diisi."
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)).fetchone()
    if not row:
        conn.close()
        return None, "Akun email tidak ditemukan. Silakan daftar terlebih dahulu."
    if row["password_hash"] != hash_password(password):
        conn.close()
        return None, "Kata sandi tidak sesuai."
    if row["status_akun"] == "Menunggu Verifikasi":
        conn.close()
        return None, (
            "Akun paket berbayar Anda berstatus Menunggu Verifikasi Admin (idihermansyah677@gmail.com / WA 085290324023). "
            "Silakan transfer melalui BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah."
        )
    if row["status_akun"] != "Aktif":
        conn.close()
        return None, f"Status akun Anda saat ini: {row['status_akun']}. Hubungi Admin."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, row["id"]))
    conn.commit()
    user_dict = dict(row)
    conn.close()
    log_activity(user_dict["email"], "LOGIN", f"Login berhasil sebagai {user_dict['role_tier']}")
    return user_dict, f"Selamat datang kembali, {user_dict['nama_lengkap']}!"


def register_new_user(nama, email, password, no_hp, instansi, role_tier, mode_disabilitas, jenis_formasi, skor_skd_2024=0):
    """Mendaftarkan peserta baru tanpa NIK KTP (Kode ID Peserta dibuat otomatis)."""
    if not nama.strip() or not email.strip() or len(password.strip()) < 6:
        return False, "Nama lengkap, email aktif, dan kata sandi (minimal 6 karakter) wajib diisi."
    conn = get_connection()
    cek = conn.execute("SELECT id FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)).fetchone()
    if cek:
        conn.close()
        return False, "Alamat email sudah terdaftar. Silakan gunakan tab Masuk (Login)."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    auto_participant_code = f"CPNS26-{int(datetime.now().timestamp())}-{random.randint(100,999)}"
    is_paid = role_tier in ("Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)")
    status_awal = "Menunggu Verifikasi" if is_paid else "Aktif"

    conn.execute("""
    INSERT INTO users (
        nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
        role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
    """, (
        auto_participant_code, nama.strip(), email.strip().lower(), hash_password(password.strip()),
        no_hp.strip(), instansi.strip(), role_tier, mode_disabilitas, jenis_formasi,
        int(skor_skd_2024), status_awal, now
    ))
    conn.commit()
    conn.close()
    log_activity(email.strip().lower(), "REGISTRASI", f"Pendaftaran baru paket {role_tier} ({status_awal})")

    if is_paid:
        return True, (
            f"Registrasi {role_tier} berhasil dicatat dengan Kode Peserta {auto_participant_code}! "
            "Status akun: Menunggu Verifikasi Admin (idihermansyah677@gmail.com / WA 085290324023). "
            "Silakan transfer melalui Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah."
        )
    return True, f"Registrasi Member Gratis berhasil (Kode Peserta: {auto_participant_code})! Silakan langsung login."


def get_randomized_exam_questions(jenis_paket: str, seed_val: int, limit_soal: int = 110, target_difficulty: str = "Semua"):
    """Mengacak urutan soal dan opsi jawaban A-E secara deterministik per sesi (anti-kerja sama)."""
    rng = random.Random(seed_val)
    conn = get_connection()
    if jenis_paket in ("SKD", "SKD_MINI_10"):
        rows = conn.execute("SELECT * FROM questions WHERE jenis_tes IN ('TWK', 'TIU', 'TKP') AND status_soal = 'Terbit'").fetchall()
    else:
        rows = conn.execute("SELECT * FROM questions WHERE jenis_tes = 'SKB' AND status_soal = 'Terbit'").fetchall()
    conn.close()

    pool = [dict(r) for r in rows]
    if target_difficulty != "Semua":
        filtered = [q for q in pool if q["difficulty_level"] == target_difficulty]
        if filtered:
            pool = filtered

    if not pool:
        return []

    selected = []
    if jenis_paket == "SKD":
        quotas = [("TWK", 30), ("TIU", 35), ("TKP", 45)]
        for sub_t, q_cnt in quotas:
            sub_pool = [q for q in pool if q["jenis_tes"] == sub_t]
            if not sub_pool:
                sub_pool = pool
            rng.shuffle(sub_pool)
            for i in range(q_cnt):
                selected.append(dict(sub_pool[i % len(sub_pool)]))
    else:
        rng.shuffle(pool)
        for i in range(limit_soal):
            selected.append(dict(pool[i % len(pool)]))

    result_questions = []
    labels = ["A", "B", "C", "D", "E"]
    for idx, q in enumerate(selected, start=1):
        raw_opts = [
            {"text": q["opsi_a"], "score": int(q["bobot_a"])},
            {"text": q["opsi_b"], "score": int(q["bobot_b"])},
            {"text": q["opsi_c"], "score": int(q["bobot_c"])},
            {"text": q["opsi_d"], "score": int(q["bobot_d"])},
            {"text": q["opsi_e"], "score": int(q["bobot_e"])},
        ]
        rng.shuffle(raw_opts)
        shuffled_map = {labels[i]: raw_opts[i] for i in range(5)}
        result_questions.append({
            "no": idx,
            "kode_soal": q["kode_soal"],
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": shuffled_map,
            "pembahasan": q["pembahasan"]
        })
    return result_questions


def save_cat_draft_db(user_nik: str, draft_json: str):
    """Menyimpan draft jawaban ujian berjalan ke DB untuk ketahanan jaringan tidak stabil."""
    try:
        conn = get_connection()
        conn.execute("UPDATE users SET draft_cat_json = ? WHERE nik = ?", (draft_json, user_nik))
        conn.commit()
        conn.close()
    except Exception:
        pass


def simpan_riwayat_ujian(user_nik, jenis_ujian, twk=0, tiu=0, tkp=0, skb_murni=0.0, skb_akhir=0.0, status_pg="TERSIMPAN", rekomendasi_ringkas="", detail_jawaban=None):
    """Menyimpan rekap hasil akhir dan rincian jawaban ke database permanen."""
    conn = get_connection()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO exam_sessions (
        user_nik, jenis_ujian, skor_twk, skor_tiu, skor_tkp,
        skor_skb_murni, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_nik, jenis_ujian, twk, tiu, tkp, skb_murni, skb_akhir, status_pg, rekomendasi_ringkas, now))
    session_id = cur.lastrowid

    if detail_jawaban:
        for d in detail_jawaban:
            cur.execute("""
            INSERT INTO exam_session_answers (session_id, kode_soal, jawaban_user, skor_diperoleh, durasi_detik)
            VALUES (?, ?, ?, ?, ?)
            """, (session_id, d["kode_soal"], d["jawaban_user"], d["skor_diperoleh"], d["durasi_detik"]))

    conn.commit()
    conn.close()
    return session_id
