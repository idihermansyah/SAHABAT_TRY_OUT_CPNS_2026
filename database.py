"""
MESIN DATABASE PERSISTEN SAHABAT TRY OUT CPNS 2026
Mendukung SQLite WAL Mode, Enkripsi SHA-256, Auto-Migrasi Skema Tanpa Kehilangan Data,
Data Induk Terintegrasi (Paket Keanggotaan, Mode Waktu CAT, Jenis Penetapan Formasi),
Seeding Akun Admin Utama (idihermansyah677@gmail.com), serta Pengacak Soal & Opsi Anti-Kerja Sama.
"""
import os
import random
import hashlib
import sqlite3
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_persistent")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "sahabat_cpns_2026.db")

def hash_password(raw_password: str) -> str:
    salt = "SAHABAT_CPNS_2026_SALT_KEPMENPANRB_674"
    return hashlib.sha256(f"{salt}:{raw_password}".encode("utf-8")).hexdigest()

def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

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

def _ensure_column(cur, table_name: str, col_name: str, col_ddl: str):
    cur.execute(f"PRAGMA table_info({table_name})")
    existing_cols = [r[1] for r in cur.fetchall()]
    if col_name not in existing_cols:
        cur.execute(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_ddl}")

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # 1. Tabel Users (Member, Operator, Admin Utama)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
        role_tier TEXT NOT NULL DEFAULT 'Member Gratis',
        mode_disabilitas TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER NOT NULL DEFAULT 0,
        skor_skd_2024 INTEGER NOT NULL DEFAULT 0,
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        draft_cat_json TEXT DEFAULT NULL,
        last_login TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 2. Tabel Paket Try Out
    cur.execute("""
    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_paket TEXT UNIQUE NOT NULL,
        nama_paket TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL DEFAULT 'SKD',
        akses_tier TEXT NOT NULL DEFAULT 'Member Gratis',
        jumlah_tryout INTEGER NOT NULL DEFAULT 1,
        jumlah_soal INTEGER NOT NULL DEFAULT 110,
        durasi_menit INTEGER NOT NULL DEFAULT 100,
        harga_rp INTEGER NOT NULL DEFAULT 0,
        deskripsi_singkat TEXT DEFAULT '',
        status_paket TEXT NOT NULL DEFAULT 'Aktif',
        created_at TEXT NOT NULL
    )
    """)

    # 3. Tabel Bank Soal (TWK, TIU, TKP, SKB)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_tes TEXT NOT NULL,
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL DEFAULT 'Intermediate',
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
        pembahasan TEXT NOT NULL,
        status_soal TEXT NOT NULL DEFAULT 'Terbit',
        created_by TEXT DEFAULT 'system',
        created_at TEXT NOT NULL
    )
    """)

    # 4. Tabel Berita & Pengumuman
    cur.execute("""
    CREATE TABLE IF NOT EXISTS news_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jenis_konten TEXT NOT NULL DEFAULT 'Pengumuman',
        judul TEXT NOT NULL,
        ringkasan TEXT NOT NULL,
        isi_lengkap TEXT NOT NULL,
        prioritas TEXT NOT NULL DEFAULT 'Normal',
        penulis_email TEXT NOT NULL,
        status_tayang TEXT NOT NULL DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    )
    """)

    # 5. Tabel Riwayat Sesi Ujian CAT & Detail Jawaban
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_nik TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER NOT NULL DEFAULT 0,
        skor_tiu INTEGER NOT NULL DEFAULT 0,
        skor_tkp INTEGER NOT NULL DEFAULT 0,
        skor_skb_murni REAL NOT NULL DEFAULT 0,
        skor_skb_akhir REAL NOT NULL DEFAULT 0,
        status_pg TEXT NOT NULL DEFAULT 'SELESAI',
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS exam_session_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        kode_soal TEXT NOT NULL,
        jawaban_user TEXT NOT NULL,
        skor_diperoleh INTEGER NOT NULL DEFAULT 0,
        durasi_detik INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
    )
    """)

    # 6. Tabel Audit Logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 7. Tabel Data Induk Sistem (Terintegrasi ke Registrasi, Paket, Member & CAT)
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

    # Auto-Migrasi aman apabila file DB dari versi lama sudah ada
    for col, ddl in [
        ("password_hash", "TEXT NOT NULL DEFAULT ''"),
        ("no_hp", "TEXT DEFAULT ''"),
        ("instansi_tujuan", "TEXT DEFAULT 'Umum / Instansi Pusat'"),
        ("mode_disabilitas", "TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)'"),
        ("jenis_formasi", "TEXT NOT NULL DEFAULT 'Umum'"),
        ("nilai_tpk_kdkmp", "INTEGER NOT NULL DEFAULT 0"),
        ("skor_skd_2024", "INTEGER NOT NULL DEFAULT 0"),
        ("status_akun", "TEXT NOT NULL DEFAULT 'Aktif'"),
        ("draft_cat_json", "TEXT DEFAULT NULL"),
        ("last_login", "TEXT DEFAULT NULL"),
    ]:
        _ensure_column(cur, "users", col, ddl)

    for col, ddl in [
        ("kategori_ujian", "TEXT NOT NULL DEFAULT 'SKD'"),
        ("akses_tier", "TEXT NOT NULL DEFAULT 'Member Gratis'"),
        ("jumlah_tryout", "INTEGER NOT NULL DEFAULT 1"),
        ("jumlah_soal", "INTEGER NOT NULL DEFAULT 110"),
        ("durasi_menit", "INTEGER NOT NULL DEFAULT 100"),
        ("harga_rp", "INTEGER NOT NULL DEFAULT 0"),
        ("deskripsi_singkat", "TEXT DEFAULT ''"),
        ("status_paket", "TEXT NOT NULL DEFAULT 'Aktif'"),
    ]:
        _ensure_column(cur, "packages", col, ddl)

    for col, ddl in [
        ("difficulty_level", "TEXT NOT NULL DEFAULT 'Intermediate'"),
        ("status_soal", "TEXT NOT NULL DEFAULT 'Terbit'"),
        ("created_by", "TEXT DEFAULT 'system'"),
    ]:
        _ensure_column(cur, "questions", col, ddl)

    for col, ddl in [
        ("user_nik", "TEXT NOT NULL DEFAULT ''"),
        ("jenis_ujian", "TEXT NOT NULL DEFAULT 'SKD'"),
        ("skor_twk", "INTEGER NOT NULL DEFAULT 0"),
        ("skor_tiu", "INTEGER NOT NULL DEFAULT 0"),
        ("skor_tkp", "INTEGER NOT NULL DEFAULT 0"),
        ("skor_skb_murni", "REAL NOT NULL DEFAULT 0"),
        ("skor_skb_akhir", "REAL NOT NULL DEFAULT 0"),
        ("status_pg", "TEXT NOT NULL DEFAULT 'SELESAI'"),
        ("rekomendasi_ringkas", "TEXT DEFAULT ''"),
        ("waktu_selesai", "TEXT NOT NULL DEFAULT ''"),
    ]:
        _ensure_column(cur, "exam_sessions", col, ddl)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Seeding Akun Admin Utama (idihermansyah677@gmail.com / Ped2nncdba*) & Akun Role
    admin_hash = hash_password("Ped2nncdba*")
    default_pass_hash = hash_password("CPNS2026*")
    seed_users = [
        ("ADM-2026-0001", "Idi Hermansyah (Admin Utama)", "idihermansyah677@gmail.com", admin_hash, "085290324023", "Pusat Sistem CAT BKN", "Admin Utama", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("OPR-2026-0002", "Operator Bank Soal 01", "operator@sahabatcpns.id", default_pass_hash, "081200000002", "Tim Validator Soal", "Member Operator", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("USR-2026-0003", "Rizky Pratama, S.Kom.", "rizky.gratis@sahabatcpns.id", default_pass_hash, "081234567801", "Kementerian Keuangan", "Member Gratis", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("USR-2026-0004", "Nadia Putri, S.E.", "nadia.skd@sahabatcpns.id", default_pass_hash, "081234567802", "Kementerian PANRB", "Member Premium SKD", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 432),
        ("USR-2026-0005", "Ahmad Fauzi, S.Tr.Kom.", "ahmad.skb@sahabatcpns.id", default_pass_hash, "081234567803", "Badan Kepegawaian Negara", "Member Premium SKB", "Reguler (100m SKD / 90m SKB)", "KDKMP / KNMP", 120, 415),
        ("USR-2026-0006", "Dr. Siti Aisyah, M.Si.", "aisyah.gold@sahabatcpns.id", default_pass_hash, "081234567804", "Kementerian Kesehatan", "Member Gold (SKD & SKB)", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 448),
    ]
    for u in seed_users:
        cur.execute("""
            INSERT OR IGNORE INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (*u, now))

    cur.execute("""
        UPDATE users SET password_hash = ?, role_tier = 'Admin Utama', status_akun = 'Aktif'
        WHERE email = 'idihermansyah677@gmail.com'
    """, (admin_hash,))

    # Seeding Data Induk Sistem (Paket Keanggotaan, Mode Waktu CAT, Jenis Penetapan Formasi)
    seed_master_data = [
        ("PAKET_KEANGGOTAAN", "TIER-GRATIS", "Member Gratis", 0, "Akses 1x Try Out SKD Basic / Standard (110 Soal • 100 Menit) + Simulasi Kilat 10 Soal (10 Menit)."),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKD", "Member Premium SKD", 5, "Akses 5x Try Out SKD Intermediate (110 Soal • 100 Menit) + Pembahasan Lengkap."),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKB", "Member Premium SKB", 5, "Akses 5x Try Out SKB Intermediate (100 Soal • 90 Menit) + Simulasi Kompetensi Bidang."),
        ("PAKET_KEANGGOTAAN", "TIER-GOLD-VIP", "Member Gold (SKD & SKB)", 15, "Akses VIP 10x Try Out SKD HOTS & FR (110 Soal • 100 Menit) + 5x Try Out SKB HOTS & FR (100 Soal • 90 Menit)."),
        ("MODE_WAKTU_CAT", "WAKTU-REGULER", "Reguler (100m SKD / 90m SKB)", 100, "Standar waktu CAT BKN pelamar umum sesuai Diktum F.2.a & G.3.a KepmenPANRB 674/2026."),
        ("MODE_WAKTU_CAT", "WAKTU-DISABILITAS", "Disabilitas Netra (130m SKD / 120m SKB)", 130, "Waktu khusus pelamar disabilitas sensorik netra sesuai Diktum F.2.b & G.3.b KepmenPANRB 674/2026."),
        ("JENIS_FORMASI", "FORMASI-UMUM", "Umum", 0, "Penetapan kebutuhan formasi umum instansi pusat dan daerah."),
        ("JENIS_FORMASI", "FORMASI-KDKMP", "KDKMP / KNMP", 10, "Penetapan kebutuhan SDM Koperasi Desa/Kelurahan Merah Putih & Kampung Nelayan Merah Putih (Afirmasi +10% SKB).")
    ]
    for m_kat, m_kode, m_nama, m_val, m_ket in seed_master_data:
        cur.execute("""
            INSERT OR IGNORE INTO master_settings (
                kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif, created_at
            ) VALUES (?, ?, ?, ?, ?, 'Aktif', ?)
        """, (m_kat, m_kode, m_nama, m_val, m_ket, now))

    # Seeding Paket Try Out Resmi
    seed_packages = [
        ("PKT-FREE-01", "Paket Gratis Pengenalan CAT 2026", "SKD", "Member Gratis", 1, 110, 100, 0, "1x Try Out SKD Dasar (110 Soal • 100 Menit) + Simulasi Kilat 10 Soal (10 Menit)."),
        ("PKT-PREM-SKD", "Paket Premium SKD Intensif (5 Try Out)", "SKD", "Member Premium SKD", 5, 110, 100, 99000, "5x Try Out SKD Intermediate (110 Soal • 100 Menit) + Analitik Diagnostik."),
        ("PKT-PREM-SKB", "Paket Premium SKB Spesialis (5 Try Out)", "SKB_100", "Member Premium SKB", 5, 100, 90, 119000, "5x Try Out SKB Intermediate (100 Soal • 90 Menit) + Kalkulator Afirmasi +10%."),
        ("PKT-GOLD-VIP", "Paket Gold VIP Bundling (10 SKD + 5 SKB)", "BUNDLING_GOLD", "Member Gold (SKD & SKB)", 15, 110, 100, 179000, "10x Try Out SKD HOTS & FR (110 Soal • 100 Menit) + 5x Try Out SKB HOTS & FR (100 Soal • 90 Menit)."),
    ]
    for p in seed_packages:
        cur.execute("""
            INSERT OR IGNORE INTO packages (
                kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout,
                jumlah_soal, durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (*p, now))

    # Seeding Berita & Pengumuman Resmi 2026
    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        seed_news = [
            (
                "Pengumuman",
                "Pembaruan Kisi-Kisi SKD & SKB Sesuai KepmenPANRB Nomor 674 Tahun 2026",
                "Materi TWK kini mencakup Bahasa Indonesia dan TIU Verbal mencakup Penalaran Induktif.",
                "Berdasarkan Keputusan Menteri PANRB Nomor 674 Tahun 2026, SKD dilaksanakan dalam 100 menit (130 menit bagi disabilitas sensorik netra) dengan 110 butir soal (30 TWK, 35 TIU, 45 TKP). Seluruh simulasi pada platform Sahabat Try Out CPNS telah disesuaikan dengan regulasi terbaru.",
                "Penting",
                "idihermansyah677@gmail.com",
                now
            ),
            (
                "Berita",
                "Ketentuan Afirmasi +10% Nilai Maksimal SKB bagi Pelamar SDM KDKMP & KNMP",
                "Pelamar KDKMP/KNMP yang memenuhi ketentuan memperoleh tambahan 10% dari nilai maksimal SKB.",
                "Sesuai Diktum G.6 dan G.7 KepmenPANRB No. 674 Tahun 2026, peserta seleksi pengadaan SDM Koperasi Desa/Kelurahan Merah Putih (KDKMP) dan Kampung Nelayan Merah Putih (KNMP) berhak atas penambahan nilai sebesar 10% dari nilai maksimal SKB.",
                "Normal",
                "idihermansyah677@gmail.com",
                now
            )
        ]
        for n in seed_news:
            cur.execute("""
                INSERT INTO news_announcements (
                    jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'Terbit', ?)
            """, n)

    # Seeding Bank Soal Berstandar KepmenPANRB No. 674 Tahun 2026
    seed_questions = [
        ("TWK-2026-001", "TWK", "Bahasa Indonesia", "Basic / Standard",
         "Cermati kalimat berikut: 'Digitalisasi pelayanan publik di instansi daerah terus diakselerasi guna meminimalisir praktik maladministrasi.' Perbaikan kata tidak baku sesuai EYD V adalah...",
         "Mengubah 'meminimalisir' menjadi 'meminimalkan'", "Mengubah 'diakselerasi' menjadi 'di akselerasi'",
         "Mengubah 'praktik' menjadi 'praktek'", "Mengubah 'maladministrasi' menjadi 'mal-administrasi'",
         "Mengubah 'publik' menjadi 'public'", 5, 0, 0, 0, 0,
         "Bentuk baku dalam KBBI dan EYD V adalah 'meminimalkan', sedangkan 'meminimalisir' merupakan bentuk tidak baku serapan."),
        ("TWK-2026-002", "TWK", "Empat Konsensus Kebangsaan", "Intermediate",
         "Dalam sistem ketatanegaraan Indonesia pasca-amandemen UUD NRI Tahun 1945, lembaga negara yang berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD adalah...",
         "Mahkamah Konstitusi (MK)", "Mahkamah Agung (MA)", "Komisi Yudisial (KY)",
         "Majelis Permusyawaratan Rakyat (MPR)", "Dewan Perwakilan Daerah (DPD)", 5, 0, 0, 0, 0,
         "Pasal 24C ayat (1) UUD NRI Tahun 1945 menegaskan Mahkamah Konstitusi berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD."),
        ("TWK-2026-003", "TWK", "Integritas & Bela Negara", "HOTS & FR",
         "Seorang pejabat pembuat komitmen menolak tawaran gratifikasi berupa fasilitas perjalanan dinas luar negeri dari rekanan pemenang tender meskipun proyek telah selesai diaudit. Sikap tersebut mencerminkan dimensi integritas ASN yaitu...",
         "Keteguhan moral dan konsistensi antara nilai kejujuran dengan tindakan tanpa dipengaruhi pengawasan eksternal",
         "Kepatuhan administratif semata karena khawatir sanksi kepegawaian",
         "Upaya menjaga citra personal di hadapan pimpinan instansi",
         "Penerapan prinsip kehati-hatian agar tidak melanggar kode etik rekanan",
         "Bentuk netralitas birokrasi terhadap pelaku usaha swasta", 5, 0, 0, 0, 0,
         "Sesuai Diktum F.1.a.2 KepmenPANRB 674/2026, integritas diukur melalui keselarasan pikiran, perkataan, sikap, dan tindakan berdasarkan kejujuran dan keteguhan moral."),
        ("TWK-2026-004", "TWK", "Nasionalisme", "Basic / Standard",
         "Wujud pengamalan nilai nasionalisme dalam pelayanan aparatur sipil negara di wilayah kepulauan terluar Indonesia adalah...",
         "Memberikan standar pelayanan publik yang setara tanpa membedakan suku, bahasa daerah, maupun asal-usul warga",
         "Mengutamakan penggunaan bahasa daerah setempat dalam seluruh dokumen resmi negara",
         "Membatasi kerja sama antarinstansi hanya pada wilayah administratif yang sama",
         "Menyeragamkan seluruh adat istiadat lokal agar selaras dengan budaya nasional",
         "Menunda layanan administrasi bagi warga yang belum fasih berbahasa Indonesia", 5, 0, 0, 0, 0,
         "Nasionalisme ASN diwujudkan dengan penghargaan terhadap keberagaman serta pelayanan adil demi persatuan dan kesatuan bangsa."),
        ("TIU-2026-001", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR",
         "Data evaluasi layanan terpadu selama empat triwulan menunjukkan bahwa setiap kali waktu antrean digital dipangkas di bawah 10 menit, indeks kepuasan masyarakat naik rata-rata 14% dan pengaduan turun 35%. Generalisasi induktif yang paling berpeluang benar adalah...",
         "Efisiensi waktu tunggu layanan digital berkorelasi positif dengan peningkatan kepuasan masyarakat",
         "Seluruh keluhan masyarakat hanya disebabkan oleh lamanya waktu antrean loket fisik",
         "Indeks kepuasan masyarakat pasti mencapai 100% apabila antrean ditiadakan sepenuhnya",
         "Penambahan loket fisik tidak lagi diperlukan di seluruh instansi pemerintah daerah",
         "Pengaduan masyarakat tidak pernah terjadi pada instansi yang sudah memiliki aplikasi digital", 5, 0, 0, 0, 0,
         "Penalaran induktif merumuskan generalisasi yang paling berpeluang benar berdasarkan tren data empiris tanpa klaim absolut."),
        ("TIU-2026-002", "TIU", "Verbal - Silogisme", "Intermediate",
         "Semua peserta seleksi CPNS yang lolos ke tahap SKB telah memenuhi Nilai Ambang Batas SKD. Sebagian pelamar formasi Pranata Komputer tidak memenuhi Nilai Ambang Batas SKD. Simpulan yang paling tepat adalah...",
         "Sebagian pelamar formasi Pranata Komputer tidak lolos ke tahap SKB",
         "Semua pelamar formasi Pranata Komputer lolos ke tahap SKB",
         "Sebagian peserta yang lolos ke tahap SKB bukan pelamar formasi Pranata Komputer",
         "Semua yang memenuhi Nilai Ambang Batas SKD adalah pelamar Pranata Komputer",
         "Tidak ada pelamar Pranata Komputer yang lolos ke tahap SKB", 5, 0, 0, 0, 0,
         "Dengan modus tollens pada sebagian anggota himpunan, pelamar yang tidak memenuhi ambang batas SKD pasti tidak lolos ke tahap SKB."),
        ("TIU-2026-003", "TIU", "Numerik - Deret Angka", "Basic / Standard",
         "Tentukan suku berikutnya dari barisan bilangan berikut: 3, 8, 15, 24, 35, ...",
         "48", "46", "49", "45", "50", 5, 0, 0, 0, 0,
         "Pola selisih bertingkat: +5, +7, +9, +11, maka suku berikutnya adalah 35 + 13 = 48."),
        ("TIU-2026-004", "TIU", "Numerik - Perbandingan Kuantitatif", "Intermediate",
         "Sebuah tim beranggotakan 12 analis dapat menyelesaikan audit data dalam 15 hari. Jika P adalah jumlah hari yang dibutuhkan 18 analis dengan kecepatan kerja sama untuk menyelesaikan pekerjaan tersebut, dan Q = 10 hari, maka hubungan P dan Q adalah...",
         "P = Q", "P > Q", "P < Q", "P = 2Q", "Hubungan P dan Q tidak dapat ditentukan", 5, 0, 0, 0, 0,
         "Perbandingan berbalik nilai: 12 x 15 = 18 x P -> P = 180 / 18 = 10 hari. Karena Q = 10, maka P = Q."),
        ("TIU-2026-005", "TIU", "Verbal - Analitis", "HOTS & FR",
         "Lima berkas usulan (P, Q, R, S, T) diverifikasi berurutan. Q diperiksa sebelum R tetapi setelah P. S diperiksa tepat sebelum T, dan T diperiksa sebelum P. Berkas yang diperiksa pada urutan ketiga adalah...",
         "P", "S", "T", "Q", "R", 5, 0, 0, 0, 0,
         "Urutan logis dari awal ke akhir: S -> T -> P -> Q -> R. Dengan demikian berkas urutan ketiga adalah P."),
        ("TKP-2026-001", "TKP", "Anti Radikalisme", "HOTS & FR",
         "Dalam grup komunikasi internal unit kerja, seorang rekan membagikan tautan berisi narasi ekstrem yang mendiskreditkan kelompok masyarakat tertentu serta mengajak menolak kebijakan resmi negara. Sikap Anda sebagai ASN adalah...",
         "Mengingatkan secara santun dan objektif di grup agar menjaga netralitas ruang kerja dari paham intoleran serta melaporkannya kepada pimpinan unit sesuai prosedur",
         "Menghubungi rekan tersebut secara pribadi untuk menyarankan agar unggahan segera dihapus",
         "Mengabaikan pesan tersebut agar tidak menimbulkan perdebatan di dalam grup kerja",
         "Segera keluar dari grup diskusi sebagai bentuk penolakan secara diam-diam",
         "Meneruskan tautan tersebut ke grup lain untuk menanyakan kebenaran informasinya", 5, 4, 3, 2, 1,
         "Opsi A memperoleh skor tertinggi (5) karena menunjukkan ketegasan mencegah radikalisme secara santun, objektif, dan melapor melalui jalur hierarki resmi."),
        ("TKP-2026-002", "TKP", "Pelayanan Publik", "Basic / Standard",
         "Saat loket pelayanan mendekati jam istirahat, masih terdapat seorang lansia dari daerah terpencil yang kebingungan melengkapi formulir permohonan layanan. Tindakan Anda adalah...",
         "Membantu memandu pengisian formulir dengan ramah hingga tuntas sebelum bergantian jam istirahat",
         "Meminta rekan piket lain untuk menggantikan sementara Anda beristirahat tepat waktu",
         "Memberikan brosur panduan pengisian agar dibaca sendiri oleh pemohon selama jam istirahat",
         "Meminta pemohon kembali lagi setelah jam istirahat siang selesai",
         "Menjelaskan secara singkat bahwa sistem antrean sudah ditutup otomatis", 5, 4, 3, 2, 1,
         "Pelayanan publik prima mengutamakan respons cekatan, empati kepada kelompok rentan, dan penyelesaian layanan tanpa pamrih (Skor 5)."),
        ("TKP-2026-003", "TKP", "Adaptasi TIK", "Intermediate",
         "Instansi Anda meluncurkan aplikasi tanda tangan elektronik dan disposisi digital baru, namun beberapa pegawai senior di tim Anda kesulitan mengoperasikannya sehingga menghambat alur surat. Langkah Anda adalah...",
         "Membuat panduan ringkas bergambar dan mendampingi praktik langsung pegawai senior hingga mahir menggunakan aplikasi",
         "Mengusulkan kepada kepala bagian agar diadakan pelatihan resmi dari tim IT",
         "Membantu menginputkan dokumen milik pegawai senior setiap kali mereka meminta bantuan",
         "Membiarkan mereka belajar mandiri dari buku manual resmi aplikasi",
         "Tetap menggunakan disposisi kertas manual khusus untuk pegawai senior tersebut", 5, 4, 3, 2, 1,
         "Adaptasi TIK terbaik memadukan pemanfaatan teknologi secara etis serta transfer pengetahuan kolaboratif agar seluruh tim bertransformasi (Skor 5)."),
        ("TKP-2026-004", "TKP", "Profesionalisme & Jejaring Kerja", "Intermediate",
         "Anda ditugaskan memimpin tim lintas bidang dengan tenggat laporan kinerja dalam 3 hari, namun terjadi perbedaan metode analisis data antaranggota tim. Sikap Anda adalah...",
         "Memfasilitasi rapat koordinasi singkat untuk menyepakati standar indikator utama dan membagi tugas secara proporsional sesuai tenggat",
         "Mengambil alih seluruh penyusunan laporan seorang diri agar selesai tepat waktu",
         "Meminta pimpinan unit menentukan metode mana yang harus dipakai tim",
         "Membiarkan masing-masing anggota menyusun laporan dengan formatnya sendiri",
         "Mengajukan perpanjangan tenggat waktu laporan kepada pimpinan", 5, 4, 3, 2, 1,
         "Profesionalisme dan jejaring kerja diwujudkan melalui kepemimpinan kolaboratif yang menyatukan perbedaan demi target organisasi (Skor 5)."),
        ("SKB-2026-001", "SKB", "Tata Kelola TI & Keamanan Siber", "Intermediate",
         "Dalam standar manajemen keamanan informasi ISO/IEC 27001 pada instansi pemerintahan, prinsip yang menjamin bahwa data dan informasi hanya dapat diakses oleh pihak yang memiliki otorisasi sah adalah...",
         "Confidentiality (Kerahasiaan)", "Integrity (Keutuhan)", "Availability (Ketersediaan)",
         "Non-repudiation (Nir-sangkal)", "Interoperability (Interoperabilitas)", 5, 0, 0, 0, 0,
         "Confidentiality memastikan informasi sensitif hanya diakses oleh entitas yang berwenang."),
        ("SKB-2026-002", "SKB", "Basis Data Relasional & SQL", "HOTS & FR",
         "Untuk mencegah anomali pembaruan (update anomaly) dan ketergantungan transitif pada perancangan basis data sistem kepegawaian nasional, tabel relasional minimal harus memenuhi bentuk normal...",
         "Third Normal Form (3NF)", "First Normal Form (1NF)", "Second Normal Form (2NF)",
         "Unnormalized Form (UNF)", "Denormalized Star Schema", 5, 0, 0, 0, 0,
         "Third Normal Form (3NF) menghilangkan seluruh ketergantungan fungsional transitif atribut non-kunci terhadap primary key."),
        ("SKB-2026-003", "SKB", "Manajemen ASN & Regulasi", "Basic / Standard",
         "Sesuai regulasi manajemen Aparatur Sipil Negara, pengembangan kompetensi pegawai negeri sipil dilaksanakan melalui pendekatan pembelajaran terintegrasi untuk menjamin tercapainya...",
         "Standar kompetensi jabatan dan kinerja organisasi",
         "Kenaikan pangkat otomatis tanpa penilaian kinerja",
         "Pemindahan jabatan lintas instansi setiap tahun",
         "Pengurangan jam kerja operasional pelayanan publik",
         "Penghapusan evaluasi sasaran kinerja pegawai", 5, 0, 0, 0, 0,
         "Pengembangan kompetensi ASN diarahkan untuk memenuhi standar kompetensi jabatan dan mendukung pencapaian kinerja organisasi.")
    ]
    for q in seed_questions:
        cur.execute("""
            INSERT OR IGNORE INTO questions (
                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                pembahasan, status_soal, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', 'idihermansyah677@gmail.com', ?)
        """, (*q, now))

    conn.commit()
    conn.close()

def get_master_options(kategori_induk: str, fallback_list: list) -> list:
    """Mengambil daftar pilihan aktif dari tabel Data Induk Sistem."""
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT nama_item FROM master_settings WHERE kategori_induk = ? AND status_aktif = 'Aktif' ORDER BY id ASC",
            (kategori_induk,)
        ).fetchall()
        conn.close()
        items = [r["nama_item"] for r in rows if r["nama_item"]]
        return items if items else fallback_list
    except Exception:
        return fallback_list

def authenticate_user(email: str, raw_password: str):
    email_clean = email.strip().lower()
    if not email_clean or not raw_password:
        return None, "Email dan kata sandi wajib diisi."
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE LOWER(email) = ?", (email_clean,)).fetchone()
    if not row:
        conn.close()
        return None, "Alamat email tidak terdaftar di sistem."
    user_dict = dict(row)
    if user_dict.get("password_hash") != hash_password(raw_password):
        conn.close()
        return None, "Kata sandi yang Anda masukkan salah."
    status_now = user_dict.get("status_akun", "Aktif")
    if status_now == "Menunggu Verifikasi":
        conn.close()
        return None, (
            "Akun Anda berstatus MENUNGGU VERIFIKASI ADMIN (idihermansyah677@gmail.com / WA 085290324023). "
            "Silakan selesaikan pembayaran melalui Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah atau "
            "BSI 1171168879 An. Idi Hermansyah lalu konfirmasi ke WhatsApp Admin."
        )
    if status_now != "Aktif":
        conn.close()
        return None, "Akun Anda sedang berstatus Nonaktif. Silakan hubungi Admin (WA 085290324023)."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_dict["id"]))
    conn.commit()
    conn.close()
    log_activity(email_clean, "LOGIN", f"Login berhasil sebagai {user_dict['role_tier']}")
    return user_dict, "Login berhasil!"

def register_new_user(nama, email, password, no_hp, instansi, role_tier, mode_disabilitas, jenis_formasi, skor_skd_2024):
    nama_c = nama.strip()
    email_c = email.strip().lower()
    if len(nama_c) < 3:
        return False, "Nama lengkap minimal 3 karakter."
    if "@" not in email_c or "." not in email_c:
        return False, "Format alamat email tidak valid."
    if len(password) < 6:
        return False, "Kata sandi minimal 6 karakter."

    is_paid_tier = role_tier in (
        "Member Premium SKD",
        "Member Premium SKB",
        "Member Gold (SKD & SKB)"
    )
    initial_status = "Menunggu Verifikasi" if is_paid_tier else "Aktif"
    auto_tpk_afirmasi = 120 if ("KDKMP" in jenis_formasi or "KNMP" in jenis_formasi) else 0

    auto_participant_id = f"USR-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024,
                status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            auto_participant_id, nama_c, email_c, hash_password(password),
            no_hp.strip(), instansi.strip() or "Umum / Instansi Pusat",
            role_tier, mode_disabilitas, jenis_formasi,
            int(auto_tpk_afirmasi), int(skor_skd_2024), initial_status, now
        ))
        conn.commit()
        conn.close()
        log_activity(email_c, "REGISTRASI", f"Pendaftaran member baru ({role_tier} | Status: {initial_status}) ID {auto_participant_id}")
        if is_paid_tier:
            return True, (
                f"Pendaftaran {role_tier} berhasil dicatat (ID Peserta: {auto_participant_id}) dengan status MENUNGGU VERIFIKASI ADMIN "
                f"(idihermansyah677@gmail.com / WA 085290324023). Silakan lakukan pembayaran melalui Rek. BRI 5733 0102 0163 535 "
                f"An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah, lalu kirim bukti transfer ke WA 085290324023."
            )
        return True, f"Pendaftaran Member Gratis berhasil! ID Peserta Anda: {auto_participant_id}. Akun langsung aktif dan siap digunakan pada tab Login."
    except sqlite3.IntegrityError:
        return False, "Alamat email sudah terdaftar. Silakan gunakan email lain atau langsung Login."
    except Exception as e:
        return False, f"Terjadi kesalahan penyimpanan: {e}"

def get_randomized_exam_questions(mode_ujian: str, seed_val: int, limit_soal: int = 110, target_difficulty: str = "Semua"):
    """
    Mengambil butir soal dari database dengan pengacakan urutan soal DAN pengacakan
    posisi opsi jawaban (A-E) berbasis seed sesi agar mencegah kerja sama antarpeserta.
    """
    rng = random.Random(seed_val)
    conn = get_connection()

    if mode_ujian in ("SKD", "SKD_MINI_10"):
        kuota_map = {"TWK": 3, "TIU": 3, "TKP": 4} if mode_ujian == "SKD_MINI_10" else {"TWK": 30, "TIU": 35, "TKP": 45}
        selected_rows = []
        for sub_tes, kuota in kuota_map.items():
            if target_difficulty != "Semua":
                rows = conn.execute(
                    "SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes=? AND difficulty_level=?",
                    (sub_tes, target_difficulty)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes=?",
                    (sub_tes,)
                ).fetchall()
            if not rows:
                rows = conn.execute("SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes=?", (sub_tes,)).fetchall()
            pool = [dict(r) for r in rows]
            rng.shuffle(pool)
            selected_rows.extend(pool[:kuota])
    else:
        if target_difficulty != "Semua":
            rows = conn.execute(
                "SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes='SKB' AND difficulty_level=?",
                (target_difficulty,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes='SKB'").fetchall()
        if not rows:
            rows = conn.execute("SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes='SKB'").fetchall()
        pool = [dict(r) for r in rows]
        rng.shuffle(pool)
        selected_rows = pool[:limit_soal]

    conn.close()

    formatted_questions = []
    labels = ["A", "B", "C", "D", "E"]
    for idx, q in enumerate(selected_rows, start=1):
        raw_opts = [
            {"text": q["opsi_a"], "score": int(q["bobot_a"])},
            {"text": q["opsi_b"], "score": int(q["bobot_b"])},
            {"text": q["opsi_c"], "score": int(q["bobot_c"])},
            {"text": q["opsi_d"], "score": int(q["bobot_d"])},
            {"text": q["opsi_e"], "score": int(q["bobot_e"])},
        ]
        rng.shuffle(raw_opts)
        opts_dict = {labels[i]: raw_opts[i] for i in range(5)}
        formatted_questions.append({
            "no": idx,
            "kode_soal": q["kode_soal"],
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": opts_dict,
            "pembahasan": q["pembahasan"]
        })
    return formatted_questions

def save_cat_draft_db(user_nik: str, draft_json_str: str):
    try:
        conn = get_connection()
        conn.execute("UPDATE users SET draft_cat_json = ? WHERE nik = ?", (draft_json_str, user_nik))
        conn.commit()
        conn.close()
    except Exception:
        pass

def simpan_riwayat_ujian(user_nik, jenis_ujian, twk=0, tiu=0, tkp=0, skb_murni=0, skb_akhir=0, status_pg="SELESAI", rekomendasi_ringkas="", detail_jawaban=None):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO exam_sessions (
            user_nik, jenis_ujian, skor_twk, skor_tiu, skor_tkp,
            skor_skb_murni, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_nik, jenis_ujian, int(twk), int(tiu), int(tkp), float(skb_murni), float(skb_akhir), status_pg, rekomendasi_ringkas, now))
    session_id = cur.lastrowid

    if detail_jawaban:
        for item in detail_jawaban:
            cur.execute("""
                INSERT INTO exam_session_answers (session_id, kode_soal, jawaban_user, skor_diperoleh, durasi_detik)
                VALUES (?, ?, ?, ?, ?)
            """, (session_id, item["kode_soal"], item["jawaban_user"], int(item["skor"]), int(item["durasi_detik"])))

    conn.commit()
    conn.close()
    return session_id
