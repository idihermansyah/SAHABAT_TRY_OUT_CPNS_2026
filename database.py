"""
MODUL DATABASE INTI (SQLITE WAL PERSISTENT) & PENGACAK SOAL ANTI-KERJA SAMA
Sahabat Try Out CPNS 2026 - KepmenPANRB Nomor 674 Tahun 2026
"""
import os
import sqlite3
import hashlib
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from config_regulasi import SKD_SUBTEST_SPEC

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data_persistent")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "sahabat_cpns_2026.db")


def hash_password(raw_password: str) -> str:
    salt = "SAHABAT_CPNS_2026_SALT_SECURE"
    return hashlib.sha256(f"{salt}:{raw_password}".encode("utf-8")).hexdigest()


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    return conn


def init_db():
    """Alias utama inisialisasi database agar kompatibel dengan pemanggilan standar init_db()."""
    return init_and_migrate_db()


def init_and_migrate_db():
    conn = get_connection()
    cur = conn.cursor()

    # 1. Tabel Users (Member Gratis, Premium SKD, Premium SKB, Gold, Operator, Admin Utama)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
        role_tier TEXT NOT NULL DEFAULT 'Member Gratis',
        mode_disabilitas TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER NOT NULL DEFAULT 0,
        skor_skd_2024 INTEGER NOT NULL DEFAULT 0,
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        draft_cat_json TEXT DEFAULT NULL,
        reset_token TEXT DEFAULT NULL,
        reset_expires TEXT DEFAULT NULL,
        last_login TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # 2. Tabel Packages (Paket Belajar & Simulasi Try Out)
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

    # 3. Tabel Questions (Bank Soal SKD & SKB dengan Klasifikasi Difficulty Level)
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

    # 4. Tabel Master Settings (Pengaturan Data Induk Terintegrasi ke Seluruh Sistem)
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

    # 5. Tabel News & Announcements (Berita & Pengumuman Resmi)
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

    # 6. Tabel Exam Sessions (Riwayat Hasil Ujian CAT BKN)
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
        status_pg TEXT NOT NULL DEFAULT '-',
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    )
    """)

    # 7. Tabel Exam Session Answers (Detail Jawaban & Waktu per Butir Soal)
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

    # 8. Tabel Audit Logs (Rekam Jejak Aktivitas Sistem)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # Auto-migrasi kolom jika ada database versi lama
    def _ensure_column(table, col, ddl):
        cur.execute(f"PRAGMA table_info({table})")
        cols = [r[1] for r in cur.fetchall()]
        if col not in cols:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")

    _ensure_column("users", "password_hash", "TEXT NOT NULL DEFAULT ''")
    _ensure_column("users", "no_hp", "TEXT DEFAULT ''")
    _ensure_column("users", "instansi_tujuan", "TEXT DEFAULT 'Umum / Instansi Pusat'")
    _ensure_column("users", "draft_cat_json", "TEXT DEFAULT NULL")
    _ensure_column("users", "reset_token", "TEXT DEFAULT NULL")
    _ensure_column("users", "reset_expires", "TEXT DEFAULT NULL")
    _ensure_column("users", "last_login", "TEXT DEFAULT NULL")
    _ensure_column("packages", "jumlah_tryout", "INTEGER NOT NULL DEFAULT 1")
    _ensure_column("exam_sessions", "user_nik", "TEXT NOT NULL DEFAULT 'GUEST'")
    _ensure_column("exam_sessions", "rekomendasi_ringkas", "TEXT DEFAULT ''")
    _ensure_column("exam_sessions", "waktu_selesai", "TEXT NOT NULL DEFAULT ''")

    conn.commit()
    _seed_initial_data(conn)
    conn.close()


def _seed_initial_data(conn):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.cursor()

    # Pastikan akun Administrator Utama selalu terdaftar & aktif pada setiap inisialisasi database
    admin_email = "idihermansyah677@gmail.com"
    admin_hash = hash_password("Ped2nncdba*")
    cur.execute("SELECT id FROM users WHERE LOWER(email) = ?", (admin_email,))
    if cur.fetchone() is None:
        cur.execute("""
        INSERT INTO users (
            nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
            role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "ADM-2026-0001", "Idi Hermansyah (Admin Utama)", admin_email, admin_hash,
            "085290324023", "Administrator Sistem Pusat", "Admin Utama",
            "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now
        ))
    else:
        cur.execute("""
        UPDATE users
        SET password_hash = ?, role_tier = 'Admin Utama', status_akun = 'Aktif', no_hp = '085290324023'
        WHERE LOWER(email) = ?
        """, (admin_hash, admin_email))

    # Seed Akun Demo Tiap Tier & Operator
    default_users = [
        ("OPR-2026-0002", "Operator Bank Soal BKN", "operator@sahabatcpns.id", hash_password("Operator2026*"), "081200000002", "Tim Validator Soal", "Member Operator", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now),
        ("USR-2026-0003", "Rizky Pratama, S.Kom.", "gratis@sahabatcpns.id", hash_password("Member2026*"), "081200000003", "Kementerian Keuangan", "Member Gratis", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now),
        ("USR-2026-0004", "Nadia Putri, S.E.", "premium.skd@sahabatcpns.id", hash_password("Member2026*"), "081200000004", "Kementerian Hukum & HAM", "Member Premium SKD", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 418, "Aktif", now),
        ("USR-2026-0005", "Dimas Anggara, S.Kep.", "premium.skb@sahabatcpns.id", hash_password("Member2026*"), "081200000005", "Kementerian Kesehatan", "Member Premium SKB", "Reguler (100m SKD / 90m SKB)", "KDKMP / KNMP", 125, 435, "Aktif", now),
        ("USR-2026-0006", "Anisa Rahmawati, S.Pd.", "gold@sahabatcpns.id", hash_password("Member2026*"), "081200000006", "Kemendikbudristek", "Member Gold (SKD & SKB)", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 446, "Aktif", now),
    ]
    for u in default_users:
        cur.execute("""
        INSERT OR IGNORE INTO users (
            nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
            role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, u)

    # Seed Data Induk Terintegrasi (master_settings)
    default_master = [
        ("PAKET_KEANGGOTAAN", "TIER-GRATIS", "Member Gratis", 1, "1x Try Out SKD (110 Soal • 100 Menit • Basic / Standard)", "Aktif", now),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKD", "Member Premium SKD", 5, "5x Try Out SKD (110 Soal • 100 Menit • Intermediate)", "Aktif", now),
        ("PAKET_KEANGGOTAAN", "TIER-PREM-SKB", "Member Premium SKB", 5, "5x Try Out SKB (100 Soal • 90 Menit • Intermediate)", "Aktif", now),
        ("PAKET_KEANGGOTAAN", "TIER-GOLD", "Member Gold (SKD & SKB)", 15, "10x Try Out SKD + 5x Try Out SKB (HOTS & FR)", "Aktif", now),
        ("MODE_WAKTU_CAT", "WAKTU-REGULER", "Reguler (100m SKD / 90m SKB)", 100, "Diktum F.2.a (100 Menit SKD) & G.3.a (90 Menit SKB)", "Aktif", now),
        ("MODE_WAKTU_CAT", "WAKTU-DISABILITAS", "Disabilitas Netra (130m SKD / 120m SKB)", 130, "Diktum F.2.b (130 Menit SKD) & G.3.b (120 Menit SKB)", "Aktif", now),
        ("JENIS_FORMASI", "FORMASI-UMUM", "Umum", 0, "Penetapan Kebutuhan Umum CPNS TA 2026", "Aktif", now),
        ("JENIS_FORMASI", "FORMASI-KDKMP", "KDKMP / KNMP", 10, "SDM Koperasi Desa/Kelurahan Merah Putih & Kampung Nelayan Merah Putih (+10% Maks SKB)", "Aktif", now),
    ]
    for m in default_master:
        cur.execute("""
        INSERT OR IGNORE INTO master_settings (
            kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, m)

    # Seed Paket Belajar Standar
    default_packages = [
        ("PKT-FREE-2026", "Paket Simulasi Perdana Gratis", "SKD", "Member Gratis", 1, 110, 100, 0, "1x Try Out SKD 110 Soal (100 Menit) Tingkat Basic / Standard + Simulasi Kilat 10 Soal.", "Aktif", now),
        ("PKT-SKD-2026", "Paket Intensif Premium SKD", "SKD", "Member Premium SKD", 5, 110, 100, 99000, "5x Try Out SKD 110 Soal (100 Menit) Tingkat Intermediate + Analisis Diagnostik Mendalam.", "Aktif", now),
        ("PKT-SKB-2026", "Paket Spesialis Premium SKB", "SKB_100", "Member Premium SKB", 5, 100, 90, 119000, "5x Try Out SKB 100 Soal (90 Menit) Tingkat Intermediate + Simulasi Afirmasi KDKMP/KNMP.", "Aktif", now),
        ("PKT-GOLD-2026", "Paket VIP Gold Bundling SKD & SKB", "BUNDLING_GOLD", "Member Gold (SKD & SKB)", 15, 110, 100, 179000, "10x Try Out SKD (110 Soal • 100m) + 5x Try Out SKB (100 Soal • 90m) Tingkat HOTS & FR.", "Aktif", now),
    ]
    for p in default_packages:
        cur.execute("""
        INSERT OR IGNORE INTO packages (
            kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout,
            jumlah_soal, durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, p)

    # Seed Berita & Pengumuman Resmi
    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        default_news = [
            (
                "Pengumuman",
                "Penyesuaian Simulasi CAT Sesuai KepmenPANRB Nomor 674 Tahun 2026",
                "Seluruh paket Try Out SKD kini mencakup materi terbaru TWK Bahasa Indonesia dan TIU Penalaran Induktif.",
                "Berdasarkan Keputusan Menteri PANRB Nomor 674 Tahun 2026, seleksi SKD terdiri atas 110 butir soal (30 TWK, 35 TIU, 45 TKP) dengan durasi 100 menit (130 menit bagi pelamar disabilitas sensorik netra). Seluruh soal di platform Sahabat CPNS diacak secara dinamis untuk menjamin objektivitas latihan.",
                "Penting",
                "idihermansyah677@gmail.com",
                "Terbit",
                now,
            ),
            (
                "Berita",
                "Panduan Aktivasi Paket Member Premium SKD, SKB, dan Gold VIP",
                "Konfirmasi pembayaran mudah melalui transfer resmi BRI / BSI dan verifikasi cepat Admin.",
                "Peserta yang mendaftar paket berbayar (Member Premium SKD, Member Premium SKB, atau Member Gold) dapat melakukan pembayaran ke Rekening BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah, lalu mengirimkan bukti transfer ke WhatsApp 085290324023.",
                "Normal",
                "idihermansyah677@gmail.com",
                "Terbit",
                now,
            ),
        ]
        for n in default_news:
            cur.execute("""
            INSERT INTO news_announcements (
                jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, n)

    # Seed Bank Soal Awal Komprehensif (TWK, TIU, TKP & SKB mencakup Basic, Intermediate, HOTS & FR)
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] < 30:
        _seed_question_bank(cur, now)

    conn.commit()


def _seed_question_bank(cur, now: str):
    levels = ["Basic / Standard", "Intermediate", "HOTS & FR"]
    # 30 Soal TWK
    twk_subs = SKD_SUBTEST_SPEC["TWK"]["sub_materi"]
    for i in range(1, 31):
        sub = twk_subs[(i - 1) % len(twk_subs)]
        lvl = levels[(i - 1) % 3]
        kode = f"TWK-2026-{i:03d}"
        if sub == "Bahasa Indonesia":
            tanya = f"[{kode}] Cermati kalimat berikut: 'Pemerintah daerah mengakselerasi digitalisasi layanan publik guna meminimalisir maladministrasi.' Perbaikan kata tidak baku sesuai EYD V pada kalimat tersebut adalah..."
            ops = ("Mengubah 'diakselerasi' menjadi 'di akselerasi'", "Mengubah 'meminimalisir' menjadi 'meminimalkan'", "Mengubah 'maladministrasi' menjadi 'mal-administrasi'", "Mengubah 'publik' menjadi 'fublik'", "Mengubah 'daerah' menjadi 'da'erah'")
            bhs = "Kata serapan yang baku menurut KBBI dan EYD V adalah 'meminimalkan', bukan 'meminimalisir'."
        elif sub == "Empat Konsensus Kebangsaan":
            tanya = f"[{kode}] Dalam sistem ketatanegaraan Indonesia pasca-amandemen UUD NRI Tahun 1945, lembaga yang berwenang memutus sengketa kewenangan antarlembaga negara yang kewenangannya diberikan oleh UUD adalah..."
            ops = ("Mahkamah Agung", "Mahkamah Konstitusi", "Komisi Yudisial", "Majelis Permusyawaratan Rakyat", "Dewan Perwakilan Daerah")
            bhs = "Pasal 24C ayat (1) UUD NRI Tahun 1945 menegaskan Mahkamah Konstitusi berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD."
        else:
            tanya = f"[{kode}] Sebagai wujud pengamalan nilai {sub} dalam birokrasi modern, sikap paling tepat seorang ASN ketika menemukan prosedur pelayanan yang berbelit dan merugikan masyarakat adalah..."
            ops = ("Membiarkan prosedur berjalan apa adanya agar tidak menyalahi kebiasaan lama", "Mengusulkan penyederhanaan alur layanan berbasis regulasi kepada pimpinan secara akuntabel", "Menunda pelayanan hingga masyarakat memberikan imbalan tambahan", "Menyalahkan unit kerja lain di hadapan pemohon layanan", "Mengalihkan seluruh pemohon ke instansi lain tanpa penjelasan")
            bhs = f"Implementasi {sub} menuntut integritas, keberpihakan pada kepentingan publik, dan perbaikan sistem sesuai aturan."

        cur.execute("""
        INSERT OR IGNORE INTO questions (
            kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
            bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
            pembahasan, status_soal, created_by, created_at
        ) VALUES (?, 'TWK', ?, ?, ?, ?, ?, ?, ?, ?, 0, 5, 0, 0, 0, ?, 'Terbit', 'system', ?)
        """, (kode, sub, lvl, tanya, ops[0], ops[1], ops[2], ops[3], ops[4], bhs, now))

    # 35 Soal TIU (termasuk Penalaran Induktif)
    tiu_subs = SKD_SUBTEST_SPEC["TIU"]["sub_materi"]
    for i in range(1, 36):
        sub = tiu_subs[(i - 1) % len(tiu_subs)]
        lvl = levels[(i - 1) % 3]
        kode = f"TIU-2026-{i:03d}"
        if "Penalaran Induktif" in sub:
            tanya = f"[{kode}] Data evaluasi PTSP selama 4 triwulan menunjukkan bahwa setiap kali waktu antrean digital dipangkas di bawah 10 menit, indeks kepuasan publik naik rata-rata 14% dan pengaduan turun 35%. Generalisasi induktif yang paling berpeluang benar adalah..."
            ops = ("Seluruh keluhan masyarakat hanya disebabkan antrean fisik", "Efisiensi waktu tunggu layanan digital berkorelasi positif dengan peningkatan kepuasan publik", "Loket fisik tidak lagi dibutuhkan di seluruh Indonesia", "Kepuasan publik pasti 100% jika antrean dihapus", "Pengaduan hanya muncul pada layanan non-digital")
            bhs = "Penalaran induktif menarik generalisasi yang paling didukung tren data empiris tanpa klaim absolut ('seluruh', 'pasti', 'hanya')."
        elif "Deret Angka" in sub:
            tanya = f"[{kode}] Tentukan suku berikutnya dari barisan bilangan bertingkat berikut: 3, 8, 15, 24, 35, ..."
            ops = ("46", "48", "49", "50", "52")
            bhs = "Selisih antar-suku adalah +5, +7, +9, +11, sehingga selisih berikutnya adalah +13 -> 35 + 13 = 48."
        else:
            tanya = f"[{kode}] Jika semua ASN wajib menjunjung netralitas dan sebagian peserta rapat adalah ASN, maka simpulan logis ({sub}) yang paling tepat adalah..."
            ops = ("Semua peserta rapat adalah ASN", "Sebagian peserta rapat wajib menjunjung netralitas", "Tidak ada peserta rapat yang merupakan ASN", "Semua yang menjunjung netralitas adalah peserta rapat", "Peserta rapat tidak terikat aturan netralitas")
            bhs = "Dari premis universal 'Semua A adalah B' dan partikular 'Sebagian C adalah A', disimpulkan 'Sebagian C adalah B'."

        cur.execute("""
        INSERT OR IGNORE INTO questions (
            kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
            bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
            pembahasan, status_soal, created_by, created_at
        ) VALUES (?, 'TIU', ?, ?, ?, ?, ?, ?, ?, ?, 0, 5, 0, 0, 0, ?, 'Terbit', 'system', ?)
        """, (kode, sub, lvl, tanya, ops[0], ops[1], ops[2], ops[3], ops[4], bhs, now))

    # 45 Soal TKP (Bobot berjenjang 1, 2, 3, 4, 5)
    tkp_subs = SKD_SUBTEST_SPEC["TKP"]["sub_materi"]
    for i in range(1, 46):
        sub = tkp_subs[(i - 1) % len(tkp_subs)]
        lvl = levels[(i - 1) % 3]
        kode = f"TKP-2026-{i:03d}"
        tanya = f"[{kode}] Dalam pelaksanaan tugas bidang {sub}, muncul kendala teknis sistem aplikasi pelayanan saat antrean warga sedang padat. Sikap Anda sebagai ASN yang profesional adalah..."
        ops = (
            "Menutup loket sementara tanpa pemberitahuan hingga server pulih sendiri",
            "Meminta masyarakat pulang dan kembali minggu depan agar tidak menumpuk",
            "Segera berkoordinasi dengan tim TI, memberikan informasi transparan kepada pemohon, dan menyiapkan mekanisme pencatatan manual sementara sesuai SOP",
            "Menunggu instruksi tertulis dari atasan meskipun antrean semakin memanjang",
            "Menyampaikan keluhan teknis kepada masyarakat agar mereka memaklumi keterlambatan"
        )
        bhs = f"Pada aspek {sub}, skor tertinggi (5) diberikan pada tindakan proaktif, kolaboratif, komunikatif, dan solutif sesuai SOP."

        cur.execute("""
        INSERT OR IGNORE INTO questions (
            kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
            bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
            pembahasan, status_soal, created_by, created_at
        ) VALUES (?, 'TKP', ?, ?, ?, ?, ?, ?, ?, ?, 1, 2, 5, 4, 3, ?, 'Terbit', 'system', ?)
        """, (kode, sub, lvl, tanya, ops[0], ops[1], ops[2], ops[3], ops[4], bhs, now))

    # 25 Soal SKB Formasi Umum & Teknis
    skb_subs = ["Tata Kelola Pemerintahan & SPBE", "Manajemen ASN & Reformasi Birokrasi", "Analisis Kebijakan Publik", "Pelayanan & Akuntabilitas Kinerja", "Keamanan Informasi & Literasi Data"]
    for i in range(1, 26):
        sub = skb_subs[(i - 1) % len(skb_subs)]
        lvl = levels[(i - 1) % 3]
        kode = f"SKB-2026-{i:03d}"
        tanya = f"[{kode}] Dalam penerapan Sistem Pemerintahan Berbasis Elektronik (SPBE) dan {sub}, prinsip utama interoperabilitas data antarinstansi bertujuan untuk..."
        ops = (
            "Menambah duplikasi basis data pada setiap unit kerja",
            "Memungkinkan pertukaran dan pemanfaatan data lintas instansi secara terintegrasi, aman, dan efisien",
            "Membatasi akses informasi publik secara menyeluruh",
            "Menghapus standar keamanan informasi nasional",
            "Menggantikan seluruh regulasi kepegawaian dengan aplikasi tunggal"
        )
        bhs = "Interoperabilitas memastikan sistem dan data antarinstansi pemerintah dapat saling berkomunikasi dan terintegrasi secara aman."
        cur.execute("""
        INSERT OR IGNORE INTO questions (
            kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
            bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
            pembahasan, status_soal, created_by, created_at
        ) VALUES (?, 'SKB', ?, ?, ?, ?, ?, ?, ?, ?, 0, 5, 0, 0, 0, ?, 'Terbit', 'system', ?)
        """, (kode, sub, lvl, tanya, ops[0], ops[1], ops[2], ops[3], ops[4], bhs, now))


def get_master_options(kategori_induk: str, fallback_list: list) -> list:
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT nama_item FROM master_settings WHERE kategori_induk=? AND status_aktif='Aktif' ORDER BY id ASC",
            (kategori_induk,)
        ).fetchall()
        conn.close()
        res = [r["nama_item"] for r in rows]
        return res if res else fallback_list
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
        return None, "Akun dengan email tersebut tidak ditemukan. Silakan daftar terlebih dahulu."

    user_dict = dict(row)
    if user_dict["password_hash"] != hash_password(raw_password):
        conn.close()
        return None, "Kata sandi yang Anda masukkan salah."

    if user_dict["status_akun"] == "Menunggu Verifikasi":
        conn.close()
        return None, (
            "Akun Anda berstatus MENUNGGU VERIFIKASI ADMIN (idihermansyah677@gmail.com / WA 085290324023). "
            "Silakan selesaikan pembayaran melalui Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah atau BSI 1171168879 An. Idi Hermansyah."
        )

    if user_dict["status_akun"] != "Aktif":
        conn.close()
        return None, f"Status akun Anda saat ini '{user_dict['status_akun']}'. Hubungi Admin."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_dict["id"]))
    conn.commit()
    conn.close()
    log_activity(email_clean, "LOGIN", f"Login berhasil sebagai {user_dict['role_tier']}")
    return user_dict, "Login berhasil!"


def register_new_user(nama, email, raw_pass, no_hp, instansi, role_tier, mode_dis, jenis_formasi, skor_skd24=0):
    if not nama.strip() or not email.strip() or len(raw_pass) < 6:
        return False, "Nama lengkap, email aktif, dan kata sandi (minimal 6 karakter) wajib diisi."

    email_clean = email.strip().lower()
    conn = get_connection()
    existing = conn.execute("SELECT id FROM users WHERE LOWER(email) = ?", (email_clean,)).fetchone()
    if existing:
        conn.close()
        return False, "Email sudah terdaftar. Silakan langsung masuk (Login)."

    # Generate ID Peserta otomatis tanpa meminta NIK pengguna
    auto_id_peserta = f"USR-{datetime.now().strftime('%y%m%d')}-{random.randint(1000, 9999)}"
    is_paid_tier = role_tier in ("Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)")
    status_awal = "Menunggu Verifikasi" if is_paid_tier else "Aktif"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn.execute("""
    INSERT INTO users (
        nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
        role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
    """, (
        auto_id_peserta, nama.strip(), email_clean, hash_password(raw_pass),
        no_hp.strip(), instansi.strip() or "Umum", role_tier, mode_dis,
        jenis_formasi, int(skor_skd24), status_awal, now
    ))
    conn.commit()
    conn.close()
    log_activity(email_clean, "REGISTRASI", f"Registrasi baru paket {role_tier} ({status_awal})")

    if is_paid_tier:
        return True, (
            f"Registrasi berhasil dengan ID Peserta {auto_id_peserta}! Status akun Anda: MENUNGGU VERIFIKASI ADMIN "
            "(idihermansyah677@gmail.com / WA 085290324023). Silakan transfer ke BRI 5733 0102 0163 535 An. Idi Hermansyah "
            "atau BSI 1171168879 An. Idi Hermansyah lalu kirim bukti bayar ke WA Admin."
        )
    return True, f"Registrasi Member Gratis berhasil dengan ID Peserta {auto_id_peserta}! Silakan langsung masuk (Login)."


def request_password_reset_email(email: str, smtp_sender: str = "", smtp_app_password: str = ""):
    """
    Membuat kode OTP reset kata sandi 6 digit berbatas waktu 15 menit dan mengirimkannya
    ke alamat email terdaftar pengguna via SMTP Gmail (dengan mode fallback jika SMTP belum diisi).
    """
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

    # Pengiriman email resmi melalui SMTP (Gmail / Hostinger Mail)
    sender_addr = smtp_sender.strip() or os.environ.get("SMTP_EMAIL_SENDER", "idihermansyah677@gmail.com")
    sender_pass = smtp_app_password.strip() or os.environ.get("SMTP_APP_PASSWORD", "")

    if sender_pass:
        try:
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
                    <p style="font-size:12px;color:#64748B;">Kode ini berlaku selama <strong>15 menit</strong> (hingga {expires_at}). Abaikan email ini jika Anda tidak meminta reset kata sandi.</p>
                </div>
            </div>
            """
            msg.attach(MIMEText(html_body, "html"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15) as server:
                server.login(sender_addr, sender_pass)
                server.sendmail(sender_addr, email_clean, msg.as_string())

            log_activity(email_clean, "FORGOT_PASSWORD_EMAIL", "Kode OTP reset password terkirim ke email user")
            return True, f"Kode verifikasi (OTP) reset kata sandi telah dikirimkan ke email {email_clean}. Periksa kotak masuk atau folder Spam.", None
        except Exception as e:
            log_activity(email_clean, "FORGOT_PASSWORD_FALLBACK", f"SMTP gagal ({e}), kode OTP diterbitkan")
            return True, (
                f"Kode OTP reset kata sandi berhasil dibuat untuk {email_clean} (berlaku hingga {expires_at}). "
                f"Catatan gateway SMTP: {e}."
            ), otp_code
    else:
        log_activity(email_clean, "FORGOT_PASSWORD_OTP", "Kode OTP reset password dibuat (Mode Gateway Lokal)")
        return True, (
            f"Kode verifikasi reset kata sandi untuk {email_clean} telah diterbitkan (berlaku 15 menit hingga {expires_at}). "
            "Silakan masukkan kode OTP pada langkah konfirmasi di bawah."
        ), otp_code


def verify_and_reset_password(email: str, otp_code: str, new_password: str):
    """Memvalidasi kode OTP dari email dan memperbarui kata sandi baru secara permanen."""
    email_clean = email.strip().lower()
    if not email_clean or not otp_code.strip() or len(new_password) < 6:
        return False, "Email, kode OTP, dan kata sandi baru (minimal 6 karakter) wajib diisi."

    conn = get_connection()
    row = conn.execute(
        "SELECT id, reset_token, reset_expires FROM users WHERE LOWER(email) = ?",
        (email_clean,)
    ).fetchone()
    if not row:
        conn.close()
        return False, "Akun dengan email tersebut tidak ditemukan."

    if not row["reset_token"] or row["reset_token"] != otp_code.strip():
        conn.close()
        return False, "Kode verifikasi (OTP) tidak sesuai."

    if row["reset_expires"] and datetime.now().strftime("%Y-%m-%d %H:%M:%S") > row["reset_expires"]:
        conn.close()
        return False, "Kode verifikasi (OTP) sudah kedaluwarsa (>15 menit). Silakan minta kode baru."

    conn.execute(
        "UPDATE users SET password_hash = ?, reset_token = NULL, reset_expires = NULL WHERE id = ?",
        (hash_password(new_password), row["id"])
    )
    conn.commit()
    conn.close()
    log_activity(email_clean, "RESET_PASSWORD_SUCCESS", "Kata sandi berhasil diperbarui melalui verifikasi OTP")
    return True, "Kata sandi Anda berhasil diperbarui! Silakan masuk (Login) menggunakan kata sandi baru."


def get_randomized_exam_questions(mode: str, seed: int, limit_soal: int = 110, target_difficulty: str = "Semua"):
    """
    Mengambil & mengacak urutan soal maupun posisi opsi jawaban (A-E) berbasis seed sesi
    untuk mencegah kerja sama antar peserta ujian.
    """
    rng = random.Random(seed)
    conn = get_connection()

    def _fetch_pool(jenis_tes_code: str, needed: int):
        if target_difficulty != "Semua":
            rows = conn.execute(
                "SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes=? AND difficulty_level=?",
                (jenis_tes_code, target_difficulty)
            ).fetchall()
        else:
            rows = []
        if len(rows) < needed:
            rows = conn.execute(
                "SELECT * FROM questions WHERE status_soal='Terbit' AND jenis_tes=?",
                (jenis_tes_code,)
            ).fetchall()
        pool = [dict(r) for r in rows]
        if not pool:
            return []
        result = []
        while len(result) < needed:
            batch = list(pool)
            rng.shuffle(batch)
            result.extend(batch)
        return result[:needed]

    selected_raw = []
    if mode == "SKD_MINI_10":
        selected_raw.extend(_fetch_pool("TWK", 3))
        selected_raw.extend(_fetch_pool("TIU", 3))
        selected_raw.extend(_fetch_pool("TKP", 4))
    elif mode == "SKB":
        selected_raw.extend(_fetch_pool("SKB", limit_soal))
    else:
        # Proporsi resmi KepmenPANRB 674/2026: 30 TWK, 35 TIU, 45 TKP = 110 Soal
        selected_raw.extend(_fetch_pool("TWK", 30))
        selected_raw.extend(_fetch_pool("TIU", 35))
        selected_raw.extend(_fetch_pool("TKP", 45))

    conn.close()

    # Acak posisi opsi A-E untuk setiap butir soal
    letters = ["A", "B", "C", "D", "E"]
    formatted = []
    for idx, q in enumerate(selected_raw, start=1):
        raw_opts = [
            {"text": q["opsi_a"], "score": int(q["bobot_a"])},
            {"text": q["opsi_b"], "score": int(q["bobot_b"])},
            {"text": q["opsi_c"], "score": int(q["bobot_c"])},
            {"text": q["opsi_d"], "score": int(q["bobot_d"])},
            {"text": q["opsi_e"], "score": int(q["bobot_e"])},
        ]
        rng.shuffle(raw_opts)
        opts_map = {letters[i]: raw_opts[i] for i in range(5)}
        formatted.append({
            "no": idx,
            "kode_soal": f"{q['kode_soal']}-{idx}",
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": opts_map,
            "pembahasan": q["pembahasan"],
        })
    return formatted


def save_cat_draft_db(user_nik: str, draft_json: str):
    conn = get_connection()
    conn.execute("UPDATE users SET draft_cat_json = ? WHERE nik = ?", (draft_json, user_nik))
    conn.commit()
    conn.close()


def simpan_riwayat_ujian(user_nik, jenis_ujian, twk=0, tiu=0, tkp=0, skb_murni=0.0, skb_akhir=0.0, status_pg="-", rekomendasi_ringkas="", detail_jawaban=None):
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
        for d in detail_jawaban:
            cur.execute("""
            INSERT INTO exam_session_answers (session_id, kode_soal, jawaban_user, skor_diperoleh, durasi_detik)
            VALUES (?, ?, ?, ?, ?)
            """, (session_id, d["kode_soal"], d["jawaban_user"], int(d["skor_diperoleh"]), int(d["durasi_detik"])))

    conn.commit()
    conn.close()
    return session_id


def log_activity(actor_email: str, aksi: str, detail: str):
    try:
        conn = get_connection()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("INSERT INTO audit_logs (actor_email, aksi, detail, created_at) VALUES (?, ?, ?, ?)", (actor_email, aksi, detail, now))
        conn.commit()
        conn.close()
    except Exception:
        pass
