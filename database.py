# database.py
# SQLite WAL Mode — Seluruh Data & Gambar Tersimpan Permanen di Database

import os
import uuid
import time
import random
import sqlite3
import hashlib
from config_regulasi import (
    DEFAULT_ADMIN_EMAIL,
    DEFAULT_ADMIN_PASS,
    DEFAULT_ADMIN_NAME,
    DEFAULT_PAYMENT_INFO,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sahabat_cpns_2026.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads_soal")
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def commit_and_close(conn):
    try:
        conn.commit()
    finally:
        conn.close()


def hash_password(password: str) -> str:
    return hashlib.sha256(str(password).encode("utf-8")).hexdigest()


def save_question_image(uploaded_file) -> str:
    """
    Menyimpan gambar ke folder uploads_soal/ SEKALIGUS menyimpannya sebagai BLOB
    di tabel SQLite bank_soal_media agar tidak pernah hilang saat redeploy/update.
    Mengembalikan kunci media dalam format: dbmedia://<media_id>
    """
    if uploaded_file is None:
        return ""
    raw_bytes = bytes(uploaded_file.getbuffer())
    ext = os.path.splitext(uploaded_file.name)[1].lower() or ".png"
    media_id = f"soal_{uuid.uuid4().hex[:12]}{ext}"
    mime = getattr(uploaded_file, "type", None) or "image/png"

    # Backup fisik di folder lokal
    try:
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        with open(os.path.join(UPLOAD_DIR, media_id), "wb") as f:
            f.write(raw_bytes)
    except Exception:
        pass

    # Simpan permanen sebagai BLOB di SQLite
    conn = get_connection()
    conn.execute(
        """
        INSERT OR REPLACE INTO bank_soal_media (media_id, filename, mime_type, data_blob)
        VALUES (?, ?, ?, ?)
        """,
        (media_id, uploaded_file.name, mime, raw_bytes),
    )
    commit_and_close(conn)
    return f"dbmedia://{media_id}"


def load_question_image(path_str: str):
    """Membaca gambar dari database BLOB (dbmedia://), file lokal, maupun URL."""
    if not path_str:
        return None
    s = str(path_str).strip()
    if s.startswith("http://") or s.startswith("https://"):
        return s
    if s.startswith("dbmedia://"):
        media_id = s.replace("dbmedia://", "", 1).strip()
        conn = get_connection()
        row = conn.execute(
            "SELECT data_blob FROM bank_soal_media WHERE media_id=?", (media_id,)
        ).fetchone()
        conn.close()
        if row and row["data_blob"]:
            return bytes(row["data_blob"])
        # Fallback ke file lokal bila ada
        fallback = os.path.join(UPLOAD_DIR, media_id)
        return fallback if os.path.exists(fallback) else None
    full_path = s if os.path.isabs(s) else os.path.join(BASE_DIR, s)
    return full_path if os.path.exists(full_path) else None


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # 1. Users (Member, Operator, Admin)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_lengkap TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            no_wa TEXT DEFAULT '',
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Member',
            status_akun TEXT DEFAULT 'Menunggu Verifikasi',
            kode_paket_terpilih TEXT DEFAULT 'SKD-BASIC',
            otp_code TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Paket Try Out
    cur.execute("""
        CREATE TABLE IF NOT EXISTS paket_tryout (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_paket TEXT UNIQUE NOT NULL,
            nama_paket TEXT NOT NULL,
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            label_ruang TEXT DEFAULT 'Ruang Member Reguler',
            jumlah_tryout INTEGER DEFAULT 3,
            jumlah_soal INTEGER DEFAULT 110,
            durasi_menit INTEGER DEFAULT 100,
            harga INTEGER DEFAULT 0,
            deskripsi TEXT DEFAULT '',
            aktif INTEGER DEFAULT 1
        )
    """)

    # 3. Multi-Paket Aktif Member (Tanpa Menghapus Paket Lama)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS member_paket_aktif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kode_paket TEXT NOT NULL,
            activated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, kode_paket)
        )
    """)

    # 4. Pesanan Pembelian / Upgrade Paket
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pesanan_paket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            nama_member TEXT DEFAULT '',
            email_member TEXT DEFAULT '',
            kode_paket TEXT NOT NULL,
            harga INTEGER DEFAULT 0,
            catatan TEXT DEFAULT '',
            status TEXT DEFAULT 'Menunggu Verifikasi',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 5. Bank Soal Lengkap dengan Gambar Pertanyaan, Opsi A-E & Penjelasan
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pilihan_paket TEXT DEFAULT 'SKD',
            kategori TEXT DEFAULT 'TWK',
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            pertanyaan TEXT NOT NULL,
            gambar_pertanyaan TEXT DEFAULT '',
            opsi_a TEXT NOT NULL,
            gambar_opsi_a TEXT DEFAULT '',
            opsi_b TEXT NOT NULL,
            gambar_opsi_b TEXT DEFAULT '',
            opsi_c TEXT NOT NULL,
            gambar_opsi_c TEXT DEFAULT '',
            opsi_d TEXT NOT NULL,
            gambar_opsi_d TEXT DEFAULT '',
            opsi_e TEXT NOT NULL,
            gambar_opsi_e TEXT DEFAULT '',
            kunci TEXT DEFAULT 'A',
            bobot_nilai TEXT DEFAULT '5',
            penjelasan TEXT DEFAULT '',
            gambar_penjelasan TEXT DEFAULT ''
        )
    """)

    # 6. Media BLOB Gambar Bank Soal (100% Tersimpan dalam Database)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS bank_soal_media (
            media_id TEXT PRIMARY KEY,
            filename TEXT DEFAULT '',
            mime_type TEXT DEFAULT 'image/png',
            data_blob BLOB NOT NULL,
            uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migrasi aman kolom gambar jika database lama belum memilikinya
    for _col_img in (
        "gambar_pertanyaan",
        "gambar_opsi_a",
        "gambar_opsi_b",
        "gambar_opsi_c",
        "gambar_opsi_d",
        "gambar_opsi_e",
        "gambar_penjelasan",
    ):
        try:
            cur.execute(f"ALTER TABLE bank_soal ADD COLUMN {_col_img} TEXT DEFAULT ''")
        except Exception:
            pass

    # 7. Riwayat Soal User (Anti-Duplikasi Antar Sesi Try Out)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_soal_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            soal_id INTEGER NOT NULL,
            used_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 8. Active Sessions (Maksimal 2 Perangkat Login Bersamaan)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS active_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            last_active REAL NOT NULL
        )
    """)

    # 9. Berita & Pengumuman
    cur.execute("""
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul TEXT NOT NULL,
            kategori TEXT DEFAULT 'Pengumuman Resmi',
            isi TEXT NOT NULL,
            tanggal TEXT DEFAULT CURRENT_TIMESTAMP,
            aktif INTEGER DEFAULT 1
        )
    """)

    # 10. Pembayaran & Verifikasi
    cur.execute("""
        CREATE TABLE IF NOT EXISTS pembayaran_verifikasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_bank TEXT NOT NULL,
            no_rekening TEXT NOT NULL,
            atas_nama TEXT NOT NULL,
            aktif INTEGER DEFAULT 1
        )
    """)

    # 11. Master Settings
    cur.execute("""
        CREATE TABLE IF NOT EXISTS master_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT DEFAULT '',
            keterangan TEXT DEFAULT ''
        )
    """)

    # 12. Riwayat Ujian
    cur.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kode_paket TEXT DEFAULT 'SKD',
            skor_twk INTEGER DEFAULT 0,
            skor_tiu INTEGER DEFAULT 0,
            skor_tkp INTEGER DEFAULT 0,
            total_skor INTEGER DEFAULT 0,
            status_lulus TEXT DEFAULT 'Belum Lulus',
            waktu_ujian TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Seed Admin Utama
    admin_exists = cur.execute(
        "SELECT id FROM users WHERE LOWER(email) = LOWER(?)", (DEFAULT_ADMIN_EMAIL,)
    ).fetchone()
    if not admin_exists:
        cur.execute(
            """
            INSERT INTO users (nama_lengkap, email, no_wa, password, role, status_akun, kode_paket_terpilih)
            VALUES (?, ?, ?, ?, 'Admin', 'Terverifikasi', 'SKD-GOLD')
            """,
            (DEFAULT_ADMIN_NAME, DEFAULT_ADMIN_EMAIL, "0857-6822-9932", hash_password(DEFAULT_ADMIN_PASS)),
        )

    # Seed Paket Try Out Default
    if cur.execute("SELECT COUNT(*) FROM paket_tryout").fetchone()[0] == 0:
        cur.executemany(
            """
            INSERT INTO paket_tryout (kode_paket, nama_paket, tingkat_kesulitan, label_ruang, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("SKD-BASIC", "Paket Basic / Standard", "Basic / Standard", "Ruang Member Reguler", 3, 110, 100, 49000, "3x Sesi Try Out SKD CAT BKN tingkat Basic / Standard."),
                ("SKD-PREMIUM", "Paket Intermediate Premium", "Intermediate", "Ruang Member Premium", 7, 110, 100, 99000, "7x Sesi Try Out SKD CAT BKN tingkat Intermediate + Pembahasan Lengkap. Wajib Verifikasi WA."),
                ("SKD-GOLD", "Paket Gold HOTS & FR", "HOTS & FR", "Ruang Member VIP / Gold", 15, 110, 100, 149000, "15x Sesi Try Out SKD CAT BKN tingkat HOTS & FR terbaru + Analisis Presisi. Wajib Verifikasi WA."),
            ],
        )

    # Seed Pembayaran & Rekening Resmi
    for k, v in DEFAULT_PAYMENT_INFO.items():
        cur.execute(
            "INSERT OR REPLACE INTO master_settings (setting_key, setting_value, keterangan) VALUES (?, ?, ?)",
            (k, v, "Informasi Kontribusi Pengembangan Sistem"),
        )

    if cur.execute("SELECT COUNT(*) FROM pembayaran_verifikasi").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO pembayaran_verifikasi (nama_bank, no_rekening, atas_nama, aktif) VALUES (?, ?, ?, 1)",
            [
                ("BRI", "5733 0102 0163 535", "Idi Hermansyah"),
                ("BSI", "1171168879", "Idi Hermansyah"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM berita_pengumuman").fetchone()[0] == 0:
        cur.execute(
            """
            INSERT INTO berita_pengumuman (judul, kategori, isi, aktif)
            VALUES (?, ?, ?, 1)
            """,
            (
                "Selamat Datang di Sahabat Try Out CPNS 2026!",
                "Pengumuman Resmi",
                "Platform Simulasi CAT BKN Multi-Role resmi dibuka. Pendaftaran akun Member Premium & Gold wajib verifikasi via WhatsApp Admin (0857-6822-9932).",
            ),
        )

    if cur.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0] == 0:
        cur.executemany(
            """
            INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("SKD", "TWK", "Basic / Standard", "Dasar negara Indonesia yang tercantum dalam Pembukaan UUD 1945 alinea keempat adalah...", "Pancasila", "UUD 1945", "Bhinneka Tunggal Ika", "NKRI", "Sumpah Pemuda", "A", "5", "Pancasila merupakan dasar negara Indonesia."),
                ("SKD", "TIU", "Intermediate", "Hasil dari 15 + 25 x 2 adalah...", "80", "65", "55", "50", "45", "B", "5", "Perkalian didahulukan: 25 x 2 = 50, lalu 15 + 50 = 65."),
                ("SKD", "TKP", "HOTS & FR", "Ketika rekan kerja kesulitan menyelesaikan tugas mendekati tenggat waktu, sikap Anda...", "Membiarkannya", "Menawarkan bantuan sesuai kapasitas", "Melaporkan ke atasan", "Menyuruhnya lembur sendiri", "Pulang lebih awal", "B", "A:1,B:5,C:2,D:3,E:4", "Kolaborasi dan empati tinggi mencerminkan nilai TKP maksimal."),
            ],
        )

    commit_and_close(conn)


# ==================== FUNGSI USER & AUTH ====================
def register_member(nama, email, no_wa, password, kode_paket):
    init_db()
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO users (nama_lengkap, email, no_wa, password, role, status_akun, kode_paket_terpilih)
            VALUES (?, ?, ?, ?, 'Member', 'Menunggu Verifikasi', ?)
            """,
            (nama.strip(), email.strip().lower(), no_wa.strip(), hash_password(password), kode_paket),
        )
        user_id = conn.execute("SELECT id FROM users WHERE LOWER(email)=LOWER(?)", (email.strip(),)).fetchone()["id"]
        conn.execute(
            "INSERT OR IGNORE INTO member_paket_aktif (user_id, kode_paket) VALUES (?, ?)",
            (user_id, kode_paket),
        )
        commit_and_close(conn)
        return True, "Pendaftaran berhasil! Silakan kirim kontribusi pengembangan sistem & verifikasi via WA 0857-6822-9932."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Email sudah terdaftar. Silakan gunakan email lain atau login."
    except Exception as e:
        conn.close()
        return False, f"Gagal mendaftar: {e}"


def authenticate_user(email: str, password: str):
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)
    ).fetchone()
    conn.close()
    if not row:
        return None, "Email tidak ditemukan."
    if row["password"] != hash_password(password) and row["password"] != password:
        return None, "Password salah."
    if row["role"] == "Member" and row["status_akun"] != "Terverifikasi":
        return None, "Akun Anda masih Menunggu Verifikasi Admin. Wajib verifikasi via WA 0857-6822-9932."
    return dict(row), "OK"


def update_user_profile(user_id: int, nama_baru: str, no_wa_baru: str, password_baru: str = ""):
    init_db()
    conn = get_connection()
    if password_baru.strip():
        conn.execute(
            "UPDATE users SET nama_lengkap=?, no_wa=?, password=? WHERE id=?",
            (nama_baru.strip(), no_wa_baru.strip(), hash_password(password_baru.strip()), user_id),
        )
    else:
        conn.execute(
            "UPDATE users SET nama_lengkap=?, no_wa=? WHERE id=?",
            (nama_baru.strip(), no_wa_baru.strip(), user_id),
        )
    commit_and_close(conn)


# ==================== PEMBATASAN 2 PERANGKAT BERSAMAAN ====================
def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser"):
    init_db()
    conn = get_connection()
    now = time.time()
    conn.execute("DELETE FROM active_sessions WHERE last_active < ?", (now - 86400,))
    active_count = conn.execute(
        "SELECT COUNT(*) FROM active_sessions WHERE user_id = ?", (user_id,)
    ).fetchone()[0]
    if active_count >= max_devices:
        conn.close()
        return None, f"Batas maksimal login tercapai ({max_devices} perangkat aktif bersamaan)."
    token = uuid.uuid4().hex
    conn.execute(
        "INSERT INTO active_sessions (user_id, session_token, device_info, last_active) VALUES (?, ?, ?, ?)",
        (user_id, token, device_info, now),
    )
    commit_and_close(conn)
    return token, "OK"


def validate_device_session(user_id: int, token: str) -> bool:
    if not token:
        return False
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM active_sessions WHERE user_id=? AND session_token=?", (user_id, token)
    ).fetchone()
    if row:
        conn.execute("UPDATE active_sessions SET last_active=? WHERE id=?", (time.time(), row["id"]))
        commit_and_close(conn)
        return True
    conn.close()
    return False


def remove_device_session(token: str):
    if not token:
        return
    conn = get_connection()
    conn.execute("DELETE FROM active_sessions WHERE session_token=?", (token,))
    commit_and_close(conn)


# ==================== MULTI-PAKET AKTIF & PESANAN ====================
def get_user_active_packages(user_id: int) -> list:
    init_db()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT p.* FROM member_paket_aktif m
        JOIN paket_tryout p ON m.kode_paket = p.kode_paket
        WHERE m.user_id = ?
        ORDER BY m.activated_at DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def activate_package_for_user(user_id: int, kode_paket: str):
    init_db()
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO member_paket_aktif (user_id, kode_paket) VALUES (?, ?)",
        (user_id, kode_paket),
    )
    commit_and_close(conn)


def create_package_order(user_id: int, nama: str, email: str, kode_paket: str, harga: int, catatan: str = ""):
    init_db()
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO pesanan_paket (user_id, nama_member, email_member, kode_paket, harga, catatan, status)
        VALUES (?, ?, ?, ?, ?, ?, 'Menunggu Verifikasi')
        """,
        (user_id, nama, email, kode_paket, harga, catatan),
    )
    commit_and_close(conn)


def get_user_orders(user_id: int) -> list:
    init_db()
    conn = get_connection()
    rows = conn.execute("SELECT * FROM pesanan_paket WHERE user_id=? ORDER BY id DESC", (user_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ==================== BANK SOAL, RANDOM ANTI-DUPLIKASI & FILTER TINGKAT ====================
def get_used_question_ids(user_id: int) -> list:
    if not user_id:
        return []
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT soal_id FROM riwayat_soal_user WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return [r["soal_id"] for r in rows]


def record_used_questions(user_id: int, soal_ids: list):
    if not user_id or not soal_ids:
        return
    conn = get_connection()
    conn.executemany("INSERT INTO riwayat_soal_user (user_id, soal_id) VALUES (?, ?)", [(user_id, sid) for sid in soal_ids])
    commit_and_close(conn)


def fetch_exam_questions(target_count: int = 110, exclude_ids: list = None, tingkat: str = None) -> list:
    """Filter ketat tingkat_kesulitan paket member & acak random tanpa mengulang soal sebelumnya."""
    init_db()
    conn = get_connection()
    if tingkat:
        rows = conn.execute(
            """
            SELECT * FROM bank_soal
            WHERE LOWER(TRIM(tingkat_kesulitan)) = LOWER(TRIM(?))
            ORDER BY RANDOM()
            """,
            (tingkat,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM bank_soal ORDER BY RANDOM()").fetchall()
    conn.close()

    all_q = [dict(r) for r in rows]
    exclude_set = set(exclude_ids or [])
    fresh = [q for q in all_q if q["id"] not in exclude_set]
    used = [q for q in all_q if q["id"] in exclude_set]
    random.shuffle(fresh)
    random.shuffle(used)
    selected = (fresh + used)[:target_count]

    exam_list = []
    for i, q in enumerate(selected):
        exam_list.append({
            "id": q["id"],
            "nomor": i + 1,
            "kategori": q["kategori"],
            "tingkat_kesulitan": q["tingkat_kesulitan"],
            "pertanyaan": f"[No. {i + 1}] {q['pertanyaan']}",
            "gambar_pertanyaan": str(q.get("gambar_pertanyaan") or "").strip(),
            "opsi": [
                f"A. {q['opsi_a']}",
                f"B. {q['opsi_b']}",
                f"C. {q['opsi_c']}",
                f"D. {q['opsi_d']}",
                f"E. {q['opsi_e']}",
            ],
            "gambar_opsi": {
                "A": str(q.get("gambar_opsi_a") or "").strip(),
                "B": str(q.get("gambar_opsi_b") or "").strip(),
                "C": str(q.get("gambar_opsi_c") or "").strip(),
                "D": str(q.get("gambar_opsi_d") or "").strip(),
                "E": str(q.get("gambar_opsi_e") or "").strip(),
            },
            "kunci": q["kunci"],
            "bobot_nilai": q.get("bobot_nilai") or "5",
            "penjelasan": q.get("penjelasan") or "Pembahasan belum ditambahkan.",
            "gambar_penjelasan": str(q.get("gambar_penjelasan") or "").strip(),
        })
    return exam_list


def save_exam_result(user_id: int, kode_paket: str, twk: int, tiu: int, tkp: int, total: int, status_lulus: str):
    init_db()
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO riwayat_ujian (user_id, kode_paket, skor_twk, skor_tiu, skor_tkp, total_skor, status_lulus)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, kode_paket, twk, tiu, tkp, total, status_lulus),
    )
    commit_and_close(conn)


def count_user_completed_tryouts(user_id: int, kode_paket: str = None) -> int:
    init_db()
    conn = get_connection()
    if kode_paket:
        c = conn.execute("SELECT COUNT(*) FROM riwayat_ujian WHERE user_id=? AND kode_paket=?", (user_id, kode_paket)).fetchone()[0]
    else:
        c = conn.execute("SELECT COUNT(*) FROM riwayat_ujian WHERE user_id=?", (user_id,)).fetchone()[0]
    conn.close()
    return c


def get_payment_settings() -> dict:
    init_db()
    conn = get_connection()
    rows = conn.execute("SELECT setting_key, setting_value FROM master_settings WHERE setting_key LIKE 'PAYMENT_%'").fetchall()
    conn.close()
    res = dict(DEFAULT_PAYMENT_INFO)
    for r in rows:
        res[r["setting_key"]] = r["setting_value"]
    return res
