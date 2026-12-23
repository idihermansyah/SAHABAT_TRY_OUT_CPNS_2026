"""Manajemen Database SQLite (WAL Mode) dengan Commit & Checkpoint Otomatis."""

import os
import random
import sqlite3
import uuid

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sahabat_cpns_2026.db")


def get_connection() -> sqlite3.Connection:
    """Membuka koneksi SQLite dengan Row Factory dan WAL mode."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def commit_and_close(conn: sqlite3.Connection):
    """Menjamin setiap transaksi langsung tertulis permanen ke berkas fisik .db."""
    conn.commit()
    try:
        conn.execute("PRAGMA wal_checkpoint(PASSIVE);")
    except Exception:
        pass
    conn.close()


def init_db():
    """Membuat seluruh tabel inti dan mengisi data awal jika database masih kosong."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT UNIQUE,
            password TEXT DEFAULT '123456',
            otp_code TEXT DEFAULT '',
            role TEXT DEFAULT 'SKD Reguler',
            kode_paket_terpilih TEXT DEFAULT 'PKT-SKD-110',
            status TEXT DEFAULT 'Menunggu Verifikasi'
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS paket_tryout (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_paket TEXT UNIQUE NOT NULL,
            nama_paket TEXT NOT NULL,
            paket_skd TEXT DEFAULT 'SKD 110 Butir',
            jumlah_tryout INTEGER DEFAULT 1,
            jumlah_soal INTEGER DEFAULT 110,
            durasi_menit INTEGER DEFAULT 100,
            tingkat_kesulitan TEXT DEFAULT 'Intermediate',
            harga INTEGER DEFAULT 0
        )
        """
    )

    try:
        cur.execute("ALTER TABLE paket_tryout ADD COLUMN jumlah_tryout INTEGER DEFAULT 1")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE paket_tryout ADD COLUMN paket_skd TEXT DEFAULT 'SKD 110 Butir'")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE paket_tryout ADD COLUMN tingkat_kesulitan TEXT DEFAULT 'Intermediate'")
    except Exception:
        pass

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bank_soal (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pilihan_paket TEXT DEFAULT 'SKD',
            kategori TEXT DEFAULT 'TWK',
            tingkat_kesulitan TEXT DEFAULT 'Basic / Standard',
            pertanyaan TEXT NOT NULL,
            gambar_pertanyaan TEXT DEFAULT '',
            opsi_a TEXT NOT NULL,
            opsi_b TEXT NOT NULL,
            opsi_c TEXT NOT NULL,
            opsi_d TEXT NOT NULL,
            opsi_e TEXT NOT NULL,
            kunci TEXT DEFAULT 'A',
            bobot_nilai TEXT DEFAULT '5',
            penjelasan TEXT DEFAULT ''
        )
        """
    )

    try:
        cur.execute("ALTER TABLE bank_soal ADD COLUMN pilihan_paket TEXT DEFAULT 'SKD'")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE bank_soal ADD COLUMN tingkat_kesulitan TEXT DEFAULT 'Basic / Standard'")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE bank_soal ADD COLUMN bobot_nilai TEXT DEFAULT '5'")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE bank_soal ADD COLUMN penjelasan TEXT DEFAULT ''")
    except Exception:
        pass

    try:
        cur.execute("ALTER TABLE bank_soal ADD COLUMN gambar_pertanyaan TEXT DEFAULT ''")
    except Exception:
        pass

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS master_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kunci_setting TEXT UNIQUE NOT NULL,
            nilai_setting TEXT NOT NULL,
            keterangan TEXT DEFAULT ''
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS berita_pengumuman (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            judul TEXT NOT NULL,
            kategori TEXT DEFAULT 'Berita',
            isi TEXT NOT NULL,
            waktu_publikasi TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS riwayat_ujian (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            kode_paket TEXT,
            skor_total INTEGER DEFAULT 0,
            waktu_selesai TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS riwayat_soal_user (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            kode_paket TEXT,
            soal_id INTEGER,
            waktu_digunakan TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS active_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            device_info TEXT DEFAULT 'Web Browser',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS pesanan_paket (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kode_paket TEXT NOT NULL,
            nama_paket TEXT NOT NULL,
            harga INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Menunggu Verifikasi',
            waktu_pesan TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS member_paket_aktif (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            kode_paket TEXT NOT NULL,
            waktu_aktif TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, kode_paket)
        )
        """
    )

    # Seed Data Paket Try Out
    if cur.execute("SELECT COUNT(*) FROM paket_tryout").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO paket_tryout (kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("PKT-SKD-110", "SKD 110 Butir Premium", "Ruang Try Out Member — SKD 110 Butir", 5, 110, 100, "Intermediate", 49000),
                ("PKT-GOLD-210", "SKD & SKB Gold Lengkap", "Ruang Try Out Member — SKD 110 Butir", 10, 110, 100, "HOTS & FR", 99000),
                ("PKT-KILAT-10", "Simulasi Kilat CAT SKD", "Simulasi Kilat SKD", 1, 10, 10, "Basic / Standard", 0),
            ],
        )

    # Seed Data Pengguna
    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO users (nama, email, password, role, kode_paket_terpilih, status) VALUES (?, ?, ?, ?, ?, ?)",
            [
                ("Idi Hermansyah (Admin Utama)", "idihermansyah677@gmail.com", "Ped2nncdba**", "Admin", "PKT-GOLD-210", "Terverifikasi"),
                ("Budi Santoso", "budi@sahabatcpns.id", "123456", "SKD & SKB Gold", "PKT-GOLD-210", "Terverifikasi"),
                ("Siti Aminah", "siti@sahabatcpns.id", "123456", "SKD Reguler", "PKT-SKD-110", "Terverifikasi"),
            ],
        )
    else:
        adm_exists = cur.execute(
            "SELECT id FROM users WHERE LOWER(email) = LOWER(?)",
            ("idihermansyah677@gmail.com",),
        ).fetchone()
        if not adm_exists:
            cur.execute(
                "INSERT INTO users (nama, email, password, role, kode_paket_terpilih, status) VALUES (?, ?, ?, ?, ?, ?)",
                ("Idi Hermansyah (Admin Utama)", "idihermansyah677@gmail.com", "Ped2nncdba**", "Admin", "PKT-GOLD-210", "Terverifikasi"),
            )
        else:
            cur.execute(
                "UPDATE users SET password = ?, role = 'Admin', status = 'Terverifikasi' WHERE LOWER(email) = LOWER(?)",
                ("Ped2nncdba**", "idihermansyah677@gmail.com"),
            )

    # Seed Data Bank Soal (Basic / Standard, Intermediate, HOTS & FR)
    if cur.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0] == 0:
        sample_soal = [
            ("SKD", "TWK", "Basic / Standard", "Pancasila sebagai dasar negara Indonesia tercantum secara resmi dalam Pembukaan UUD 1945 alinea ke...", "Pertama", "Kedua", "Ketiga", "Keempat", "Kelima", "D", "5", "Alinea keempat Pembukaan UUD 1945 memuat tujuan negara, bentuk negara, serta rumusan dasar negara Pancasila."),
            ("SKD", "TIU", "Basic / Standard", "Jika 2x + 6 = 18, maka nilai x adalah...", "4", "5", "6", "7", "8", "C", "5", "2x = 18 - 6 = 12, sehingga x = 12 / 2 = 6."),
            ("SKD", "TKP", "Basic / Standard", "Saat rekan kerja kesulitan menyelesaikan tugas mendekati tenggat waktu, sikap Anda adalah...", "Mengabaikan", "Membantu setelah tugas sendiri selesai", "Melaporkan ke atasan", "Menyuruh orang lain", "Meminta libur", "B", "A:1,B:5,C:3,D:2,E:4", "Menunjukkan sikap kolaboratif dan jejaring kerja yang baik tanpa mengorbankan tanggung jawab utama sendiri."),
            ("SKD", "TWK", "Intermediate", "Semboyan Bhinneka Tunggal Ika diambil dari kitab...", "Negarakertagama", "Sutasoma", "Arjunawiwaha", "Pararaton", "Bharatayuddha", "B", "5", "Semboyan Bhinneka Tunggal Ika berasal dari Kakawin Sutasoma karya Mpu Tantular pada masa Kerajaan Majapahit."),
            ("SKD", "TIU", "Intermediate", "Deret angka: 2, 4, 8, 16, ... angka selanjutnya adalah...", "20", "24", "30", "32", "36", "D", "5", "Pola deret dikalikan 2 pada setiap langkah: 16 x 2 = 32."),
            ("SKD", "TWK", "HOTS & FR", "Implementasi nilai bela negara bagi ASN di era transformasi digital tercermin paling tepat pada sikap...", "Mengunggah dokumen rahasia", "Menjaga keamanan data negara & menangkal hoaks", "Mengabaikan sistem digital", "Menggunakan perangkat tidak resmi", "Menunda layanan publik", "B", "5", "Menjaga kerahasiaan data negara dan menangkal disinformasi merupakan wujud bela negara di ruang siber."),
            ("SKD", "TIU", "HOTS & FR", "Sebuah proyek selesai dalam 12 hari oleh 8 pekerja. Jika pekerjaan harus selesai dalam 6 hari, tambahan pekerja yang dibutuhkan adalah...", "4 orang", "6 orang", "8 orang", "10 orang", "16 orang", "C", "5", "Perbandingan berbalik nilai: (12 x 8) / 6 = 16 pekerja total. Tambahan pekerja = 16 - 8 = 8 orang."),
        ]
        cur.executemany(
            "INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            sample_soal,
        )

    # Seed Data Berita & Pengumuman
    if cur.execute("SELECT COUNT(*) FROM berita_pengumuman").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO berita_pengumuman (judul, kategori, isi) VALUES (?, ?, ?)",
            [
                ("Jadwal Resmi Seleksi CPNS 2026 Dirilis", "Berita", "Pendaftaran dan jadwal pelaksanaan SKD berbasis CAT BKN telah tersedia di portal resmi."),
                ("Tips Lolos Passing Grade TWK, TIU, TKP", "Berita", "Fokus pada manajemen waktu 100 menit untuk 110 soal dan kerjakan soal TKP secara teliti."),
                ("Pemeliharaan Sistem Berkala", "Pengumuman", "Seluruh data ujian dan profil tersimpan aman menggunakan mode WAL SQLite."),
            ],
        )

    # Seed Data Induk Sistem
    if cur.execute("SELECT COUNT(*) FROM master_settings").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO master_settings (kunci_setting, nilai_setting, keterangan) VALUES (?, ?, ?)",
            [
                ("NAMA_APLIKASI", "Sahabat Try Out CPNS 2026", "Nama resmi pada header & laporan"),
                ("PASSING_GRADE_TWK", "65", "Ambang batas minimal TWK (30 soal, Maks 150)"),
                ("PASSING_GRADE_TIU", "80", "Ambang batas minimal TIU (35 soal, Maks 175)"),
                ("PASSING_GRADE_TKP", "166", "Ambang batas minimal TKP (45 soal, Maks 225)"),
            ],
        )

    # Seed Pengaturan Pembayaran & Verifikasi (selalu dipastikan tersedia tanpa menimpa data lama)
    payment_defaults = [
        ("PAYMENT_WA_DISPLAY", "0857-6822-9932", "Nomor WhatsApp Verifikasi (Tampilan)"),
        ("PAYMENT_WA_NUMBER", "6285768229932", "Nomor WhatsApp Verifikasi (Format 62...)"),
        ("PAYMENT_HEADER_INFO", "Daftar Akun Member Premium Sesuai Paket Pilihan dan Gold Sesuai Paket Pilihan Wajib Verifikasi Via WA 0857-6822-9932", "Ketentuan Pendaftaran & Verifikasi Member"),
        ("PAYMENT_REK_BRI", "BRI 5733 0102 0163 535 Idi Hermansyah", "Rekening Kontribusi BRI"),
        ("PAYMENT_REK_BSI", "BSI 1171168879 Idi Hermansyah", "Rekening Kontribusi BSI"),
    ]
    for k_set, v_set, ket_set in payment_defaults:
        cur.execute(
            "INSERT OR IGNORE INTO master_settings (kunci_setting, nilai_setting, keterangan) VALUES (?, ?, ?)",
            (k_set, v_set, ket_set),
        )

    # Tabel khusus untuk menambahkan banyak saluran pembayaran & verifikasi secara fleksibel
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS pembayaran_verifikasi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label_saluran TEXT NOT NULL,
            nomor_rekening TEXT NOT NULL,
            atas_nama TEXT NOT NULL,
            catatan TEXT DEFAULT '',
            status TEXT DEFAULT 'Aktif'
        )
        """
    )
    if cur.execute("SELECT COUNT(*) FROM pembayaran_verifikasi").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO pembayaran_verifikasi (label_saluran, nomor_rekening, atas_nama, catatan, status) VALUES (?, ?, ?, ?, ?)",
            [
                ("BRI", "5733 0102 0163 535", "Idi Hermansyah", "Kontribusi Pengembangan Sistem Via BRI", "Aktif"),
                ("BSI", "1171168879", "Idi Hermansyah", "Kontribusi Pengembangan Sistem Via BSI", "Aktif"),
            ],
        )

    commit_and_close(conn)


def get_active_payment_channels() -> list:
    """Mengambil seluruh saluran pembayaran aktif dari tabel pembayaran_verifikasi."""
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, label_saluran, nomor_rekening, atas_nama, catatan, status FROM pembayaran_verifikasi WHERE status = 'Aktif' ORDER BY id ASC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_payment_verification_info() -> dict:
    """Mengambil informasi Pembayaran & Verifikasi terbaru langsung dari tabel master_settings."""
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT kunci_setting, nilai_setting FROM master_settings WHERE kunci_setting LIKE 'PAYMENT_%'"
    ).fetchall()
    conn.close()
    data = {r["kunci_setting"]: r["nilai_setting"] for r in rows}
    return {
        "wa_display": data.get("PAYMENT_WA_DISPLAY", "0857-6822-9932"),
        "wa_number": data.get("PAYMENT_WA_NUMBER", "6285768229932"),
        "header_info": data.get(
            "PAYMENT_HEADER_INFO",
            "Daftar Akun Member Premium Sesuai Paket Pilihan dan Gold Sesuai Paket Pilihan Wajib Verifikasi Via WA 0857-6822-9932",
        ),
        "rek_bri": data.get("PAYMENT_REK_BRI", "BRI 5733 0102 0163 535 Idi Hermansyah"),
        "rek_bsi": data.get("PAYMENT_REK_BSI", "BSI 1171168879 Idi Hermansyah"),
    }


def save_payment_verification_info(wa_display: str, wa_number: str, header_info: str, rek_bri: str, rek_bsi: str):
    """Menyimpan perubahan informasi Pembayaran & Verifikasi ke tabel master_settings."""
    init_db()
    conn = get_connection()
    pairs = [
        ("PAYMENT_WA_DISPLAY", wa_display.strip(), "Nomor WhatsApp Verifikasi (Tampilan)"),
        ("PAYMENT_WA_NUMBER", wa_number.strip(), "Nomor WhatsApp Verifikasi (Format 62...)"),
        ("PAYMENT_HEADER_INFO", header_info.strip(), "Ketentuan Pendaftaran & Verifikasi Member"),
        ("PAYMENT_REK_BRI", rek_bri.strip(), "Rekening Kontribusi BRI"),
        ("PAYMENT_REK_BSI", rek_bsi.strip(), "Rekening Kontribusi BSI"),
    ]
    for k_set, v_set, ket_set in pairs:
        conn.execute(
            "INSERT OR REPLACE INTO master_settings (kunci_setting, nilai_setting, keterangan) VALUES (?, ?, ?)",
            (k_set, v_set, ket_set),
        )
    commit_and_close(conn)


def verify_and_change_password(email: str, password_lama: str, password_baru: str) -> tuple:
    """Memverifikasi kata sandi lama lalu mengubah kata sandi baru secara permanen di database."""
    init_db()
    conn = get_connection()
    row = conn.execute("SELECT password FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)).fetchone()
    if not row:
        conn.close()
        return False, "Akun tidak ditemukan di database."
    if row["password"] != password_lama.strip():
        conn.close()
        return False, "Kata sandi lama tidak sesuai."
    conn.execute("UPDATE users SET password = ? WHERE LOWER(email) = LOWER(?)", (password_baru.strip(), email.strip()))
    commit_and_close(conn)
    return True, "Kata sandi berhasil diubah dan tersimpan permanen di database!"


def generate_otp_reset(email: str) -> str:
    """Membuat kode OTP 6 digit untuk lupa password dan menyimpannya ke tabel users."""
    init_db()
    otp = str(random.randint(100000, 999999))
    conn = get_connection()
    conn.execute("UPDATE users SET otp_code = ? WHERE LOWER(email) = LOWER(?)", (otp, email.strip()))
    commit_and_close(conn)
    return otp


def verify_otp_reset_password(email: str, otp: str, password_baru: str) -> bool:
    """Memverifikasi kode OTP lalu memperbarui kata sandi baru ke database SQLite."""
    init_db()
    conn = get_connection()
    row = conn.execute("SELECT otp_code FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),)).fetchone()
    if row and row["otp_code"] and row["otp_code"] == otp.strip():
        conn.execute(
            "UPDATE users SET password = ?, otp_code = '' WHERE LOWER(email) = LOWER(?)",
            (password_baru.strip(), email.strip()),
        )
        commit_and_close(conn)
        return True
    conn.close()
    return False


def get_paket_detail(kode_paket: str) -> dict:
    """Mengambil konfigurasi paket SKD, tingkat kesulitan, jumlah try out, jumlah soal & durasi dari tabel paket_tryout."""
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga FROM paket_tryout WHERE kode_paket = ?",
        (kode_paket,),
    ).fetchone()
    conn.close()
    if row:
        return dict(row)
    return {
        "kode_paket": kode_paket,
        "nama_paket": "SKD 110 Butir Premium",
        "paket_skd": "Ruang Try Out Member — SKD 110 Butir",
        "jumlah_tryout": 5,
        "jumlah_soal": 110,
        "durasi_menit": 100,
        "tingkat_kesulitan": "Intermediate",
        "harga": 49000,
    }


def fetch_exam_questions(target_count: int = 110, exclude_ids: list = None, tingkat: str = None) -> list:
    """Menarik soal secara acak (random) dari bank_soal sesuai tingkat kesulitan paket member & memprioritaskan soal baru."""
    init_db()
    conn = get_connection()
    if tingkat:
        rows = conn.execute(
            "SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan FROM bank_soal WHERE LOWER(TRIM(tingkat_kesulitan)) = LOWER(TRIM(?)) ORDER BY RANDOM()",
            (tingkat,),
        ).fetchall()
    else:
        rows = []
    if not rows:
        rows = conn.execute(
            "SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan FROM bank_soal ORDER BY RANDOM()"
        ).fetchall()
    conn.close()

    base_questions = [dict(r) for r in rows]
    if not base_questions:
        return [
            {
                "id": -i,
                "pilihan_paket": "SKD",
                "kategori": "TWK" if i <= 30 else ("TIU" if i <= 65 else "TKP"),
                "tingkat_kesulitan": tingkat or "Basic / Standard",
                "pertanyaan": f"Soal Try Out CAT BKN nomor {i} (tambahkan soal melalui menu Bank Soal Admin).",
                "opsi": ["A. Pilihan A", "B. Pilihan B", "C. Pilihan C", "D. Pilihan D", "E. Pilihan E"],
                "kunci": "A",
                "bobot_nilai": "5" if i <= 65 else "A:5,B:4,C:3,D:2,E:1",
                "penjelasan": "Belum ada penjelasan. Tambahkan penjelasan melalui menu Bank Soal Admin.",
            }
            for i in range(1, target_count + 1)
        ]

    exclude_set = set(exclude_ids or [])
    fresh_questions = [q for q in base_questions if q["id"] not in exclude_set]
    used_questions = [q for q in base_questions if q["id"] in exclude_set]

    random.shuffle(fresh_questions)
    random.shuffle(used_questions)
    pool = fresh_questions + used_questions

    exam_list = []
    for i in range(target_count):
        q = pool[i % len(pool)]
        exam_list.append({
            "id": q["id"],
            "pilihan_paket": q.get("pilihan_paket", "SKD"),
            "kategori": q["kategori"],
            "tingkat_kesulitan": q.get("tingkat_kesulitan", tingkat or "Basic / Standard"),
            "pertanyaan": f"[No. {i + 1}] {q['pertanyaan']}",
            "gambar_pertanyaan": str(q.get("gambar_pertanyaan") or "").strip(),
            "opsi": [
                f"A. {q['opsi_a']}",
                f"B. {q['opsi_b']}",
                f"C. {q['opsi_c']}",
                f"D. {q['opsi_d']}",
                f"E. {q['opsi_e']}",
            ],
            "kunci": q["kunci"],
            "bobot_nilai": q.get("bobot_nilai") or "5",
            "penjelasan": q.get("penjelasan") or "Pembahasan belum ditambahkan untuk soal ini.",
        })
    return exam_list


def ensure_db_persisted_stats() -> dict:
    """Mengembalikan ringkasan jumlah baris seluruh tabel database untuk audit."""
    init_db()
    conn = get_connection()
    tables = ["users", "paket_tryout", "bank_soal", "berita_pengumuman", "master_settings", "riwayat_ujian"]
    stats = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
    conn.close()
    return stats


def register_member(nama: str, email: str, password: str, kode_paket: str = "PKT-SKD-110") -> tuple:
    """Mendaftarkan member baru ke database dengan status Menunggu Verifikasi."""
    init_db()
    if not nama.strip() or not email.strip() or not password.strip():
        return False, "Nama, email, dan kata sandi wajib diisi."
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (nama, email, password, role, kode_paket_terpilih, status) VALUES (?, ?, ?, 'SKD Reguler', ?, 'Menunggu Verifikasi')",
            (nama.strip(), email.strip(), password.strip(), kode_paket.strip()),
        )
        commit_and_close(conn)
        return True, "Pendaftaran berhasil disimpan! Silakan lanjutkan verifikasi via WhatsApp."
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Email tersebut sudah terdaftar. Silakan gunakan email lain atau login."
    except Exception as exc:
        conn.close()
        return False, f"Gagal mendaftar: {exc}"


def authenticate_user(email: str, password: str):
    """Memverifikasi email dan password pengguna di database SQLite."""
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT id, nama, email, role, kode_paket_terpilih, status FROM users WHERE LOWER(email) = LOWER(?) AND password = ?",
        (email.strip(), password.strip()),
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_profile(email: str, nama_baru: str, password_baru: str = ""):
    """Memperbarui nama dan opsional password pengguna di database."""
    init_db()
    conn = get_connection()
    if password_baru and password_baru.strip():
        conn.execute(
            "UPDATE users SET nama = ?, password = ? WHERE LOWER(email) = LOWER(?)",
            (nama_baru.strip(), password_baru.strip(), email.strip()),
        )
    else:
        conn.execute(
            "UPDATE users SET nama = ? WHERE LOWER(email) = LOWER(?)",
            (nama_baru.strip(), email.strip()),
        )
    commit_and_close(conn)


def save_exam_result(user_id, kode_paket: str, skor_total: int):
    """Menyimpan hasil skor akhir ujian CAT ke tabel riwayat_ujian."""
    init_db()
    conn = get_connection()
    conn.execute(
        "INSERT INTO riwayat_ujian (user_id, kode_paket, skor_total) VALUES (?, ?, ?)",
        (user_id, kode_paket, int(skor_total)),
    )
    commit_and_close(conn)


def count_user_completed_tryouts(user_id, kode_paket: str) -> int:
    """Menghitung jumlah sesi Try Out yang telah diselesaikan member untuk paket tertentu."""
    if not user_id or not kode_paket:
        return 0
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) FROM riwayat_ujian WHERE user_id = ? AND kode_paket = ?",
        (user_id, kode_paket),
    ).fetchone()
    conn.close()
    return int(row[0]) if row else 0


def get_used_question_ids(user_id, kode_paket: str) -> list:
    """Mengambil daftar ID soal yang pernah dikerjakan oleh member agar sesi berikutnya selalu berbeda."""
    if not user_id:
        return []
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT DISTINCT soal_id FROM riwayat_soal_user WHERE user_id = ? AND kode_paket = ?",
        (user_id, kode_paket),
    ).fetchall()
    conn.close()
    return [int(r["soal_id"]) for r in rows if r["soal_id"] is not None]


def record_used_questions(user_id, kode_paket: str, soal_ids: list):
    """Menyimpan daftar ID soal yang sudah tampil pada sesi ujian member."""
    if not user_id or not soal_ids:
        return
    init_db()
    conn = get_connection()
    conn.executemany(
        "INSERT INTO riwayat_soal_user (user_id, kode_paket, soal_id) VALUES (?, ?, ?)",
        [(user_id, kode_paket, int(sid)) for sid in soal_ids if int(sid) > 0],
    )
    commit_and_close(conn)


def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser") -> tuple:
    """Membatasi 1 akun maksimal login pada 2 perangkat aktif secara bersamaan."""
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM active_sessions WHERE last_seen < datetime('now', '-1 day')")
    active_count = conn.execute(
        "SELECT COUNT(*) FROM active_sessions WHERE user_id = ?",
        (user_id,),
    ).fetchone()[0]
    if active_count >= max_devices:
        conn.close()
        return False, f"Batas login tercapai! Akun ini sudah aktif di {max_devices} perangkat bersamaan. Silakan keluar dari salah satu perangkat terlebih dahulu."
    token = str(uuid.uuid4())
    conn.execute(
        "INSERT INTO active_sessions (user_id, session_token, device_info) VALUES (?, ?, ?)",
        (user_id, token, device_info),
    )
    commit_and_close(conn)
    return True, token


def validate_device_session(user_id: int, session_token: str) -> bool:
    """Memastikan token sesi perangkat masih valid di database."""
    if not user_id or not session_token:
        return False
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT id FROM active_sessions WHERE user_id = ? AND session_token = ?",
        (user_id, session_token),
    ).fetchone()
    if row:
        conn.execute("UPDATE active_sessions SET last_seen = CURRENT_TIMESTAMP WHERE id = ?", (row["id"],))
        commit_and_close(conn)
        return True
    conn.close()
    return False


def remove_device_session(session_token: str):
    """Menghapus sesi perangkat dari database saat pengguna logout."""
    if not session_token:
        return
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM active_sessions WHERE session_token = ?", (session_token,))
    commit_and_close(conn)


def create_package_order(user_id: int, kode_paket: str, nama_paket: str, harga: int = 0) -> tuple:
    """Menyimpan pengajuan pembelian/upgrade paket baru oleh member dengan status Menunggu Verifikasi."""
    init_db()
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO pesanan_paket (user_id, kode_paket, nama_paket, harga, status) VALUES (?, ?, ?, ?, 'Menunggu Verifikasi')",
            (int(user_id), kode_paket.strip(), nama_paket.strip(), int(harga)),
        )
        commit_and_close(conn)
        return True, f"Pengajuan paket **{nama_paket}** berhasil dibuat! Silakan lakukan pembayaran dan konfirmasi via WhatsApp agar Admin mengaktifkan paket Anda."
    except Exception as exc:
        conn.close()
        return False, f"Gagal membuat pesanan: {exc}"


def get_user_orders(user_id: int) -> list:
    """Mengambil riwayat pembelian/upgrade paket milik member."""
    if not user_id:
        return []
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, kode_paket, nama_paket, harga, status, waktu_pesan FROM pesanan_paket WHERE user_id = ? ORDER BY id DESC",
        (int(user_id),),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def activate_package_for_user(user_id: int, kode_paket: str):
    """Menambahkan paket baru ke daftar paket aktif member TANPA menghapus paket sebelumnya."""
    if not user_id or not kode_paket:
        return
    init_db()
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO member_paket_aktif (user_id, kode_paket) VALUES (?, ?)",
        (int(user_id), kode_paket.strip()),
    )
    conn.execute(
        "UPDATE users SET status = 'Terverifikasi' WHERE id = ?",
        (int(user_id),),
    )
    commit_and_close(conn)


def get_user_active_packages(user_id: int, fallback_kode_paket: str = "PKT-SKD-110") -> list:
    """Mengambil seluruh daftar kode paket aktif milik member (tanpa menghapus paket sebelumnya)."""
    if not user_id:
        return [fallback_kode_paket] if fallback_kode_paket else []
    init_db()
    conn = get_connection()
    rows = conn.execute(
        "SELECT kode_paket FROM member_paket_aktif WHERE user_id = ? ORDER BY id ASC",
        (int(user_id),),
    ).fetchall()
    conn.close()
    pkgs = [str(r["kode_paket"]) for r in rows if r["kode_paket"]]
    if fallback_kode_paket and fallback_kode_paket not in pkgs:
        pkgs.insert(0, fallback_kode_paket)
    return pkgs


def save_question_image(uploaded_file) -> str:
    """Menyimpan gambar pertanyaan yang diunggah ke folder uploads_soal/ dan mengembalikan path relatifnya."""
    if uploaded_file is None:
        return ""
    uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads_soal")
    os.makedirs(uploads_dir, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex[:10]}_{os.path.basename(uploaded_file.name).replace(' ', '_')}"
    dest_path = os.path.join(uploads_dir, safe_name)
    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return os.path.join("uploads_soal", safe_name)
