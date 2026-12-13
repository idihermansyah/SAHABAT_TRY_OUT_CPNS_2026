"""
MODUL DATABASE INTI & KEAMANAN:
- SQLite Write-Ahead Logging (WAL) & Busy Timeout 30s (tahan jaringan lemah)
- Enkripsi SHA-256 untuk autentikasi akun
- Pengacakan urutan soal & posisi opsi jawaban A-E beserta bobotnya (anti-kerja sama)
"""
import os
import json
import random
import hashlib
import sqlite3
from datetime import datetime

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_persistent")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "sahabat_cpns_2026.db")


def hash_password(raw_password: str) -> str:
    salt = "SAHABAT_CPNS_2026_KEMENPANRB_674"
    return hashlib.sha256(f"{salt}:{raw_password}".encode("utf-8")).hexdigest()


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def log_activity(actor_email: str, aksi: str, detail: str):
    try:
        conn = get_connection()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            "INSERT INTO audit_logs (actor_email, aksi, detail, created_at) VALUES (?, ?, ?, ?)",
            (actor_email or "SYSTEM", aksi, detail, now)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nik TEXT UNIQUE NOT NULL,
        nama_lengkap TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        no_hp TEXT DEFAULT '',
        instansi_tujuan TEXT DEFAULT 'Umum / Instansi Pusat',
        role_tier TEXT NOT NULL CHECK (role_tier IN (
            'Member Gratis',
            'Member Premium SKD',
            'Member Premium SKB',
            'Member Gold (SKD & SKB)',
            'Member Operator',
            'Admin Utama'
        )),
        mode_disabilitas TEXT NOT NULL DEFAULT 'Reguler (100m SKD / 90m SKB)',
        jenis_formasi TEXT NOT NULL DEFAULT 'Umum',
        nilai_tpk_kdkmp INTEGER NOT NULL DEFAULT 0,
        skor_skd_2024 INTEGER NOT NULL DEFAULT 0,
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
        deskripsi_singkat TEXT NOT NULL,
        status_paket TEXT NOT NULL DEFAULT 'Aktif',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS news_announcements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jenis_konten TEXT NOT NULL CHECK (jenis_konten IN ('Berita', 'Pengumuman')),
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
        jenis_tes TEXT NOT NULL CHECK (jenis_tes IN ('TWK', 'TIU', 'TKP', 'SKB')),
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL CHECK (difficulty_level IN ('Basic / Standard', 'Intermediate', 'HOTS & FR')),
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
        status_soal TEXT NOT NULL DEFAULT 'Terbit',
        created_by TEXT DEFAULT 'admin@sahabatcpns.id',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS exam_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_nik TEXT NOT NULL,
        jenis_ujian TEXT NOT NULL,
        skor_twk INTEGER DEFAULT 0,
        skor_tiu INTEGER DEFAULT 0,
        skor_tkp INTEGER DEFAULT 0,
        skor_skb_murni INTEGER DEFAULT 0,
        skor_skb_akhir REAL DEFAULT 0,
        status_pg TEXT NOT NULL,
        rekomendasi_ringkas TEXT DEFAULT '',
        waktu_selesai TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS exam_session_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        kode_soal TEXT NOT NULL,
        jenis_tes TEXT NOT NULL,
        sub_materi TEXT NOT NULL,
        difficulty_level TEXT NOT NULL,
        jawaban_user TEXT NOT NULL,
        skor_diperoleh INTEGER NOT NULL DEFAULT 0,
        durasi_detik INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (session_id) REFERENCES exam_sessions(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_email TEXT NOT NULL,
        aksi TEXT NOT NULL,
        detail TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Seed Akun Awal Admin Utama (idihermansyah677@gmail.com / Ped2nncdba*) & Demo Role
    cur.execute("SELECT COUNT(*) FROM users WHERE email = 'idihermansyah677@gmail.com'")
    if cur.fetchone()[0] == 0:
        seed_users = [
            ("ADM-2026-0001", "Idi Hermansyah (Admin Utama)", "idihermansyah677@gmail.com", hash_password("Ped2nncdba*"), "081200000001", "Pusat Sistem BKN / Admin", "Admin Utama", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now),
            ("OPR-2026-0002", "Budi Santoso, M.Kom (Operator)", "operator@sahabatcpns.id", hash_password("Operator2026!"), "081200000002", "Tim Kurikulum CAT", "Member Operator", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now),
            ("USR-2026-1001", "Rizky Pratama, S.Kom", "rizky.gold@gmail.com", hash_password("Member123!"), "081311112222", "Kementerian Keuangan", "Member Gold (SKD & SKB)", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 432, "Aktif", now),
            ("USR-2026-1002", "Siti Aisyah, S.E.", "siti.skd@gmail.com", hash_password("Member123!"), "081333334444", "Kementerian PANRB", "Member Premium SKD", "Reguler (100m SKD / 90m SKB)", "Umum", 0, 0, "Aktif", now),
            ("USR-2026-1003", "Ahmad Fauzi, S.Pi.", "ahmad.skb@gmail.com", hash_password("Member123!"), "081355556666", "Kementerian Kelautan & Perikanan", "Member Premium SKB", "Reguler (100m SKD / 90m SKB)", "KDKMP / KNMP", 128, 410, "Aktif", now),
            ("USR-2026-1004", "Nadia Putri", "nadia.gratis@gmail.com", hash_password("Member123!"), "081377778888", "Pemerintah Provinsi", "Member Gratis", "Disabilitas Netra (130m SKD / 120m SKB)", "Umum", 0, 0, "Aktif", now),
        ]
        cur.executemany("""
            INSERT OR IGNORE INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp,
                skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_users)

    # Seed Paket Try Out Default
    cur.execute("SELECT COUNT(*) FROM packages")
    if cur.fetchone()[0] == 0:
        seed_packages = [
            ("PKT-GRATIS-01", "Paket Pengenalan CAT Dasar (1x TO 110 Soal + Simulasi Kilat 10 Soal)", "SKD", "Member Gratis", 110, 100, 0, "1 Try Out SKD Dasar (110 Soal • 100 Menit) + Simulasi Kilat (10 Soal • 10 Menit) level Basic / Standard.", "Aktif", now),
            ("PKT-PREM-SKD", "Paket Premium SKD 2026 (5x Try Out 110 Soal Intermediate)", "SKD", "Member Premium SKD", 110, 100, 99000, "5 Try Out SKD Intermediate (110 Soal • 100 Menit) + Simulasi Kilat 10 Soal + Evaluasi Skor SKD 2024.", "Aktif", now),
            ("PKT-PREM-SKB", "Paket Premium SKB Formasi (5x Try Out 100 Soal Intermediate)", "SKB_100", "Member Premium SKB", 100, 90, 119000, "5 Try Out SKB Intermediate (100 Soal • 90 Menit / 80 Soal Hitungan) + Kalkulator Afirmasi +10%.", "Aktif", now),
            ("PKT-GOLD-VIP", "Paket Gold VIP All-In-One (10x SKD HOTS & FR + 5x SKB HOTS & FR)", "BUNDLING_GOLD", "Member Gold (SKD & SKB)", 110, 100, 179000, "10 Try Out SKD HOTS & FR (110 Soal • 100 Menit) + 5 Try Out SKB HOTS & FR (100 Soal • 90 Menit) + Mentoring.", "Aktif", now),
        ]
        cur.executemany("""
            INSERT INTO packages (
                kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_soal,
                durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_packages)

    # Seed Berita & Pengumuman Resmi CPNS 2026
    cur.execute("SELECT COUNT(*) FROM news_announcements")
    if cur.fetchone()[0] == 0:
        seed_news = [
            ("Pengumuman", "Penerapan Resmi KepmenPANRB No. 674 Tahun 2026 pada Sistem CAT", "Seluruh simulasi SKD & SKB telah disesuaikan dengan matriks sub-materi 2026.", "Berdasarkan Keputusan Menteri PANRB Nomor 674 Tahun 2026, materi SKD terdiri atas 110 soal (TWK 30 termasuk Bahasa Indonesia, TIU 35 termasuk Penalaran Induktif, dan TKP 45 termasuk Anti Radikalisme) dengan durasi 100 menit (130 menit bagi disabilitas sensorik netra).", "Penting", "idihermansyah677@gmail.com", "Terbit", now),
            ("Berita", "Ketentuan Afirmasi +10% SKB bagi Pelamar SDM KDKMP & KNMP", "Pelamar Koperasi Desa Merah Putih & Kampung Nelayan Merah Putih berhak atas tambahan skor.", "Sesuai Diktum G.6 dan G.7 KepmenPANRB 674/2026, pelamar KDKMP dan KNMP yang memiliki nilai Tes Potensi Kognitif (TPK) >= 120 memperoleh tambahan nilai sebesar 10% dari nilai maksimal SKB.", "Normal", "idihermansyah677@gmail.com", "Terbit", now),
        ]
        cur.executemany("""
            INSERT INTO news_announcements (
                jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_news)

    # Seed Bank Soal Berkualitas (TWK, TIU, TKP, SKB)
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        seed_questions = [
            ("Q-TWK-001", "TWK", "Bahasa Indonesia", "Basic / Standard",
             "Perbaikan penulisan kata tidak baku pada kalimat 'Instansi pemerintah terus meminimalisir praktik maladministrasi' sesuai EYD V adalah...",
             "Mengubah 'meminimalisir' menjadi 'meminimalkan'",
             "Mengubah 'maladministrasi' menjadi 'mal-administrasi'",
             "Mengubah 'praktik' menjadi 'praktek'",
             "Mengubah 'instansi' menjadi 'instasi'",
             "Mengubah 'pemerintah' menjadi 'pemerintahan'",
             5, 0, 0, 0, 0,
             "Kata serapan berakhiran -isir tidak baku dalam bahasa Indonesia; bentuk bakunya adalah 'meminimalkan'.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TWK-002", "TWK", "Empat Konsensus Kebangsaan", "Intermediate",
             "Lembaga negara yang berwenang memutus sengketa kewenangan lembaga negara yang kewenangannya diberikan oleh UUD NRI Tahun 1945 adalah...",
             "Mahkamah Agung", "Mahkamah Konstitusi", "Komisi Yudisial", "Majelis Permusyawaratan Rakyat", "Dewan Perwakilan Daerah",
             0, 5, 0, 0, 0,
             "Pasal 24C ayat (1) UUD NRI Tahun 1945 menegaskan Mahkamah Konstitusi berwenang memutus sengketa kewenangan lembaga negara.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TWK-003", "TWK", "Integritas", "HOTS & FR",
             "Seorang pejabat pembuat komitmen menolak gratifikasi berupa paket wisata keluarga dari vendor pemenang tender dan melaporkannya ke KPK dalam 7 hari kerja. Tindakan ini mencerminkan dimensi integritas...",
             "Kepatuhan administratif semata", "Keselarasan prinsip kejujuran, keteguhan moral, dan akuntabilitas publik", "Loyalitas terhadap rekan kerja", "Efisiensi anggaran negara", "Kewaspadaan terhadap sanksi mutasi",
             0, 5, 0, 0, 0,
             "Integritas ASN diukur dari keselarasan pikiran, perkataan, dan tindakan berlandaskan kejujuran serta keteguhan moral.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TIU-001", "TIU", "Verbal - Silogisme", "Basic / Standard",
             "Semua ASN wajib menjunjung tinggi netralitas. Sebagian peserta rapat adalah ASN. Simpulan yang paling tepat adalah...",
             "Semua peserta rapat wajib menjunjung tinggi netralitas.",
             "Sebagian peserta rapat wajib menjunjung tinggi netralitas.",
             "Tidak ada peserta rapat yang merupakan ASN.",
             "Semua yang menjunjung netralitas adalah peserta rapat.",
             "Sebagian ASN tidak wajib menjunjung tinggi netralitas.",
             0, 5, 0, 0, 0,
             "Premis mayor universal (Semua A adalah B) + Premis minor partikular (Sebagian C adalah A) menghasilkan simpulan partikular (Sebagian C adalah B).", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TIU-002", "TIU", "Verbal - Penalaran Induktif", "HOTS & FR",
             "Selama 4 triwulan, setiap kali layanan digital memangkas waktu antrean di bawah 10 menit, indeks kepuasan masyarakat naik 14%. Generalisasi induktif yang paling berpeluang benar adalah...",
             "Seluruh keluhan masyarakat hanya disebabkan antrean fisik.",
             "Efisiensi waktu tunggu layanan digital berkorelasi positif dengan peningkatan kepuasan publik.",
             "Loket fisik harus ditutup di seluruh instansi.",
             "Kepuasan masyarakat pasti 100% jika tanpa antrean.",
             "Layanan non-digital tidak pernah memuaskan masyarakat.",
             0, 5, 0, 0, 0,
             "Penalaran induktif menarik generalisasi probabilistik yang paling didukung pola data empiris tanpa melebih-lebihkan klaim.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TIU-003", "TIU", "Numerik - Deret Angka", "Intermediate",
             "Tentukan suku berikutnya dari barisan bilangan: 3, 8, 15, 24, 35, ...",
             "44", "46", "48", "50", "52",
             0, 0, 5, 0, 0,
             "Pola selisih bertingkat: +5, +7, +9, +11, sehingga suku berikutnya 35 + 13 = 48.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TKP-001", "TKP", "Anti Radikalisme", "HOTS & FR",
             "Rekan kerja membagikan tautan berisi ajakan menolak dasar negara dan mendiskreditkan kelompok tertentu di grup internal kantor. Sikap Anda sebagai ASN adalah...",
             "Mengingatkan secara santun bahwa ruang kerja harus netral dari paham intoleran serta melaporkannya ke pimpinan unit.",
             "Diam saja agar tidak memperpanjang konflik di grup.",
             "Langsung keluar dari grup tanpa memberikan tanggapan.",
             "Membalas dengan nada marah agar rekan tersebut malu.",
             "Meneruskan pesan tersebut ke grup lain untuk meminta pendapat.",
             5, 2, 3, 1, 1,
             "Opsi A bernilai 5 karena menunjukkan ketegasan menolak radikalisme secara santun, objektif, dan sesuai jalur organisasi.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TKP-002", "TKP", "Pelayanan Publik", "Basic / Standard",
             "Seorang lansia kebingungan mengisi formulir pendaftaran layanan daring di loket pelayanan Anda sementara antrean cukup panjang. Tindakan terbaik Anda adalah...",
             "Memandu dengan ramah langkah pengisian secara singkat sambil tetap menjaga kelancaran antrean.",
             "Memintanya pulang dan meminta bantuan keluarganya di rumah.",
             "Menyuruhnya membaca papan petunjuk di dinding ruang tunggu.",
             "Mengabaikannya agar antrean di belakang tidak protes.",
             "Mengambil alih seluruh berkas tanpa menjelaskan prosedurnya.",
             5, 1, 2, 1, 3,
             "Pelayanan publik menuntut sikap ramah, cekatan, solutif, dan inklusif terhadap kelompok rentan.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-TKP-003", "TKP", "Adaptasi TIK", "Intermediate",
             "Instansi Anda menerapkan aplikasi persuratan elektronik baru yang belum dikuasai oleh beberapa pegawai senior di divisi Anda. Sikap Anda adalah...",
             "Menginisiasi sesi berbagi praktik singkat dan membuat panduan ringkas agar seluruh tim dapat beradaptasi.",
             "Fokus menyelesaikan pekerjaan sendiri karena bukan tugas bagian TI.",
             "Tetap menggunakan surat kertas agar tidak repot belajar sistem baru.",
             "Mengeluhkan aplikasi baru tersebut kepada pimpinan.",
             "Menunggu pelatihan resmi tahun depan sebelum menggunakannya.",
             5, 2, 1, 1, 2,
             "Adaptasi TIK mencerminkan pemanfaatan teknologi secara bijak serta kolaborasi mendorong transformasi digital unit.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-SKB-001", "SKB", "Kompetensi Bidang - Sistem Informasi & Basis Data", "Intermediate",
             "Dalam perancangan basis data relasional, properti transaksi yang menjamin bahwa seluruh operasi dalam satu transaksi berhasil sepenuhnya atau dibatalkan seluruhnya (rollback) adalah...",
             "Atomicity", "Consistency", "Isolation", "Durability", "Availability",
             5, 0, 0, 0, 0,
             "Atomicity pada prinsip ACID memastikan transaksi bersifat 'all-or-nothing'.", "Terbit", "idihermansyah677@gmail.com", now),
            ("Q-SKB-002", "SKB", "Kompetensi Bidang - Tata Kelola & Regulasi ASN", "HOTS & FR",
             "Berdasarkan prinsip sistem merit dalam manajemen ASN, kebijakan pengangkatan dan pengembangan karier pegawai wajib didasarkan pada...",
             "Kualifikasi, kompetensi, dan kinerja secara adil dan wajar tanpa diskriminasi",
             "Senioritas masa kerja dan kedekatan struktural",
             "Rekomendasi pejabat pembina kepegawaian semata",
             "Latar belakang asal daerah dan alumni perguruan tinggi",
             "Kuota rotasi tahunan tanpa evaluasi kinerja",
             5, 0, 0, 0, 0,
             "Sistem merit menekankan kualifikasi, kompetensi, dan kinerja secara objektif dan non-diskriminatif.", "Terbit", "idihermansyah677@gmail.com", now),
        ]
        cur.executemany("""
            INSERT INTO questions (
                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                pembahasan, status_soal, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_questions)

    conn.commit()
    conn.close()


def authenticate_user(email: str, raw_password: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None, "Email tidak terdaftar di sistem."
    user = dict(row)
    if user["status_akun"] != "Aktif":
        conn.close()
        return None, "Akun Anda berstatus Nonaktif. Hubungi Admin/Operator."
    if user["password_hash"] != hash_password(raw_password):
        conn.close()
        return None, "Kata sandi yang Anda masukkan salah."

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user["id"]))
    conn.commit()
    conn.close()
    log_activity(user["email"], "LOGIN_SUKSES", f"Login berhasil sebagai {user['role_tier']}")
    return user, "Login berhasil!"


def register_new_user(nama_lengkap: str, email: str, raw_password: str,
                      no_hp: str, instansi_tujuan: str, role_tier: str,
                      mode_disabilitas: str, jenis_formasi: str,
                      nilai_tpk_kdkmp: int = 0, skor_skd_2024: int = 0):
    if not nama_lengkap.strip() or not email.strip() or len(raw_password) < 6:
        return False, "Nama lengkap, email, dan kata sandi (minimal 6 karakter) wajib diisi."

    # Generate ID Peserta Internal Otomatis tanpa meminta NIK demi kenyamanan user
    internal_user_code = f"USR-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(100, 999)}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO users (
                nik, nama_lengkap, email, password_hash, no_hp, instansi_tujuan,
                role_tier, mode_disabilitas, jenis_formasi, nilai_tpk_kdkmp,
                skor_skd_2024, status_akun, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
        """, (
            internal_user_code, nama_lengkap.strip(), email.strip().lower(),
            hash_password(raw_password), no_hp.strip(), instansi_tujuan.strip(),
            role_tier, mode_disabilitas, jenis_formasi,
            int(nilai_tpk_kdkmp), int(skor_skd_2024), now
        ))
        conn.commit()
        conn.close()
        log_activity(email.strip().lower(), "REGISTRASI_USER", f"Pendaftaran member baru ({role_tier})")
        return True, "Registrasi berhasil! Silakan masuk menggunakan email dan kata sandi Anda."
    except sqlite3.IntegrityError:
        return False, "Email sudah terdaftar. Silakan gunakan email lain atau langsung login."


def save_cat_draft_db(user_code: str, draft_json_str: str):
    try:
        conn = get_connection()
        conn.execute("UPDATE users SET draft_cat_json = ? WHERE nik = ?", (draft_json_str, user_code))
        conn.commit()
        conn.close()
    except Exception:
        pass


def get_randomized_exam_questions(jenis_paket: str, seed_val: int, limit_soal: int = 110, target_difficulty: str = "Semua"):
    conn = get_connection()
    cur = conn.cursor()

    if jenis_paket in ("SKD", "SKD_MINI_10"):
        cur.execute("SELECT * FROM questions WHERE jenis_tes IN ('TWK', 'TIU', 'TKP') AND status_soal = 'Terbit'")
    else:
        cur.execute("SELECT * FROM questions WHERE jenis_tes = 'SKB' AND status_soal = 'Terbit'")

    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    if target_difficulty != "Semua":
        filtered = [r for r in rows if r["difficulty_level"] == target_difficulty]
        if filtered:
            rows = filtered

    rng = random.Random(seed_val)
    rng.shuffle(rows)
    selected = rows[:limit_soal]

    randomized_list = []
    for idx, q in enumerate(selected, start=1):
        raw_opts = [
            {"text": q["opsi_a"], "score": q["bobot_a"]},
            {"text": q["opsi_b"], "score": q["bobot_b"]},
            {"text": q["opsi_c"], "score": q["bobot_c"]},
            {"text": q["opsi_d"], "score": q["bobot_d"]},
            {"text": q["opsi_e"], "score": q["bobot_e"]},
        ]
        rng.shuffle(raw_opts)
        labels = ["A", "B", "C", "D", "E"]
        mapped_opts = {labels[i]: raw_opts[i] for i in range(5)}

        randomized_list.append({
            "no": idx,
            "kode_soal": q["kode_soal"],
            "jenis_tes": q["jenis_tes"],
            "sub_materi": q["sub_materi"],
            "difficulty_level": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "options": mapped_opts,
            "pembahasan": q["pembahasan"],
        })
    return randomized_list


def simpan_riwayat_ujian(user_nik: str, jenis_ujian: str, twk: int = 0, tiu: int = 0, tkp: int = 0,
                         skb_murni: int = 0, skb_akhir: float = 0.0, status_pg: str = "TERSIMPAN",
                         rekomendasi_ringkas: str = "", detail_jawaban: list = None):
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO exam_sessions (
            user_nik, jenis_ujian, skor_twk, skor_tiu, skor_tkp,
            skor_skb_murni, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_nik, jenis_ujian, twk, tiu, tkp, skb_murni, skb_akhir, status_pg, rekomendasi_ringkas, now))
    session_id = cur.lastrowid

    if detail_jawaban:
        cur.executemany("""
            INSERT INTO exam_session_answers (
                session_id, kode_soal, jenis_tes, sub_materi, difficulty_level,
                jawaban_user, skor_diperoleh, durasi_detik
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (
                session_id, d["kode_soal"], d["jenis_tes"], d["sub_materi"],
                d["difficulty_level"], d["jawaban_user"], d["skor_diperoleh"], d["durasi_detik"]
            ) for d in detail_jawaban
        ])

    conn.commit()
    conn.close()
    log_activity(user_nik, "SELESAI_CAT", f"Menyelesaikan {jenis_ujian} (Sesi #{session_id} • {status_pg})")
    return session_id
