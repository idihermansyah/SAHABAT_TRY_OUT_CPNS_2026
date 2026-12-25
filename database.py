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


def _ensure_table_schema(conn: sqlite3.Connection, table: str, create_sql: str, required_cols: Dict[str, str]) -> None:
    """Memastikan tabel ada dan seluruh kolom wajib tersedia pada database lama."""
    conn.execute(create_sql)
    existing_cols = {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    for col, col_def in required_cols.items():
        if col not in existing_cols:
            try:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")
            except sqlite3.OperationalError:
                pass


def safe_read_sql(query: str, conn: sqlite3.Connection, params=None):
    """Membaca query SQL ke DataFrame pandas secara aman tanpa crash OperationalError."""
    import pandas as pd
    try:
        return pd.read_sql_query(query, conn, params=params)
    except Exception:
        try:
            init_db()
            return pd.read_sql_query(query, conn, params=params)
        except Exception:
            return pd.DataFrame()


def init_db() -> None:
    """Inisialisasi seluruh tabel, migrasi skema lama, dan auto-sinkron Admin default."""
    conn = get_db_connection()

    # 1. Tabel Users (Member, Operator, Admin)
    _ensure_table_schema(
        conn,
        "users",
        """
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
        """,
        {
            "no_wa": "TEXT DEFAULT ''",
            "role": "TEXT DEFAULT 'Member'",
            "paket_pilihan": "TEXT DEFAULT 'Basic / Standard'",
            "status_verifikasi": "TEXT DEFAULT 'Menunggu Verifikasi'",
            "otp_code": "TEXT DEFAULT ''",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 2. Tabel Paket Try Out
    _ensure_table_schema(
        conn,
        "paket_tryout",
        """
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
        """,
        {
            "tingkat_kesulitan": "TEXT DEFAULT 'Basic / Standard'",
            "jumlah_tryout": "INTEGER DEFAULT 1",
            "jumlah_soal": "INTEGER DEFAULT 110",
            "durasi_menit": "INTEGER DEFAULT 100",
            "harga": "INTEGER DEFAULT 0",
            "deskripsi": "TEXT DEFAULT ''",
            "aktif": "INTEGER DEFAULT 1",
        },
    )

    # 9. Tabel Berita & Pengumuman
    _ensure_table_schema(
        conn,
        "berita_pengumuman",
        """
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipe TEXT DEFAULT 'Berita',
            judul TEXT NOT NULL,
            isi TEXT NOT NULL,
            status TEXT DEFAULT 'Publik',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "tipe": "TEXT DEFAULT 'Berita'",
            "judul": "TEXT DEFAULT ''",
            "isi": "TEXT DEFAULT ''",
            "status": "TEXT DEFAULT 'Publik'",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 10. Tabel Data Induk Sistem
    _ensure_table_schema(
        conn,
        "master_settings",
        """
        CREATE TABLE IF NOT EXISTS master_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kunci TEXT UNIQUE NOT NULL,
            nilai TEXT NOT NULL,
            keterangan TEXT DEFAULT ''
        )
        """,
        {
            "kunci": "TEXT DEFAULT ''",
            "nilai": "TEXT DEFAULT ''",
            "keterangan": "TEXT DEFAULT ''",
        },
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
