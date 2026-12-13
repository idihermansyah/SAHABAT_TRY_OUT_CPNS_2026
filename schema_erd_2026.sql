-- ============================================================================
-- SKEMA DATABASE INTI (ERD) SAHABAT TRY OUT CPNS 2026 (KEPMENPANRB 674/2026)
-- ============================================================================
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nik TEXT UNIQUE NOT NULL, -- Kode ID Peserta Internal (USR-YYYYMMDD-XXX)
    nama_lengkap TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    no_hp TEXT,
    instansi_tujuan TEXT,
    role_tier TEXT NOT NULL, -- Gratis | Premium SKD | Premium SKB | Gold | Operator | Admin Utama
    mode_disabilitas TEXT NOT NULL, -- Reguler (100m/90m) | Disabilitas Netra (130m/120m)
    jenis_formasi TEXT NOT NULL, -- Umum | KDKMP / KNMP
    nilai_tpk_kdkmp INTEGER DEFAULT 0,
    skor_skd_2024 INTEGER DEFAULT 0,
    status_akun TEXT DEFAULT 'Aktif',
    last_login TEXT,
    draft_cat_json TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_paket TEXT UNIQUE NOT NULL,
    nama_paket TEXT NOT NULL,
    kategori_ujian TEXT NOT NULL,
    akses_tier TEXT NOT NULL,
    jumlah_soal INTEGER NOT NULL,
    durasi_menit INTEGER NOT NULL,
    harga_rp INTEGER NOT NULL,
    deskripsi_singkat TEXT NOT NULL,
    status_paket TEXT DEFAULT 'Aktif',
    created_at TEXT NOT NULL
);

CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_soal TEXT UNIQUE NOT NULL,
    jenis_tes TEXT NOT NULL, -- TWK | TIU | TKP | SKB
    sub_materi TEXT NOT NULL,
    difficulty_level TEXT NOT NULL, -- Basic / Standard | Intermediate | HOTS & FR
    pertanyaan TEXT NOT NULL,
    opsi_a TEXT NOT NULL, opsi_b TEXT NOT NULL, opsi_c TEXT NOT NULL, opsi_d TEXT NOT NULL, opsi_e TEXT NOT NULL,
    bobot_a INTEGER, bobot_b INTEGER, bobot_c INTEGER, bobot_d INTEGER, bobot_e INTEGER,
    pembahasan TEXT NOT NULL,
    status_soal TEXT DEFAULT 'Terbit',
    created_by TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE news_announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jenis_konten TEXT NOT NULL, -- Berita | Pengumuman
    judul TEXT NOT NULL,
    ringkasan TEXT NOT NULL,
    isi_lengkap TEXT NOT NULL,
    prioritas TEXT DEFAULT 'Normal',
    penulis_email TEXT NOT NULL,
    status_tayang TEXT DEFAULT 'Terbit',
    created_at TEXT NOT NULL
);

CREATE TABLE exam_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_nik TEXT NOT NULL,
    jenis_ujian TEXT NOT NULL,
    skor_twk INTEGER, skor_tiu INTEGER, skor_tkp INTEGER,
    skor_skb_murni INTEGER, skor_skb_akhir REAL,
    status_pg TEXT NOT NULL,
    rekomendasi_ringkas TEXT,
    waktu_selesai TEXT NOT NULL
);

CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_email TEXT NOT NULL,
    aksi TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at TEXT NOT NULL
);
