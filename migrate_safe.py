# -*- coding: utf-8 -*-
"""
migrate_safe.py
Skrip Pembaruan Sistem (Safe Schema Migration) Tanpa Mengganggu Data yang Sudah Masuk.
1. Membuat cadangan (backup) otomatis database SQLite sebelum melakukan perubahan.
2. Menambahkan tabel/kolom baru secara non-destruktif (IF NOT EXISTS / ALTER TABLE).
3. Tidak pernah menghapus atau menimpa data member, riwayat ujian, bank soal, paket, maupun berita.
"""

import os
import shutil
import sqlite3
from datetime import datetime

DB_PATH = os.environ.get("CPNS_DB_PATH", "sahabat_cpns_2026.db")
BACKUP_DIR = "backups_otomatis"


def safe_migrate():
    if os.path.exists(DB_PATH):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(BACKUP_DIR, f"backup_sebelum_update_{ts}.db")
        shutil.copy2(DB_PATH, backup_file)
        print(f"✅ Backup otomatis berhasil dibuat: {backup_file}")
    else:
        print("ℹ️ Database belum ada, akan dibuat baru secara otomatis.")

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Pastikan seluruh kolom tambahan ada tanpa menghapus data lama
    cur.execute("PRAGMA table_info(users)")
    existing_user_cols = {row[1] for row in cur.fetchall()}
    add_user_cols = {
        "mode_waktu_cat": "TEXT DEFAULT 'Reguler (100 Menit SKD / 90 Menit SKB)'",
        "jenis_formasi": "TEXT DEFAULT 'Umum'",
        "reset_otp": "TEXT DEFAULT ''",
        "reset_otp_exp": "TEXT DEFAULT ''",
    }
    for col_name, col_def in add_user_cols.items():
        if existing_user_cols and col_name not in existing_user_cols:
            cur.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}")
            print(f"➕ Kolom baru ditambahkan pada tabel users: {col_name}")

    conn.commit()
    conn.close()

    # Panggil init_db() jika tersedia di direktori yang sama untuk memastikan tabel master lengkap
    try:
        from database import init_db
        init_db()
        print("✅ Sinkronisasi tabel & akun Admin Utama selesai tanpa mengganggu data lama.")
    except ImportError:
        print("✅ Migrasi skema selesai.")


if __name__ == "__main__":
    safe_migrate()
