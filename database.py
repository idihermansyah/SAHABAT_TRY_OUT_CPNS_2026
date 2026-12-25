# -*- coding: utf-8 -*-
"""Lapisan Database SQLite WAL, Penyimpanan Gambar BLOB, Migrasi Aman & Sesi Multi-Perangkat."""

import random
import sqlite3
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from config_regulasi import (
    DB_FILENAME,
    DEFAULT_ADMIN_EMAIL,
    DEFAULT_ADMIN_NAME,
    DEFAULT_ADMIN_PASS,
    PAYMENT_WA,
)


def get_db_connection() -> sqlite3.Connection:
    """Membuka koneksi SQLite WAL mode yang aman untuk multi-user."""
    conn = sqlite3.connect(DB_FILENAME, check_same_thread=False, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def commit_and_close(conn: sqlite3.Connection) -> None:
    """Menyimpan transaksi secara permanen dan menutup koneksi."""
    conn.commit()
    conn.close()


def _safe_add_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    """Migrasi aman: menambahkan kolom jika belum ada pada database lama."""
    try:
        cols = [row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()]
        if column not in cols:
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
    except sqlite3.OperationalError:
        pass


def init_db() -> None:
    """Inisialisasi seluruh tabel, migrasi skema lama, dan auto-sinkron Admin default."""
    conn = get_db_connection()

    # 1. Tabel Users (Member, Operator, Admin)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            no_wa TEXT DEFAULT '',
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Member',
            paket_pilihan TEXT DEFAULT 'Basic / Standard',
            status_verifikasi TEXT DEFAULT 'Menunggu Verifikasi',
            otp_code TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    _safe_add_column(conn, "users", "no_wa", "TEXT DEFAULT ''")
    _safe_add_column(conn, "users", "paket_pilihan", "TEXT DEFAULT 'Basic / Standard'")
    _safe_add_column(conn, "users", "status_verifikasi", "TEXT DEFAULT 'Menunggu Verifikasi'")
    _safe_add_column(conn, "users", "otp_code", "TEXT DEFAULT ''")
    _safe_add_column(conn, "users", "created_at", "TEXT DEFAULT CURRENT_TIMESTAMP")

    # 2. Tabel Paket Try Out
    conn.execute("""
        CREATE TABLE IF NOT EXISTS paket_tryout (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_paket TEXT UNIQUE NOT NULL,
            nama_paket TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            jumlah_tryout INTEGER DEFAULT 1,
            jumlah_soal INTEGER DEFAULT 110,
            durasi_menit INTEGER DEFAULT 100,
            harga INTEGER DEFAULT 0,
            deskripsi TEXT DEFAULT '',
            aktif INTEGER DEFAULT 1
        )
    """)
    _safe_add_column(conn, "paket_tryout", "tingkat_kesulitan", "TEXT DEFAULT 'Basic / Standard'")
    _safe_add_column(conn, "paket_tryout", "jumlah_tryout", "INTEGER DEFAULT 1")
    _safe_add_column(conn, "paket_tryout", "jumlah_soal", "INTEGER DEFAULT 110")
    _safe_add_column(conn, "paket_tryout", "durasi_menit", "INTEGER DEFAULT 100")
    _safe_add_column(conn, "paket_tryout", "deskripsi", "TEXT DEFAULT ''")
    _safe_add_column(conn, "paket_tryout", "aktif", "INTEGER DEFAULT 1")

    # 3. Tabel Multi-Paket Aktif Member
    conn.execute("""
        CREATE TABLE IF NOT EXISTS member_paket_aktif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_id INTEGER NOT NULL,
            kuota_total INTEGER DEFAULT 1,
            kuota_terpakai INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Aktif',
            activated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (paket_id) REFERENCES paket_tryout(id) ON DELETE CASCADE
        )
    """)

    # 4. Tabel Pesanan / Pembelian Paket Baru
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pesanan_paket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_id INTEGER NOT NULL,
            nominal INTEGER DEFAULT 0,
            metode_bayar TEXT DEFAULT 'Transfer BRI/BSI',
            catatan TEXT DEFAULT '',
            status TEXT DEFAULT 'Menunggu Verifikasi',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (paket_id) REFERENCES paket_tryout(id) ON DELETE CASCADE
        )
    """)

    # 5. Tabel Bank Soal Media (BLOB Permanen)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal_media (
            media_id TEXT PRIMARY KEY,
            filename TEXT DEFAULT '',
            mime_type TEXT DEFAULT 'image/png',
            data BLOB NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 6. Tabel Bank Soal
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategori TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            pertanyaan TEXT NOT NULL,
            gambar_pertanyaan TEXT DEFAULT '',
            opsi_a TEXT NOT NULL,
            opsi_b TEXT NOT NULL,
            opsi_c TEXT NOT NULL,
            opsi_d TEXT NOT NULL,
            opsi_e TEXT NOT NULL,
            gambar_a TEXT DEFAULT '',
            gambar_b TEXT DEFAULT '',
            gambar_c TEXT DEFAULT '',
            gambar_d TEXT DEFAULT '',
            gambar_e TEXT DEFAULT '',
            kunci_jawaban TEXT DEFAULT 'A',
            skor_a INTEGER DEFAULT 0,
            skor_b INTEGER DEFAULT 0,
            skor_c INTEGER DEFAULT 0,
            skor_d INTEGER DEFAULT 0,
            skor_e INTEGER DEFAULT 0,
            pembahasan TEXT DEFAULT '',
            gambar_pembahasan TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    _safe_add_column(conn, "bank_soal", "tingkat_kesulitan", "TEXT DEFAULT 'Basic / Standard'")
    _safe_add_column(conn, "bank_soal", "gambar_pertanyaan", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_a", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_b", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_c", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_d", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_e", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "kunci_jawaban", "TEXT DEFAULT 'A'")
    _safe_add_column(conn, "bank_soal", "skor_a", "INTEGER DEFAULT 0")
    _safe_add_column(conn, "bank_soal", "skor_b", "INTEGER DEFAULT 0")
    _safe_add_column(conn, "bank_soal", "skor_c", "INTEGER DEFAULT 0")
    _safe_add_column(conn, "bank_soal", "skor_d", "INTEGER DEFAULT 0")
    _safe_add_column(conn, "bank_soal", "skor_e", "INTEGER DEFAULT 0")
    _safe_add_column(conn, "bank_soal", "pembahasan", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "gambar_pembahasan", "TEXT DEFAULT ''")
    _safe_add_column(conn, "bank_soal", "created_at", "TEXT DEFAULT CURRENT_TIMESTAMP")

    # 7. Tabel Riwayat Ujian
    conn.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_nama TEXT DEFAULT 'Simulasi SKD',
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            skor_twk INTEGER DEFAULT 0,
            skor_tiu INTEGER DEFAULT 0,
            skor_tkp INTEGER DEFAULT 0,
            skor_total INTEGER DEFAULT 0,
            status_lulus TEXT DEFAULT 'Belum Lulus PG',
            durasi_detik INTEGER DEFAULT 0,
            detail_json TEXT DEFAULT '{}',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    _safe_add_column(conn, "riwayat_ujian", "detail_json", "TEXT DEFAULT '{}'")
    _safe_add_column(conn, "riwayat_ujian", "tingkat_kesulitan", "TEXT DEFAULT 'Basic / Standard'")

    # 8. Tabel Riwayat Soal User (Anti-Duplikasi Antar Sesi)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_soal_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            soal_id INTEGER NOT NULL,
            used_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 9. Tabel Berita & Pengumuman
    conn.execute("""
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipe TEXT DEFAULT 'Berita',
            judul TEXT NOT NULL,
            isi TEXT NOT NULL,
            status TEXT DEFAULT 'Publik',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 10. Tabel Data Induk Sistem
    conn.execute("""
        CREATE TABLE IF NOT EXISTS master_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kunci TEXT UNIQUE NOT NULL,
            nilai TEXT NOT NULL,
            keterangan TEXT DEFAULT ''
        )
    """)

    # 11. Tabel Sesi Aktif Multi-Perangkat (Maksimal 2 Perangkat Bersamaan)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS active_sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            last_seen TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    _safe_add_column(conn, "active_sessions", "device_info", "TEXT DEFAULT 'Web Browser'")
    _safe_add_column(conn, "active_sessions", "last_seen", "TEXT DEFAULT ''")

    # Auto-Seed & Auto-Sinkron Password Admin Default
    # CATATAN PEMELIHARAAN: Setelah berhasil login, Anda dapat menonaktifkan/mengomentari
    # blok UPDATE di bawah ini apabila ingin mengganti password Admin secara permanen dari panel.
    conn.execute(
        """
        INSERT OR IGNORE INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi)
        VALUES (?, ?, ?, ?, 'Admin', 'Semua Paket', 'Aktif')
        """,
        (DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL.lower().strip(), PAYMENT_WA, DEFAULT_ADMIN_PASS.strip()),
    )
    conn.execute(
        """
        UPDATE users
        SET password = ?, role = 'Admin', status_verifikasi = 'Aktif'
        WHERE LOWER(TRIM(email)) = LOWER(TRIM(?))
        """,
        (DEFAULT_ADMIN_PASS.strip(), DEFAULT_ADMIN_EMAIL.lower().strip()),
    )

    # Seed Paket Try Out Default jika kosong
    if conn.execute("SELECT COUNT(*) FROM paket_tryout").fetchone()[0] == 0:
        conn.executemany(
            """
            INSERT INTO paket_tryout (kode_paket, nama_paket, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi, aktif)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            [
                ("PKT-BASIC", "Paket Basic / Standard", "Basic / Standard", 3, 110, 100, 49000, "3x Try Out SKD CAT BKN Lengkap + Analisis Skor."),
                ("PKT-INTER", "Paket Intermediate", "Intermediate", 5, 110, 100, 89000, "5x Try Out SKD Menengah + Pembahasan Mendalam."),
                ("PKT-HOTS", "Paket Premium HOTS & FR", "HOTS & FR", 10, 110, 100, 149000, "10x Try Out HOTS & FR 2026 + Analisis Presisi."),
            ],
        )

    # Seed Master Settings jika kosong
    if conn.execute("SELECT COUNT(*) FROM master_settings").fetchone()[0] == 0:
        conn.executemany(
            "INSERT OR IGNORE INTO master_settings (kunci, nilai, keterangan) VALUES (?, ?, ?)",
            [
                ("PG_TWK", "65", "Passing Grade TWK Resmi BKN"),
                ("PG_TIU", "80", "Passing Grade TIU Resmi BKN"),
                ("PG_TKP", "166", "Passing Grade TKP Resmi BKN"),
                ("MAX_DEVICE_LOGIN", "2", "Maksimal perangkat login bersamaan per akun"),
            ],
        )

    commit_and_close(conn)


# ------------------------------------------------------------------------------
# MANAJEMEN GAMBAR BLOB (PERMANEN DI SQLITE)
# ------------------------------------------------------------------------------
def save_question_image(file_bytes: bytes, filename: str = "img.png", mime_type: str = "image/png") -> str:
    """Menyimpan bytes gambar ke tabel bank_soal_media dan mengembalikan URI dbmedia://<id>."""
    if not file_bytes:
        return ""
    media_id = uuid.uuid4().hex
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO bank_soal_media (media_id, filename, mime_type, data) VALUES (?, ?, ?, ?)",
        (media_id, filename, mime_type, file_bytes),
    )
    commit_and_close(conn)
    return f"dbmedia://{media_id}"


def load_question_image(ref: str) -> Optional[bytes]:
    """Membaca bytes gambar dari URI dbmedia://<id>."""
    if not ref or not str(ref).startswith("dbmedia://"):
        return None
    media_id = str(ref).replace("dbmedia://", "").strip()
    conn = get_db_connection()
    row = conn.execute("SELECT data FROM bank_soal_media WHERE media_id=?", (media_id,)).fetchone()
    conn.close()
    return row["data"] if row else None


# ------------------------------------------------------------------------------
# MANAJEMEN SESI MULTI-PERANGKAT (KEBAL SKEMA DB LAMA)
# ------------------------------------------------------------------------------
def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser") -> Tuple[bool, str]:
    """Membatasi 1 akun member hanya bisa login maksimal 2 perangkat bersamaan (kebal skema DB lama)."""
    conn = get_db_connection()
    now = datetime.now()
    cutoff = (now - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    token = uuid.uuid4().hex
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")

    def _rebuild_active_sessions() -> None:
        conn.execute("DROP TABLE IF EXISTS active_sessions")
        conn.execute("""
            CREATE TABLE active_sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                device_info TEXT DEFAULT 'Web Browser',
                last_seen TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

    try:
        conn.execute(
            "DELETE FROM active_sessions WHERE last_seen < ? OR last_seen IS NULL OR last_seen = ''",
            (cutoff,),
        )
        active_rows = conn.execute("SELECT token FROM active_sessions WHERE user_id=?", (user_id,)).fetchall()
    except sqlite3.OperationalError:
        _rebuild_active_sessions()
        active_rows = []

    if len(active_rows) >= max_devices:
        conn.close()
        return False, f"Akun ini sudah aktif di {max_devices} perangkat sekaligus. Silakan keluar dari salah satu perangkat terlebih dahulu."

    try:
        conn.execute(
            "INSERT INTO active_sessions (token, user_id, device_info, last_seen) VALUES (?, ?, ?, ?)",
            (token, user_id, device_info, now_str),
        )
    except sqlite3.OperationalError:
        _rebuild_active_sessions()
        conn.execute(
            "INSERT INTO active_sessions (token, user_id, device_info, last_seen) VALUES (?, ?, ?, ?)",
            (token, user_id, device_info, now_str),
        )

    commit_and_close(conn)
    return True, token


def release_device_session(token: str) -> None:
    """Menghapus sesi perangkat saat pengguna logout."""
    if not token:
        return
    conn = get_db_connection()
    try:
        conn.execute("DELETE FROM active_sessions WHERE token=?", (token,))
        commit_and_close(conn)
    except sqlite3.OperationalError:
        conn.close()


# ------------------------------------------------------------------------------
# PENGACAKAN SOAL RANDOM & ANTI-DUPLIKASI ANTAR SESI
# ------------------------------------------------------------------------------
def get_used_question_ids(user_id: int) -> List[int]:
    """Mengambil daftar ID soal yang pernah dikerjakan oleh member."""
    conn = get_db_connection()
    rows = conn.execute("SELECT DISTINCT soal_id FROM riwayat_soal_user WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return [r["soal_id"] for r in rows]


def mark_questions_used(user_id: int, soal_ids: List[int]) -> None:
    """Menandai daftar ID soal telah digunakan oleh member."""
    if not soal_ids:
        return
    conn = get_db_connection()
    conn.executemany(
        "INSERT INTO riwayat_soal_user (user_id, soal_id) VALUES (?, ?)",
        [(user_id, sid) for sid in soal_ids],
    )
    commit_and_close(conn)


def fetch_exam_questions(
    jumlah_soal: int = 110,
    tingkat_kesulitan: Optional[str] = None,
    user_id: Optional[int] = None,
) -> List[Dict]:
    """Mengambil soal acak dengan filter tingkat kesulitan ketat & anti-duplikasi antar sesi."""
    conn = get_db_connection()
    if tingkat_kesulitan and tingkat_kesulitan.strip() not in ("", "Semua Paket", "Semua"):
        rows = conn.execute(
            "SELECT * FROM bank_soal WHERE LOWER(TRIM(tingkat_kesulitan)) = LOWER(TRIM(?))",
            (tingkat_kesulitan.strip(),),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM bank_soal").fetchall()
    conn.close()

    all_q = [dict(r) for r in rows]
    if not all_q:
        return []

    used_ids = set(get_used_question_ids(user_id)) if user_id else set()
    fresh_q = [q for q in all_q if q["id"] not in used_ids]
    random.shuffle(fresh_q)

    if len(fresh_q) >= jumlah_soal:
        return fresh_q[:jumlah_soal]

    # Jika soal baru kurang, lengkapi dengan sisa soal yang diacak
    remaining = [q for q in all_q if q["id"] in used_ids]
    random.shuffle(remaining)
    return (fresh_q + remaining)[:jumlah_soal]
