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

    # 3. Tabel Bank Soal
    _ensure_table_schema(
        conn,
        "bank_soal",
        """
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategori TEXT DEFAULT 'TWK',
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            pertanyaan TEXT DEFAULT '',
            gambar_pertanyaan TEXT DEFAULT '',
            opsi_a TEXT DEFAULT '',
            opsi_b TEXT DEFAULT '',
            opsi_c TEXT DEFAULT '',
            opsi_d TEXT DEFAULT '',
            opsi_e TEXT DEFAULT '',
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
            gambar_pembahasan TEXT DEFAULT ''
        )
        """,
        {
            "kategori": "TEXT DEFAULT 'TWK'",
            "tingkat_kesulitan": "TEXT DEFAULT 'Basic / Standard'",
            "pertanyaan": "TEXT DEFAULT ''",
            "gambar_pertanyaan": "TEXT DEFAULT ''",
            "opsi_a": "TEXT DEFAULT ''",
            "opsi_b": "TEXT DEFAULT ''",
            "opsi_c": "TEXT DEFAULT ''",
            "opsi_d": "TEXT DEFAULT ''",
            "opsi_e": "TEXT DEFAULT ''",
            "gambar_a": "TEXT DEFAULT ''",
            "gambar_b": "TEXT DEFAULT ''",
            "gambar_c": "TEXT DEFAULT ''",
            "gambar_d": "TEXT DEFAULT ''",
            "gambar_e": "TEXT DEFAULT ''",
            "kunci_jawaban": "TEXT DEFAULT 'A'",
            "skor_a": "INTEGER DEFAULT 0",
            "skor_b": "INTEGER DEFAULT 0",
            "skor_c": "INTEGER DEFAULT 0",
            "skor_d": "INTEGER DEFAULT 0",
            "skor_e": "INTEGER DEFAULT 0",
            "pembahasan": "TEXT DEFAULT ''",
            "gambar_pembahasan": "TEXT DEFAULT ''",
        },
    )

    # 4. Tabel Media Gambar BLOB Permanen
    _ensure_table_schema(
        conn,
        "bank_soal_media",
        """
        CREATE TABLE IF NOT EXISTS bank_soal_media (
            media_id TEXT PRIMARY KEY,
            filename TEXT DEFAULT 'img.png',
            mime_type TEXT DEFAULT 'image/png',
            data BLOB NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "filename": "TEXT DEFAULT 'img.png'",
            "mime_type": "TEXT DEFAULT 'image/png'",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 5. Tabel Pesanan Paket (Pembayaran & Verifikasi)
    _ensure_table_schema(
        conn,
        "pesanan_paket",
        """
        CREATE TABLE IF NOT EXISTS pesanan_paket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_id INTEGER NOT NULL,
            nominal INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Menunggu Verifikasi',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "nominal": "INTEGER DEFAULT 0",
            "status": "TEXT DEFAULT 'Menunggu Verifikasi'",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 6. Tabel Multi-Paket Aktif Member
    _ensure_table_schema(
        conn,
        "member_paket_aktif",
        """
        CREATE TABLE IF NOT EXISTS member_paket_aktif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_id INTEGER NOT NULL,
            kuota_total INTEGER DEFAULT 1,
            kuota_terpakai INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Aktif',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "kuota_total": "INTEGER DEFAULT 1",
            "kuota_terpakai": "INTEGER DEFAULT 0",
            "status": "TEXT DEFAULT 'Aktif'",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 7. Tabel Riwayat Ujian CAT
    _ensure_table_schema(
        conn,
        "riwayat_ujian",
        """
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            paket_nama TEXT DEFAULT '',
            tingkat_kesulitan TEXT DEFAULT '',
            skor_twk INTEGER DEFAULT 0,
            skor_tiu INTEGER DEFAULT 0,
            skor_tkp INTEGER DEFAULT 0,
            skor_total INTEGER DEFAULT 0,
            status_lulus TEXT DEFAULT '',
            durasi_detik INTEGER DEFAULT 0,
            detail_json TEXT DEFAULT '{}',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "paket_nama": "TEXT DEFAULT ''",
            "tingkat_kesulitan": "TEXT DEFAULT ''",
            "skor_twk": "INTEGER DEFAULT 0",
            "skor_tiu": "INTEGER DEFAULT 0",
            "skor_tkp": "INTEGER DEFAULT 0",
            "skor_total": "INTEGER DEFAULT 0",
            "status_lulus": "TEXT DEFAULT ''",
            "durasi_detik": "INTEGER DEFAULT 0",
            "detail_json": "TEXT DEFAULT '{}'",
            "created_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    # 8. Tabel Riwayat Soal User (Anti-Duplikasi Antar Sesi)
    _ensure_table_schema(
        conn,
        "riwayat_soal_user",
        """
        CREATE TABLE IF NOT EXISTS riwayat_soal_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            soal_id INTEGER NOT NULL,
            used_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "used_at": "TEXT DEFAULT CURRENT_TIMESTAMP",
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

    # Auto-Seed & Sinkron Akun Admin Default
    existing_admin = conn.execute(
        "SELECT id FROM users WHERE LOWER(TRIM(email)) = LOWER(TRIM(?))",
        (DEFAULT_ADMIN_EMAIL,),
    ).fetchone()
    if not existing_admin:
        conn.execute(
            """
            INSERT INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi)
            VALUES (?, ?, ?, ?, 'Admin', 'HOTS & FR', 'Aktif')
            """,
            (DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL.lower(), PAYMENT_WA, DEFAULT_ADMIN_PASS),
        )
    else:
        conn.execute(
            "UPDATE users SET password=?, role='Admin', status_verifikasi='Aktif' WHERE id=?",
            (DEFAULT_ADMIN_PASS, existing_admin["id"]),
        )

    # 11. Tabel Sesi Perangkat Aktif (Maksimal 2 Perangkat Bersamaan)
    _ensure_table_schema(
        conn,
        "active_sessions",
        """
        CREATE TABLE IF NOT EXISTS active_sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            last_seen TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """,
        {
            "user_id": "INTEGER NOT NULL DEFAULT 0",
            "device_info": "TEXT DEFAULT 'Web Browser'",
            "last_seen": "TEXT DEFAULT CURRENT_TIMESTAMP",
        },
    )

    commit_and_close(conn)


# ------------------------------------------------------------------------------
# PENYIMPANAN & PEMUATAN GAMBAR BLOB PERMANEN (BANK SOAL MEDIA)
# ------------------------------------------------------------------------------
def save_question_image(file_bytes: bytes, filename: str = "img.png", mime_type: str = "image/png") -> str:
    """Menyimpan gambar ke tabel bank_soal_media sebagai BLOB permanen dan mengembalikan URI dbmedia://."""
    if not file_bytes:
        return ""
    media_id = uuid.uuid4().hex
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO bank_soal_media (media_id, filename, mime_type, data) VALUES (?, ?, ?, ?)",
        (media_id, filename or "img.png", mime_type or "image/png", sqlite3.Binary(file_bytes)),
    )
    commit_and_close(conn)
    return f"dbmedia://{media_id}"


def load_question_image(ref: str) -> Optional[bytes]:
    """Memuat bytes gambar dari database berdasarkan referensi dbmedia://<media_id>."""
    if not ref or not isinstance(ref, str):
        return None
    ref = ref.strip()
    if ref.startswith("dbmedia://"):
        media_id = ref.replace("dbmedia://", "", 1).strip()
        conn = get_db_connection()
        row = conn.execute("SELECT data FROM bank_soal_media WHERE media_id=?", (media_id,)).fetchone()
        conn.close()
        return bytes(row["data"]) if row and row["data"] is not None else None
    return None


# ------------------------------------------------------------------------------
# MANAJEMEN SESI MULTI-PERANGKAT (MAKSIMAL 2 PERANGKAT BERSAMAAN)
# ------------------------------------------------------------------------------
def _rebuild_active_sessions(conn: sqlite3.Connection) -> None:
    """Membangun ulang tabel active_sessions jika skema lama bentrok tanpa menyentuh tabel lain."""
    conn.execute("DROP TABLE IF EXISTS active_sessions")
    conn.execute(
        """
        CREATE TABLE active_sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            last_seen TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser") -> Tuple[bool, str]:
    """Mendaftarkan sesi login perangkat baru (maksimal 2 perangkat aktif bersamaan per akun)."""
    conn = get_db_connection()
    now = datetime.utcnow()
    cutoff = (now - timedelta(hours=24)).isoformat()
    now_str = now.isoformat()
    token = uuid.uuid4().hex

    try:
        conn.execute(
            "DELETE FROM active_sessions WHERE last_seen < ? OR last_seen IS NULL OR last_seen = ''",
            (cutoff,),
        )
        active_count = conn.execute(
            "SELECT COUNT(*) FROM active_sessions WHERE user_id=?",
            (user_id,),
        ).fetchone()[0]
        if active_count >= max_devices:
            conn.close()
            return (
                False,
                f"Login ditolak: Akun ini sudah aktif di {max_devices} perangkat sekaligus. "
                "Silakan logout dari salah satu perangkat terlebih dahulu.",
            )
        conn.execute(
            "INSERT INTO active_sessions (token, user_id, device_info, last_seen) VALUES (?, ?, ?, ?)",
            (token, user_id, device_info, now_str),
        )
        commit_and_close(conn)
        return True, token
    except sqlite3.OperationalError:
        _rebuild_active_sessions(conn)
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
