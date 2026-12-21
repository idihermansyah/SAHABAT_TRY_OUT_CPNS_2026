# -*- coding: utf-8 -*-
"""
database.py
Manajemen database SQLite mode WAL agar seluruh input tersimpan permanen.
"""
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "sahabat_cpns_2026.db")


def get_connection():
    """Membuka koneksi SQLite dengan WAL mode dan row factory dict-like."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def commit_and_close(conn: sqlite3.Connection):
    """Memastikan setiap transaksi langsung di-commit dan di-checkpoint ke disk."""
    try:
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    finally:
        conn.close()


def init_db():
    """Membuat tabel inti jika belum tersedia."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT UNIQUE,
            role TEXT DEFAULT 'SKD Reguler',
            kode_paket_terpilih TEXT DEFAULT 'PKT-SKD-110',
            status TEXT DEFAULT 'Menunggu Verifikasi'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS paket_tryout (
            id TEXT PRIMARY KEY,
            nama_paket TEXT NOT NULL,
            kategori TEXT DEFAULT 'SKD',
            jumlah_soal INTEGER DEFAULT 110,
            jumlah_simulasi INTEGER DEFAULT 5,
            status TEXT DEFAULT 'Aktif'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategori TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Intermediate',
            pertanyaan TEXT NOT NULL,
            opsi_a TEXT,
            opsi_b TEXT,
            opsi_c TEXT,
            opsi_d TEXT,
            opsi_e TEXT
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul TEXT NOT NULL,
            kategori TEXT DEFAULT 'Pengumuman',
            status TEXT DEFAULT 'Publish'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS master_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            grup TEXT NOT NULL,
            nama_setting TEXT NOT NULL,
            status TEXT DEFAULT 'Aktif'
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            kode_paket TEXT,
            skor_total INTEGER,
            waktu_selesai TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    commit_and_close(conn)


def ensure_db_persisted_stats():
    """Mengembalikan ringkasan jumlah baris pada seluruh tabel inti."""
    init_db()
    conn = get_connection()
    stats = {}
    for tbl in ["users", "paket_tryout", "bank_soal", "berita_pengumuman", "master_settings", "riwayat_ujian"]:
        stats[tbl] = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    conn.close()
    return stats
