# config_regulasi.py
# Identitas Visual, Regulasi Resmi SKD/SKB BKN, Pembayaran & Konstanta Sistem

APP_TITLE = "Sahabat Try Out CPNS 2026"
APP_SUBTITLE = "Platform Simulasi CAT BKN Multi-Role"
APP_ICON = "🏛️"

# Design Tokens — Plus Jakarta Sans & Inter
COLOR_NAVY = "#0A192F"      # Primary Dark
COLOR_INDIGO = "#4F46E5"    # Primary Accent
COLOR_GOLD = "#F59E0B"      # Highlight / Gold Tier
COLOR_TEAL = "#0D9488"      # Success / Verified
COLOR_BG_LIGHT = "#F8FAFC"
COLOR_TEXT_DARK = "#0F172A"
COLOR_TEXT_MUTED = "#475569"

# Nilai Ambang Batas & Komposisi Resmi SKD BKN
SKD_CONFIG = {
    "TWK": {"jumlah": 30, "passing_grade": 65, "skor_maks": 150, "deskripsi": "Tes Wawasan Kebangsaan"},
    "TIU": {"jumlah": 35, "passing_grade": 80, "skor_maks": 175, "deskripsi": "Tes Inteligensi Umum"},
    "TKP": {"jumlah": 45, "passing_grade": 166, "skor_maks": 225, "deskripsi": "Tes Karakteristik Pribadi"},
}
TOTAL_SOAL_SKD = 110
DURASI_MENIT_SKD = 100
SKOR_MAKS_SKD = 550

KETENTUAN_SKB = (
    "Seleksi Kompetensi Bidang (SKB) dilaksanakan setelah peserta dinyatakan lulus SKD "
    "dan masuk peringkat maksimal 3x jumlah kebutuhan jabatan. Bobot penilaian akhir: SKD 40% + SKB 60%."
)

TINGKAT_SOAL_OPTIONS = [
    "Basic / Standard",
    "Intermediate",
    "HOTS & FR",
]

PILIHAN_PAKET_OPTIONS = [
    "SKD",
    "SKB",
    "Bundling SKD + SKB",
]

LABEL_RUANG_OPTIONS = [
    "Ruang Member Reguler",
    "Ruang Member Premium",
    "Ruang Member VIP / Gold",
    "Simulasi Kilat Publik",
]

# Kontribusi Pengembangan Sistem & Verifikasi WA Resmi
PAYMENT_WA_NUMBER = "0857-6822-9932"
PAYMENT_WA_LINK = "https://wa.me/6285768229932"
DEFAULT_PAYMENT_INFO = {
    "PAYMENT_BANK_1": "BRI — 5733 0102 0163 535 a.n. Idi Hermansyah",
    "PAYMENT_BANK_2": "BSI — 1171168879 a.n. Idi Hermansyah",
    "PAYMENT_WA": PAYMENT_WA_NUMBER,
    "PAYMENT_NOTE": (
        "Pendaftaran Akun Member Premium & Gold sesuai paket pilihan WAJIB verifikasi "
        "via WhatsApp Admin (0857-6822-9932) dengan melampirkan bukti kontribusi pengembangan sistem."
    ),
}

# Kredensial Admin Utama
DEFAULT_ADMIN_EMAIL = "idihermansyah677@gmail.com"
DEFAULT_ADMIN_PASS = "Ped2nncdba**"
DEFAULT_ADMIN_NAME = "Idi Hermansyah (Admin Utama)"
