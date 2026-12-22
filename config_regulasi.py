"""Konfigurasi Visual, Tipografi, Pembayaran, dan Regulasi CAT BKN 2026."""

APP_TITLE = "Sahabat Try Out CPNS 2026"
APP_SUBTITLE = "Platform Simulasi CAT BKN Multi-Role • Super Elegan & Terintegrasi Database"
REGULASI_REF = "KepmenPANRB No. 674 Tahun 2026"

THEME = {
    "navy": "#0A192F",
    "indigo": "#4F46E5",
    "gold": "#F59E0B",
    "teal": "#0D9488",
    "bg_light": "#F8FAFC",
    "surface": "#FFFFFF",
    "text_main": "#0F172A",
    "text_muted": "#475569",
    "border": "#E2E8F0",
}

PASSING_GRADE_SKD = {
    "TWK": 65,
    "TIU": 80,
    "TKP": 166,
}

KOMPOSISI_SOAL_SKD = {
    "TWK": 30,
    "TIU": 35,
    "TKP": 45,
}

SKOR_MAKSIMAL_SKD = {
    "TWK": 150,
    "TIU": 175,
    "TKP": 225,
    "TOTAL": 550,
}

KETENTUAN_SKB = {
    "durasi_umum_menit": 90,
    "durasi_disabilitas_netra_menit": 120,
    "jumlah_soal_dominan_hitung": 80,
    "jumlah_soal_non_hitung": 100,
    "bobot_benar": 5,
    "bobot_salah_atau_kosong": 0,
    "skor_maks_dominan_hitung": 400,
    "skor_maks_non_hitung": 500,
}

DEFAULT_ROLES = [
    "SKD Reguler",
    "SKD & SKB Gold",
    "Operator",
    "Admin",
]

TINGKAT_SOAL_OPTIONS = [
    "Basic / Standard",
    "Intermediate",
    "HOTS & FR",
]

PILIHAN_PAKET_OPTIONS = [
    "SKD",
    "SKB",
    "PPPK GURU",
    "PPPK TEKNIS",
    "SEKOLAH KEDINASAN",
    "SEKOLAH RAKYAT",
]

PAYMENT_CONFIG = {
    "wa_number": "6285768229932",
    "wa_display": "0857-6822-9932",
    "rekening": [
        {"bank": "BRI", "nomor": "5733 0102 0163 535", "atas_nama": "Idi Hermansyah"},
        {"bank": "BSI", "nomor": "1171168879", "atas_nama": "Idi Hermansyah"},
    ],
}
