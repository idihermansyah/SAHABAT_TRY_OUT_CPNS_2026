-- ============================================================================
-- SKEMA DATABASE INTI (ERD) SAHABAT TRY OUT CPNS 2026
-- Regulasi: Keputusan Menteri PANRB Nomor 674 Tahun 2026
-- ============================================================================

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nik TEXT UNIQUE NOT NULL,                      -- Kode ID Peserta Internal (USR-YYYYMMDD-XXXX)
    nama_lengkap TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,                   -- Enkripsi SHA-256 Salted
    no_hp TEXT,
    instansi_tujuan TEXT,
    role_tier TEXT NOT NULL,                       -- Member Gratis | Member Premium SKD | Member Premium SKB | Member Gold (SKD & SKB) | Member Operator | Admin Utama
    mode_disabilitas TEXT NOT NULL,                -- Reguler (100m/90m) | Disabilitas Netra (130m/120m)
    jenis_formasi TEXT NOT NULL,                   -- Umum | KDKMP / KNMP
    nilai_tpk_kdkmp INTEGER DEFAULT 0,             -- Syarat afirmasi +10% SKB jika >= 120
    skor_skd_2024 INTEGER DEFAULT 0,               -- Evaluasi penggunaan nilai SKD TA 2024 (Diktum F.6)
    status_akun TEXT DEFAULT 'Aktif',
    draft_cat_json TEXT,
    last_login TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_paket TEXT UNIQUE NOT NULL,
    nama_paket TEXT NOT NULL,
    kategori_ujian TEXT NOT NULL,                  -- SKD | SKB_80 | SKB_100 | BUNDLING_GOLD
    akses_tier TEXT NOT NULL,
    jumlah_tryout INTEGER NOT NULL DEFAULT 1,
    jumlah_soal INTEGER NOT NULL DEFAULT 110,
    durasi_menit INTEGER NOT NULL DEFAULT 100,
    harga_rp INTEGER NOT NULL DEFAULT 0,
    deskripsi_singkat TEXT,
    status_paket TEXT DEFAULT 'Aktif',
    created_at TEXT NOT NULL
);

CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_soal TEXT UNIQUE NOT NULL,
    jenis_tes TEXT NOT NULL,                       -- TWK | TIU | TKP | SKB
    sub_materi TEXT NOT NULL,
    difficulty_level TEXT NOT NULL,                -- Basic / Standard | Intermediate | HOTS & FR
    pertanyaan TEXT NOT NULL,
    opsi_a TEXT NOT NULL,
    opsi_b TEXT NOT NULL,
    opsi_c TEXT NOT NULL,
    opsi_d TEXT NOT NULL,
    opsi_e TEXT NOT NULL,
    bobot_a INTEGER NOT NULL,
    bobot_b INTEGER NOT NULL,
    bobot_c INTEGER NOT NULL,
    bobot_d INTEGER NOT NULL,
    bobot_e INTEGER NOT NULL,
    pembahasan TEXT NOT NULL,
    status_soal TEXT DEFAULT 'Terbit',
    created_by TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE news_announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jenis_konten TEXT NOT NULL,                    -- Pengumuman | Berita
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
    skor_twk INTEGER DEFAULT 0,
    skor_tiu INTEGER DEFAULT 0,
    skor_tkp INTEGER DEFAULT 0,
    skor_skb_murni REAL DEFAULT 0,
    skor_skb_akhir REAL DEFAULT 0,
    status_pg TEXT NOT NULL,
    rekomendasi_ringkas TEXT,
    waktu_selesai TEXT NOT NULL
);

CREATE TABLE exam_session_answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    kode_soal TEXT NOT NULL,
    jawaban_user TEXT NOT NULL,
    skor_diperoleh INTEGER DEFAULT 0,
    durasi_detik INTEGER DEFAULT 0,
    FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
);

CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_email TEXT NOT NULL,
    aksi TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at TEXT NOT NULL
);
