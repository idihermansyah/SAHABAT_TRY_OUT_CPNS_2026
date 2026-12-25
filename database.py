# database.py — SQLite WAL Mode, Media BLOB, Migrasi Aman, Multi-Paket, & 2-Device Limit

import os
import uuid
import sqlite3
import random
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Tuple

from config_regulasi import (
    DEFAULT_ADMIN_EMAIL,
    DEFAULT_ADMIN_PASS,
    DEFAULT_ADMIN_NAME,
    PAYMENT_WA,
    DEFAULT_BANK_1,
    DEFAULT_BANK_2,
)

DB_PATH = os.environ.get("SAHABAT_CPNS_DB", "sahabat_cpns_2026.db")
UPLOAD_DIR = os.environ.get("SAHABAT_CPNS_UPLOAD", "uploads_soal")
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_db_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def commit_and_close(conn: sqlite3.Connection):
    conn.commit()
    conn.close()


def _safe_add_column(conn: sqlite3.Connection, table: str, col: str, col_def: str):
    cols = [r["name"] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()]
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")


def init_db():
    conn = get_db_connection()

    # 1. Users (Admin, Operator, Member)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            no_wa TEXT DEFAULT '',
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Member',
            paket_pilihan TEXT DEFAULT 'Paket Gratis',
            status_verifikasi TEXT DEFAULT 'Menunggu Verifikasi',
            otp_code TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)
    for col_name, col_def in [
        ("nama", "TEXT DEFAULT ''"),
        ("no_wa", "TEXT DEFAULT ''"),
        ("password", "TEXT DEFAULT ''"),
        ("role", "TEXT DEFAULT 'Member'"),
        ("paket_pilihan", "TEXT DEFAULT 'Paket Gratis'"),
        ("status_verifikasi", "TEXT DEFAULT 'Menunggu Verifikasi'"),
        ("otp_code", "TEXT DEFAULT ''"),
        ("created_at", "TEXT DEFAULT ''"),
    ]:
        _safe_add_column(conn, "users", col_name, col_def)

    # 2. Paket Try Out
    conn.execute("""
        CREATE TABLE IF NOT EXISTS paket_tryout (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_paket TEXT UNIQUE NOT NULL,
            nama_paket TEXT NOT NULL,
            label_ruang TEXT DEFAULT 'Ruang Try Out Member — SKD 110 Butir',
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            jumlah_tryout INTEGER DEFAULT 1,
            jumlah_soal INTEGER DEFAULT 110,
            durasi_menit INTEGER DEFAULT 100,
            harga INTEGER DEFAULT 0,
            deskripsi TEXT DEFAULT '',
            status_aktif INTEGER DEFAULT 1
        )
    """)
    for col_name, col_def in [
        ("label_ruang", "TEXT DEFAULT 'Ruang Try Out Member — SKD 110 Butir'"),
        ("tingkat_kesulitan", "TEXT DEFAULT 'Basic / Standard'"),
        ("jumlah_tryout", "INTEGER DEFAULT 1"),
        ("jumlah_soal", "INTEGER DEFAULT 110"),
        ("durasi_menit", "INTEGER DEFAULT 100"),
        ("harga", "INTEGER DEFAULT 0"),
        ("deskripsi", "TEXT DEFAULT ''"),
        ("status_aktif", "INTEGER DEFAULT 1"),
    ]:
        _safe_add_column(conn, "paket_tryout", col_name, col_def)

    # 3. Member Paket Aktif (Multi-Paket tanpa menghapus paket lama)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS member_paket_aktif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nama_paket TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            kuota_tryout INTEGER DEFAULT 1,
            terpakai INTEGER DEFAULT 0,
            durasi_menit INTEGER DEFAULT 100,
            jumlah_soal INTEGER DEFAULT 110,
            status TEXT DEFAULT 'Aktif',
            aktif_sejak TEXT DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # 4. Pesanan Paket Baru (Upgrade / Tambah Paket oleh Member)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pesanan_paket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nama_member TEXT NOT NULL,
            email_member TEXT NOT NULL,
            nama_paket TEXT NOT NULL,
            harga INTEGER DEFAULT 0,
            metode_bayar TEXT DEFAULT 'Transfer Bank',
            bukti_ref TEXT DEFAULT '',
            status TEXT DEFAULT 'Menunggu Verifikasi',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 5. Bank Soal (dengan dukungan gambar Pertanyaan, Opsi A-E, dan Penjelasan)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pilihan_paket TEXT DEFAULT 'Semua Paket',
            kategori TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            pertanyaan TEXT NOT NULL,
            gambar_pertanyaan TEXT DEFAULT '',
            opsi_a TEXT DEFAULT '',
            gambar_opsi_a TEXT DEFAULT '',
            opsi_b TEXT DEFAULT '',
            gambar_opsi_b TEXT DEFAULT '',
            opsi_c TEXT DEFAULT '',
            gambar_opsi_c TEXT DEFAULT '',
            opsi_d TEXT DEFAULT '',
            gambar_opsi_d TEXT DEFAULT '',
            opsi_e TEXT DEFAULT '',
            gambar_opsi_e TEXT DEFAULT '',
            kunci TEXT DEFAULT 'A',
            bobot_nilai TEXT DEFAULT '5',
            penjelasan TEXT DEFAULT '',
            gambar_penjelasan TEXT DEFAULT ''
        )
    """)
    for c_img in [
        "gambar_pertanyaan",
        "gambar_opsi_a",
        "gambar_opsi_b",
        "gambar_opsi_c",
        "gambar_opsi_d",
        "gambar_opsi_e",
        "gambar_penjelasan",
    ]:
        _safe_add_column(conn, "bank_soal", c_img, "TEXT DEFAULT ''")

    # 6. Media BLOB Permanen (tidak pernah hilang saat redeploy/update)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal_media (
            id TEXT PRIMARY KEY,
            filename TEXT NOT NULL,
            mime_type TEXT DEFAULT 'image/png',
            data BLOB NOT NULL,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 7. Riwayat Soal User (Anti-Duplikasi Antar Sesi Try Out)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_soal_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            soal_id INTEGER NOT NULL,
            sesi_id TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 8. Riwayat Ujian (Skor & Hasil CAT)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nama_peserta TEXT NOT NULL,
            paket_label TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            skor_twk REAL DEFAULT 0,
            skor_tiu REAL DEFAULT 0,
            skor_tkp REAL DEFAULT 0,
            skor_total REAL DEFAULT 0,
            status_lulus TEXT DEFAULT 'BELUM LULUS',
            benar_twk INTEGER DEFAULT 0,
            salah_twk INTEGER DEFAULT 0,
            kosong_twk INTEGER DEFAULT 0,
            benar_tiu INTEGER DEFAULT 0,
            salah_tiu INTEGER DEFAULT 0,
            kosong_tiu INTEGER DEFAULT 0,
            benar_tkp INTEGER DEFAULT 0,
            kosong_tkp INTEGER DEFAULT 0,
            selesai_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 9. Active Sessions (Pembatasan Login Maksimal 2 Perangkat Bersamaan)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS active_sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            last_seen TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)
    for col_name, col_def in [
        ("token", "TEXT DEFAULT ''"),
        ("user_id", "INTEGER DEFAULT 0"),
        ("device_info", "TEXT DEFAULT 'Web Browser'"),
        ("last_seen", "TEXT DEFAULT ''"),
    ]:
        _safe_add_column(conn, "active_sessions", col_name, col_def)

    # 10. Berita & Pengumuman
    conn.execute("""
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kategori TEXT DEFAULT 'Berita',
            judul TEXT NOT NULL,
            isi TEXT NOT NULL,
            status TEXT DEFAULT 'Aktif',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 11. Pembayaran & Verifikasi
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pembayaran_verifikasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER DEFAULT 0,
            nama_pembayar TEXT NOT NULL,
            email TEXT DEFAULT '',
            paket TEXT DEFAULT '',
            nominal INTEGER DEFAULT 0,
            bank_tujuan TEXT DEFAULT 'BRI',
            status TEXT DEFAULT 'Menunggu Verifikasi',
            catatan TEXT DEFAULT '',
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)

    # 12. Master Settings
    conn.execute("""
        CREATE TABLE IF NOT EXISTS master_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL,
            keterangan TEXT DEFAULT ''
        )
    """)

    # Seed Admin Default
    conn.execute(
        """
        INSERT OR IGNORE INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi)
        VALUES (?, ?, ?, ?, 'Admin', 'Admin Sistem', 'Terverifikasi')
        """,
        (DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL.lower().strip(), PAYMENT_WA, DEFAULT_ADMIN_PASS.strip()),
    )

    # Auto-Sinkron Password & Status Admin Default (mengatasi database lama)
    conn.execute(
        """
        UPDATE users
        SET password = ?, role = 'Admin', status_verifikasi = 'Terverifikasi'
        WHERE LOWER(TRIM(email)) = LOWER(TRIM(?))
        """,
        (DEFAULT_ADMIN_PASS.strip(), DEFAULT_ADMIN_EMAIL.lower().strip()),
    )

    # Seed Master Settings Pembayaran Resmi
    defaults = [
        ("PAYMENT_BANK_1", DEFAULT_BANK_1, "Rekening Utama BRI"),
        ("PAYMENT_BANK_2", DEFAULT_BANK_2, "Rekening Utama BSI"),
        ("PAYMENT_WA", PAYMENT_WA, "Nomor WhatsApp Verifikasi Admin"),
        ("MAX_DEVICES_PER_USER", "2", "Batas Login Perangkat Bersamaan"),
    ]
    for k, v, ket in defaults:
        conn.execute(
            "INSERT OR IGNORE INTO master_settings (setting_key, setting_value, keterangan) VALUES (?, ?, ?)",
            (k, v, ket),
        )

    # Seed Paket Try Out Default jika kosong
    if conn.execute("SELECT COUNT(*) FROM paket_tryout").fetchone()[0] == 0:
        paket_seed = [
            ("PKT-GRATIS", "Paket Gratis", "Ruang Try Out Member — SKD 110 Butir", "Basic / Standard", 1, 110, 100, 0, "Akses simulasi SKD dasar 1x."),
            ("PKT-PREM", "Paket Premium", "Ruang Try Out Member — SKD 110 Butir", "Intermediate", 5, 110, 100, 75000, "5x Try Out SKD level Intermediate + Analisis."),
            ("PKT-GOLD", "Paket Gold", "Ruang Try Out Member — SKD 110 Butir", "HOTS & FR", 10, 110, 100, 150000, "10x Try Out SKD level HOTS & FR + Pembahasan Lengkap."),
        ]
        conn.executemany(
            """
            INSERT INTO paket_tryout (kode_paket, nama_paket, label_ruang, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            paket_seed,
        )

    # Seed Berita Default jika kosong
    if conn.execute("SELECT COUNT(*) FROM berita_pengumuman").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO berita_pengumuman (kategori, judul, isi) VALUES (?, ?, ?)",
            [
                ("Berita", "Pembukaan Simulasi Akbar SKD CPNS 2026", "Selamat datang di Sahabat Try Out CPNS 2026. Nikmati sistem CAT BKN terbaru dengan pengacakan soal otomatis."),
                ("Pengumuman", "Prosedur Verifikasi Akun Member", "Member Paket Premium & Gold wajib melakukan konfirmasi transfer ke WhatsApp Admin 0857-6822-9932 untuk aktivasi akun."),
            ],
        )

    # Seed contoh Bank Soal minimal agar Simulasi Kilat langsung jalan
    if conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0] == 0:
        sample_q = []
        for i in range(1, 5):
            sample_q.append(("Semua Paket", "TWK", "Basic / Standard", f"Contoh soal TWK #{i}: Pancasila sebagai dasar negara Indonesia tercantum dalam Pembukaan UUD 1945 alinea ke...", "", "Pertama", "", "Kedua", "", "Ketiga", "", "Keempat", "", "Kelima", "", "D", "5", "Pancasila tercantum dalam alinea keempat Pembukaan UUD 1945.", ""))
        for i in range(1, 4):
            sample_q.append(("Semua Paket", "TIU", "Basic / Standard", f"Contoh soal TIU #{i}: Hasil dari {i * 12} + {i * 8} adalah...", "", str(i * 18), "", str(i * 20), "", str(i * 22), "", str(i * 24), "", str(i * 25), "", "B", "5", f"{i*12} + {i*8} = {i*20}.", ""))
        for i in range(1, 4):
            sample_q.append(("Semua Paket", "TKP", "Basic / Standard", f"Contoh soal TKP #{i}: Saat menghadapi rekan kerja yang kesulitan memahami sistem baru, sikap Anda adalah...", "", "Membiarkannya belajar sendiri", "", "Melaporkannya ke atasan", "", "Membantu menjelaskan dengan sabar", "", "Menyuruhnya membaca manual", "", "Menghindar agar tidak repot", "", "C", "A:2,B:1,C:5,D:3,E:1", "Membantu rekan kerja menunjukkan kolaborasi dan pelayanan yang baik (skor 5).", ""))
        conn.executemany(
            """
            INSERT INTO bank_soal (
                pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                opsi_a, gambar_opsi_a, opsi_b, gambar_opsi_b, opsi_c, gambar_opsi_c,
                opsi_d, gambar_opsi_d, opsi_e, gambar_opsi_e, kunci, bobot_nilai, penjelasan, gambar_penjelasan
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_q,
        )

    commit_and_close(conn)


def get_payment_settings() -> Dict[str, str]:
    conn = get_db_connection()
    rows = conn.execute("SELECT setting_key, setting_value FROM master_settings").fetchall()
    conn.close()
    data = {r["setting_key"]: r["setting_value"] for r in rows}
    return {
        "PAYMENT_BANK_1": data.get("PAYMENT_BANK_1", DEFAULT_BANK_1),
        "PAYMENT_BANK_2": data.get("PAYMENT_BANK_2", DEFAULT_BANK_2),
        "PAYMENT_WA": data.get("PAYMENT_WA", PAYMENT_WA),
    }


def save_question_image(uploaded_file) -> str:
    """Menyimpan gambar ke folder lokal uploads_soal/ DAN sebagai BLOB di SQLite."""
    if uploaded_file is None:
        return ""
    raw_bytes = uploaded_file.getvalue()
    if not raw_bytes:
        return ""
    ext = os.path.splitext(uploaded_file.name)[1].lower() or ".png"
    media_id = uuid.uuid4().hex
    fname = f"{media_id}{ext}"
    mime_type = getattr(uploaded_file, "type", "image/png") or "image/png"

    try:
        with open(os.path.join(UPLOAD_DIR, fname), "wb") as f:
            f.write(raw_bytes)
    except Exception:
        pass

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO bank_soal_media (id, filename, mime_type, data) VALUES (?, ?, ?, ?)",
        (media_id, fname, mime_type, raw_bytes),
    )
    commit_and_close(conn)
    return f"dbmedia://{media_id}"


def load_question_image(ref: str) -> Optional[bytes]:
    """Membaca gambar dari referensi dbmedia:// (BLOB SQLite) atau path file lokal."""
    if not ref or not isinstance(ref, str):
        return None
    ref = ref.strip()
    if ref.startswith("dbmedia://"):
        media_id = ref.replace("dbmedia://", "").strip()
        conn = get_db_connection()
        row = conn.execute("SELECT data FROM bank_soal_media WHERE id=?", (media_id,)).fetchone()
        conn.close()
        return bytes(row["data"]) if row else None
    if os.path.exists(ref):
        try:
            with open(ref, "rb") as f:
                return f.read()
        except Exception:
            return None
    return None


def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser") -> Tuple[bool, str]:
    """Membatasi 1 akun member hanya bisa login maksimal 2 perangkat bersamaan (dengan penguatan NULL/kosong)."""
    conn = get_db_connection()
    now = datetime.now()
    cutoff = (now - timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
    try:
        conn.execute(
            "DELETE FROM active_sessions WHERE last_seen < ? OR last_seen IS NULL OR last_seen = ''",
            (cutoff,),
        )
    except sqlite3.OperationalError:
        _safe_add_column(conn, "active_sessions", "token", "TEXT DEFAULT ''")
        _safe_add_column(conn, "active_sessions", "user_id", "INTEGER DEFAULT 0")
        _safe_add_column(conn, "active_sessions", "device_info", "TEXT DEFAULT 'Web Browser'")
        _safe_add_column(conn, "active_sessions", "last_seen", "TEXT DEFAULT ''")
        conn.execute(
            "DELETE FROM active_sessions WHERE last_seen < ? OR last_seen IS NULL OR last_seen = ''",
            (cutoff,),
        )

    active_rows = conn.execute("SELECT token FROM active_sessions WHERE user_id=?", (user_id,)).fetchall()
    if len(active_rows) >= max_devices:
        conn.close()
        return False, f"Akun ini sudah aktif di {max_devices} perangkat sekaligus. Silakan keluar dari salah satu perangkat terlebih dahulu."

    token = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO active_sessions (token, user_id, device_info, last_seen) VALUES (?, ?, ?, ?)",
        (token, user_id, device_info, now.strftime("%Y-%m-%d %H:%M:%S")),
    )
    commit_and_close(conn)
    return True, token


def release_device_session(token: str):
    if not token:
        return
    conn = get_db_connection()
    conn.execute("DELETE FROM active_sessions WHERE token=?", (token,))
    commit_and_close(conn)


def get_used_question_ids(user_id: int) -> List[int]:
    if user_id <= 0:
        return []
    conn = get_db_connection()
    rows = conn.execute("SELECT DISTINCT soal_id FROM riwayat_soal_user WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return [r["soal_id"] for r in rows]


def save_used_question_ids(user_id: int, soal_ids: List[int], sesi_id: str):
    if user_id <= 0 or not soal_ids:
        return
    conn = get_db_connection()
    conn.executemany(
        "INSERT INTO riwayat_soal_user (user_id, soal_id, sesi_id) VALUES (?, ?, ?)",
        [(user_id, sid, sesi_id) for sid in soal_ids],
    )
    commit_and_close(conn)


def fetch_exam_questions(user_id: int, tingkat: str, jumlah_soal: int = 110, is_demo: bool = False) -> List[Dict]:
    """Mengambil soal secara acak, difilter ketat berdasarkan tingkat_kesulitan & anti-duplikasi."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM bank_soal WHERE LOWER(TRIM(tingkat_kesulitan)) = LOWER(TRIM(?))",
        (tingkat,),
    ).fetchall()

    if is_demo and len(rows) < jumlah_soal:
        rows = conn.execute("SELECT * FROM bank_soal").fetchall()
    conn.close()

    all_q = [dict(r) for r in rows]
    if not all_q:
        return []

    used_ids = set(get_used_question_ids(user_id)) if not is_demo else set()
    fresh_q = [q for q in all_q if q["id"] not in used_ids]
    pool = fresh_q if len(fresh_q) >= min(jumlah_soal, len(all_q)) else all_q

    random.shuffle(pool)
    return pool[:jumlah_soal]


def get_member_active_packages(user_id: int) -> List[Dict]:
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM member_paket_aktif WHERE user_id=? AND status='Aktif' ORDER BY id DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def increment_package_usage(paket_aktif_id: int):
    conn = get_db_connection()
    conn.execute("UPDATE member_paket_aktif SET terpakai = terpakai + 1 WHERE id=?", (paket_aktif_id,))
    commit_and_close(conn)
