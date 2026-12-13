-- ============================================================================
-- SKEMA DATABASE INTI (ERD) — SAHABAT TRY OUT CPNS (KEPMENPANRB 674/2026)
-- SELURUH TRANSAKSI PENDAFTARAN, LOGIN, BANK SOAL, DAN HASIL CAT TERSIMPAN PERMANEN
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nik TEXT UNIQUE NOT NULL,
    nama_lengkap TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    no_hp TEXT DEFAULT '',
    instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
    role_tier TEXT NOT NULL DEFAULT 'Member Gratis', -- Gratis, Prem SKD, Prem SKB, Gold, Operator, Admin Utama
    mode_disabilitas TEXT NOT NULL DEFAULT 'Umum (100 Menit)',
    jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
    nilai_tpk_kdkmp INTEGER DEFAULT 0,
    skor_skd_2024 INTEGER DEFAULT 0,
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
    deskripsi TEXT NOT NULL,
    status_paket TEXT NOT NULL DEFAULT 'Aktif',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS news_announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jenis_konten TEXT NOT NULL,        -- Berita, Pengumuman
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
    jenis_tes TEXT NOT NULL,          -- TWK, TIU, TKP, SKB
    sub_materi TEXT NOT NULL,
    difficulty_level TEXT NOT NULL,   -- Basic / Standard, Intermediate, HOTS & FR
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
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS exam_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_nik TEXT NOT NULL,
    kategori_ujian TEXT NOT NULL,
    skor_twk INTEGER DEFAULT 0,
    skor_tiu INTEGER DEFAULT 0,
    skor_tkp INTEGER DEFAULT 0,
    skor_skb_murni INTEGER DEFAULT 0,
    skor_skb_akhir REAL DEFAULT 0.0,
    status_pg TEXT NOT NULL,
    waktu_selesai TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS exam_session_answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    kode_soal TEXT NOT NULL,
    jenis_tes TEXT NOT NULL,
    difficulty_level TEXT NOT NULL,
    jawaban_peserta TEXT NOT NULL,
    skor_diperoleh INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_email TEXT NOT NULL,
    aksi TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at TEXT NOT NULL
);
