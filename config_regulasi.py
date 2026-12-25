# config_regulasi.py — Konfigurasi Identitas, Regulasi BKN, & Pembayaran Resmi

APP_TITLE = "Sahabat Try Out CPNS 2026"
APP_SUBTITLE = "Platform Simulasi CAT BKN Multi-Role"

# Palet Warna Resmi
COLOR_NAVY = "#0A192F"
COLOR_INDIGO = "#4F46E5"
COLOR_GOLD = "#F59E0B"
COLOR_TEAL = "#0D9488"
COLOR_BG = "#F8FAFC"

# Akun Admin Default
DEFAULT_ADMIN_EMAIL = "idihermansyah677@gmail.com"
DEFAULT_ADMIN_PASS = "Ped2nncdba**"
DEFAULT_ADMIN_NAME = "Idi Hermansyah (Admin Utama)"

# Info Pembayaran & Verifikasi WA Resmi
PAYMENT_WA = "0857-6822-9932"
PAYMENT_WA_LINK = "https://wa.me/6285768229932"
DEFAULT_BANK_1 = "BRI 5733 0102 0163 535 a.n. Idi Hermansyah"
DEFAULT_BANK_2 = "BSI 1171168879 a.n. Idi Hermansyah"

# Komposisi & Nilai Ambang Batas Resmi SKD BKN
SKD_CONFIG = {
    "TWK": {"jumlah": 30, "pg": 65, "maks": 150, "label": "Tes Wawasan Kebangsaan"},
    "TIU": {"jumlah": 35, "pg": 80, "maks": 175, "label": "Tes Intelegensia Umum"},
    "TKP": {"jumlah": 45, "pg": 166, "maks": 225, "label": "Tes Karakteristik Pribadi"},
}
TOTAL_SOAL_SKD = 110
TOTAL_MAKS_SKD = 550
DURASI_SKD_MENIT = 100

KETENTUAN_SKB = (
    "ℹ️ **Ketentuan SKD & SKB CPNS 2026**: Peserta wajib memenuhi Nilai Ambang Batas "
    "(TWK 65, TIU 80, TKP 166) untuk melaju ke tahap Seleksi Kompetensi Bidang (SKB). "
    "Daftar Akun Member Premium & Gold wajib verifikasi via WhatsApp "
    f"**{PAYMENT_WA}** setelah melakukan kontribusi pengembangan sistem."
)

TINGKAT_SOAL_OPTIONS = ["Basic / Standard", "Intermediate", "HOTS & FR"]
PILIHAN_PAKET_OPTIONS = [
    "Paket Gratis",
    "Paket Basic",
    "Paket Intermediate",
    "Paket Premium",
    "Paket Gold",
]
LABEL_RUANG_OPTIONS = [
    "Ruang Try Out Member — SKD 110 Butir",
    "Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
]

TEMPLATE_SOAL_COLUMNS = [
    "Pilihan Paket",
    "kategori",
    "tingkat_kesulitan",
    "pertanyaan",
    "Upload_Gambar_Pertanyaan",
    "opsi_a",
    "Gambar_opsi_a",
    "opsi_b",
    "Gambar_opsi_b",
    "opsi_c",
    "Gambar_opsi_c",
    "opsi_d",
    "Gambar_opsi_d",
    "opsi_e",
    "Gambar_opsi_e",
    "kunci",
    "Bobot_nilai",
    "penjelasan",
    "Gambar_opsi_penjelasan",
]
