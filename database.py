"""
MODUL DATABASE INTI & KEAMANAN:
- SQLite Write-Ahead Logging (WAL) & Busy Timeout 30s (tahan jaringan lemah)
- Enkripsi SHA-256 untuk autentikasi akun
- Pengacakan urutan soal & posisi opsi jawaban A-E beserta bobotnya (anti-kerja sama)
"""
import os
import json
import random
import hashlib
import sqlite3
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_persistent")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "sahabat_cpns_2026.db")


def hash_password(raw_password: str) -> str:
    salt = "SAHABAT_CPNS_2026_KEMENPANRB_674"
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
            (actor_email or "SYSTEM", aksi, detail, now)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
        role_tier TEXT NOT NULL CHECK (role_tier IN (
            'Member Gratis',
            'Member Premium SKD',
            'Member Premium SKB',
            'Member Gold (SKD & SKB)',
            'Member Operator',
            'Admin Utama'
        )),
        mode_disabilitas TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER NOT NULL DEFAULT 0,
        skor_skd_2024 INTEGER NOT NULL DEFAULT 0,
        status_akun TEXT NOT NULL DEFAULT 'Aktif',
        last_login TEXT DEFAULT NULL,
        draft_cat_json TEXT DEFAULT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS packages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_paket TEXT UNIQUE NOT NULL,
        nama_paket TEXT NOT NULL,
        kategori_ujian TEXT NOT NULL,
        akses_tier TEXT NOT NULL,
        jumlah_soal INTEGER NOT NULL DEFAULT 110,
        durasi_menit INTEGER NOT NULL DEFAULT 100,
        harga_rp INTEGER NOT NULL DEFAULT 0,
        deskripsi_singkat TEXT NOT NULL,
        status_paket TEXT NOT NULL DEFAULT 'Aktif',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS news_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jenis_konten TEXT NOT NULL CHECK (jenis_konten IN ('Berita', 'Pengumuman')),
        judul TEXT NOT NULL,
        ringkasan TEXT NOT NULL,
        isi_lengkap TEXT NOT NULL,
        prioritas TEXT NOT NULL DEFAULT 'Normal',
        penulis_email TEXT NOT NULL,
        status_tayang TEXT NOT NULL DEFAULT 'Terbit',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        kode_soal TEXT UNIQUE NOT NULL,
        jenis_tes TEXT NOT NULL CHECK (jenis_tes IN ('TWK', 'TIU', 'TKP', 'SKB')),
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL CHECK (difficulty_level IN ('Basic / Standard', 'Intermediate', 'HOTS & FR')),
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
        created_by TEXT DEFAULT 'admin@sahabatcpns.id',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_nik TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb_murni INTEGER DEFAULT 0,
        skor_skb_akhir REAL DEFAULT 0,
        status_pg TEXT NOT NULL,
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS exam_session_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        kode_soal TEXT NOT NULL,
        jenis_tes TEXT NOT NULL,
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL,
        jawaban_user TEXT NOT NULL,
        skor_diperoleh INTEGER NOT NULL DEFAULT 0,
        durasi_detik INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    # Auto-migrasi kolom jika database lama sudah ada di server (mencegah KeyError)
    cur.execute("PRAGMA table_info(packages)")
    pkg_cols = [r[1] for r in cur.fetchall()]
    for col, ddl in [
        ("kategori_ujian", "TEXT NOT NULL DEFAULT 'SKD'"),
        ("jumlah_soal", "INTEGER NOT NULL DEFAULT 110"),
        ("durasi_menit", "INTEGER NOT NULL DEFAULT 100"),
        ("harga_rp", "INTEGER NOT NULL DEFAULT 0"),
        ("deskripsi_singkat", "TEXT NOT NULL DEFAULT 'Paket Simulasi CAT CPNS 2026'"),
        ("status_paket", "TEXT NOT NULL DEFAULT 'Aktif'"),
    ]:
        if col not in pkg_cols:
            cur.execute(f"ALTER TABLE packages ADD COLUMN {col} {ddl}")

    cur.execute("PRAGMA table_info(users)")
    usr_cols = [r[1] for r in cur.fetchall()]
    for col, ddl in [
        ("password_hash", "TEXT NOT NULL DEFAULT ''"),
        ("no_hp", "TEXT DEFAULT ''"),
        ("instansi_tujuan", "TEXT DEFAULT 'Umum / Instansi Pusat'"),
        ("last_login", "TEXT DEFAULT NULL"),
        ("draft_cat_json", "TEXT DEFAULT NULL"),
    ]:
        if col not in usr_cols:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col} {ddl}")

    cur.execute("PRAGMA table_info(questions)")
    q_cols = [r[1] for r in cur.fetchall()]
    for col, ddl in [
        ("status_soal", "TEXT NOT NULL DEFAULT 'Terbit'"),
        ("created_by", "TEXT DEFAULT 'idihermansyah677@gmail.com'"),
        ("difficulty_level", "TEXT NOT NULL DEFAULT 'Basic / Standard'"),
    ]:
        if col not in q_cols:
            cur.execute(f"ALTER TABLE questions ADD COLUMN {col} {ddl}")

    cur.execute("PRAGMA table_info(exam_sessions)")
    sess_cols = [r[1] for r in cur.fetchall()]
    if "rekomendasi_ringkas" not in sess_cols:
        cur.execute("ALTER TABLE exam_sessions ADD COLUMN rekomendasi_ringkas TEXT DEFAULT ''")

    # Seeding akun awal Admin Utama, Member Demo, Paket, Berita & Contoh Soal jika masih kosong
    now_seed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    seed_users = [
        ("ADM-2026-001", "Idi Hermansyah (Admin Utama)", "idihermansyah677@gmail.com", hash_password("Ped2nncdba*"), "081200000001", "Admin Sistem Pusat", "Admin Utama", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("OPR-2026-001", "Operator Bank Soal", "operator@sahabatcpns.id", hash_password("Operator123!"), "081200000002", "Tim Kurikulum CAT", "Member Operator", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("USR-2026-001", "Rizky Pratama (Gold VIP)", "rizky.gold@gmail.com", hash_password("Member123!"), "081211112222", "Kementerian Keuangan", "Member Gold (SKD & SKB)", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 432),
        ("USR-2026-002", "Siti Aminah (Premium SKD)", "siti.skd@gmail.com", hash_password("Member123!"), "081233334444", "Kementerian Hukum", "Member Premium SKD", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
        ("USR-2026-003", "Ahmad Fauzi (Premium SKB)", "ahmad.skb@gmail.com", hash_password("Member123!"), "081255556666", "Kementerian Koperasi", "Member Premium SKB", "Reguler (100m SKD / 90m SKB)", "KDKMP / KNMP", 130, 0),
        ("USR-2026-004", "Nadia Putri (Gratis)", "nadia.gratis@gmail.com", hash_password("Member123!"), "081277778888", "Pemerintah Daerah", "Member Gratis", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0),
    ]
    for u in seed_users:
        cur.execute("""
            INSERT OR IGNORE INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp, skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (*u, now_seed))

    cur.execute("SELECT COUNT(*) FROM packages")
    if cur.fetchone()[0] == 0:
        seed_pkgs = [
            ("PKT-GRATIS", "Paket Member Gratis (Dasar)", "SKD", "Member Gratis", 110, 100, 0, "1 Try Out SKD 110 Soal (100 Menit) + Simulasi Kilat 10 Soal tingkat Basic / Standard."),
            ("PKT-PREM-SKD", "Paket Member Premium SKD", "SKD", "Member Premium SKD", 110, 100, 99000, "5 Try Out SKD 110 Soal (100 Menit) tingkat Intermediate + Evaluator Skor SKD 2024."),
            ("PKT-PREM-SKB", "Paket Member Premium SKB", "SKB_100", "Member Premium SKB", 100, 90, 119000, "5 Try Out SKB 100 Soal (90 Menit) tingkat Intermediate + Simulator Afirmasi +10% KDKMP/KNMP."),
            ("PKT-GOLD-VIP", "Paket Member Gold (SKD & SKB)", "BUNDLING_GOLD", "Member Gold (SKD & SKB)", 110, 100, 179000, "10 Try Out SKD HOTS & FR (110 Soal) + 5 Try Out SKB HOTS & FR (100 Soal) + Simulasi Kilat."),
        ]
        for p in seed_pkgs:
            cur.execute("""
                INSERT OR IGNORE INTO packages (
                    kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_soal,
                    durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
            """, (*p, now_seed))

    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        cur.execute("""
            INSERT INTO news_announcements (jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at)
            VALUES (
                'Pengumuman',
                'Penerapan Standar CAT KepmenPANRB Nomor 674 Tahun 2026',
                'Simulasi SKD 110 Soal (TWK Bahasa Indonesia, TIU Penalaran Induktif, TKP Anti Radikalisme) & SKB 80/100 Soal telah aktif.',
                'Seluruh paket Try Out telah disesuaikan dengan Keputusan Menteri PANRB Nomor 674 Tahun 2026, mencakup durasi 100 menit (130 menit disabilitas netra) dan afirmasi +10% SKB bagi pelamar SDM KDKMP/KNMP dengan TPK >= 120.',
                'Penting',
                'idihermansyah677@gmail.com',
                'Terbit',
                ?
            )
        """, (now_seed,))

    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        seed_qs = [
            ("Q-TWK-001", "TWK", "Bahasa Indonesia", "Basic / Standard", "Penulisan kata baku sesuai EYD V pada kalimat berikut adalah...", "Analisis", "Analisa", "Sistim", "Aktifitas", "Apotik", 5, 0, 0, 0, 0, "Menurut KBBI & EYD V, bentuk baku adalah 'analisis'."),
            ("Q-TWK-002", "TWK", "Empat Konsensus Kebangsaan", "Intermediate", "Lembaga negara yang berwenang memutus sengketa kewenangan lembaga negara menurut UUD NRI 1945 adalah...", "Mahkamah Konstitusi", "Mahkamah Agung", "Komisi Yudisial", "MPR", "DPD", 5, 0, 0, 0, 0, "Pasal 24C ayat (1) UUD NRI 1945 memberikan kewenangan tersebut kepada Mahkamah Konstitusi."),
            ("Q-TIU-001", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR", "Jika waktu tunggu layanan digital dipangkas di bawah 10 menit, indeks kepuasan naik 14%. Generalisasi yang paling berpeluang benar adalah...", "Efisiensi waktu tunggu digital berkorelasi positif dengan kepuasan publik.", "Semua keluhan pasti hilang.", "Loket fisik tidak berguna.", "Kepuasan selalu 100%.", "Hanya layanan digital yang baik.", 5, 0, 0, 0, 0, "Penalaran induktif menarik kecenderungan umum tanpa klaim mutlak di luar data."),
            ("Q-TKP-001", "TKP", "Anti Radikalisme", "HOTS & FR", "Rekan kerja membagikan tautan intoleran di grup dinas. Sikap profesional Anda sebagai ASN adalah...", "Mengingatkan secara santun agar grup tetap netral dan melaporkan ke pimpinan unit.", "Mengingatkan secara pribadi lewat japri agar tidak mengulangi perbuatannya.", "Diam saja sambil menghapus tautan tersebut dari riwayat obrolan pribadi.", "Langsung keluar grup tanpa memberikan penjelasan apapun.", "Membalas dengan kemarahan di grup atau meneruskan pesan ke grup lain.", 5, 4, 3, 2, 1, "Analisis Bobot TKP (5-4-3-2-1): Skor 5 menunjukkan tindakan tegas, santun, menjaga netralitas ASN, sekaligus eskalasi resmi ke pimpinan. Skor 4 persuasif personal namun belum preventif kolektif. Skor 3 pasif. Skor 2 menghindar. Skor 1 reaktif/memperkeruh suasana. Tidak menjawab = 0."),
            ("Q-SKB-001", "SKB", "Kompetensi Bidang Jabatan", "Intermediate", "Dalam manajemen layanan TI berbasis ITIL v4, praktik yang berfokus memulihkan layanan normal secepat mungkin saat terjadi gangguan adalah...", "Incident Management", "Problem Management", "Change Enablement", "Service Level Management", "Capacity Management", 5, 0, 0, 0, 0, "Incident Management bertujuan meminimalkan dampak gangguan dengan memulihkan layanan secepat mungkin."),
        ]
        for sq in seed_qs:
            cur.execute("""
                INSERT OR IGNORE INTO questions (
                    kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                    opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                    bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                    pembahasan, status_soal, created_by, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', 'idihermansyah677@gmail.com', ?)
            """, (*sq, now_seed))

    conn.commit()
    conn.close()


def authenticate_user(email: str, raw_password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None, "Email tidak ditemukan di database."
    user = dict(row)
    if user["status_akun"] != "Aktif":
        conn.close()
        return None, "Akun Anda berstatus Nonaktif. Hubungi Admin/Operator."
    if user["password_hash"] != hash_password(raw_password):
        conn.close()
        return None, "Kata sandi tidak sesuai."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user["id"]))
    conn.commit()
    conn.close()
    log_activity(user["email"], "LOGIN_SUKSES", f"Login berhasil sebagai {user['role_tier']}")
    return user, "Login berhasil!"


def register_new_user(nama_lengkap: str, email: str, raw_password: str,
                      no_hp: str, instansi_tujuan: str, role_tier: str,
                      mode_disabilitas: str, jenis_formasi: str,
                      nilai_tpk_kdkmp: int = 0, skor_skd_2024: int = 0):
    if not nama_lengkap.strip() or not email.strip() or len(raw_password) < 6:
        return False, "Nama lengkap, email, dan kata sandi (minimal 6 karakter) wajib diisi."

    # Generate ID Peserta Internal Otomatis tanpa meminta NIK demi kenyamanan user
    internal_user_code = f"USR-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(100, 999)}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp,
                skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (
            internal_user_code, nama_lengkap.strip(), email.strip().lower(),
            hash_password(raw_password), no_hp.strip(), instansi_tujuan.strip(),
            role_tier, mode_disabilitas, jenis_formasi,
            int(nilai_tpk_kdkmp), int(skor_skd_2024), now
        ))
        conn.commit()
        conn.close()
        log_activity(email.strip().lower(), "REGISTRASI_USER", f"Pendaftaran member baru ({role_tier})")
        return True, "Registrasi berhasil! Silakan masuk menggunakan email dan kata sandi Anda."
    except sqlite3.IntegrityError:
        return False, "Email sudah terdaftar. Silakan gunakan email lain atau langsung login."


def save_cat_draft_db(user_code: str, draft_json_str: str):
    try:
        conn = get_connection()
        conn.execute("UPDATE users SET draft_cat_json = ? WHERE nik = ?", (draft_json_str, user_code))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_randomized_exam_questions(jenis_paket: str, seed_val: int, limit_soal: int = 110, target_difficulty: str = "Semua"):
    conn = get_connection()
    cur = conn.cursor()

    if jenis_paket in ("SKD", "SKD_MINI_10"):
        cur.execute("SELECT * FROM questions WHERE jenis_tes IN ('TWK', 'TIU', 'TKP') AND status_soal = 'Terbit'")
    else:
        cur.execute("SELECT * FROM questions WHERE jenis_tes = 'SKB' AND status_soal = 'Terbit'")

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    if target_difficulty != "Semua":
        filtered = [r for r in rows if r["difficulty_level"] == target_difficulty]
        if filtered:
            rows = filtered

    rng = random.Random(seed_val)
    rng.shuffle(rows)
    selected = rows[:limit_soal]

    randomized_list = []
    for idx, q in enumerate(selected, start=1):
        raw_opts = [
            {"text": q["opsi_a"], "score": q["bobot_a"]},
            {"text": q["opsi_b"], "score": q["bobot_b"]},
            {"text": q["opsi_c"], "score": q["bobot_c"]},
            {"text": q["opsi_d"], "score": q["bobot_d"]},
            {"text": q["opsi_e"], "score": q["bobot_e"]},
        ]
        rng.shuffle(raw_opts)
        labels = ["A", "B", "C", "D", "E"]
        mapped_opts = {labels[i]: raw_opts[i] for i in range(5)}

        randomized_list.append({
            "no": idx,
            "kode_soal": q["kode_soal"],
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": mapped_opts,
            "pembahasan": q["pembahasan"],
        })
    return randomized_list


def simpan_riwayat_ujian(user_nik: str, jenis_ujian: str, twk: int = 0, tiu: int = 0, tkp: int = 0,
                         skb_murni: int = 0, skb_akhir: float = 0.0, status_pg: str = "TERSIMPAN",
                         rekomendasi_ringkas: str = "", detail_jawaban: list = None):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO exam_sessions (
            user_nik, jenis_ujian, skor_twk, skor_tiu, skor_tkp,
            skor_skb_murni, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_nik, jenis_ujian, twk, tiu, tkp, skb_murni, skb_akhir, status_pg, rekomendasi_ringkas, now))
    session_id = cur.lastrowid

    if detail_jawaban:
        cur.executemany("""
            INSERT INTO exam_session_answers (
                session_id, kode_soal, jenis_tes, sub_materi, difficulty_level,
                jawaban_user, skor_diperoleh, durasi_detik
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                session_id, d["kode_soal"], d["jenis_tes"], d["sub_materi"],
                d["difficulty_level"], d["jawaban_user"], d["skor_diperoleh"], d["durasi_detik"]
            ) for d in detail_jawaban
        ])

    conn.commit()
    conn.close()
    log_activity(user_nik, "SELESAI_CAT", f"Menyelesaikan {jenis_ujian} (Sesi #{session_id} • {status_pg})")
    return session_id
