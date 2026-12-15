# -*- coding: utf-8 -*-
"""
config_regulasi.py
Konstanta Resmi & Matriks Kisi-Kisi Keputusan Menteri PANRB Nomor 674 Tahun 2026
Tentang Mekanisme Seleksi Pengadaan PNS dan Nilai Ambang Batas SKD TA 2026.
"""

APP_NAME = "Sahabat Try Out CPNS 2026"
APP_SUBTITLE = "Platform Simulasi CAT Berstandar BKN • KepmenPANRB No. 674 Tahun 2026"

# Akun Administrator Utama & Informasi Pembayaran Resmi
DEFAULT_ADMIN_EMAIL = "idihermansyah677@gmail.com"
DEFAULT_ADMIN_PASS  = "Ped2nncdba*"
ADMIN_WA_CONTACT    = "085290324023"

REKENING_PEMBAYARAN = (
    "Rek. BRI 5733 0102 0163 535 An. Idi Hermansyah / "
    "BSI 1171168879 An. Idi Hermansyah"
)

# Palet Warna Resmi UI
PALETTE = {
    "deep_navy": "#0A192F",
    "indigo": "#4F46E5",
    "gold": "#F59E0B",
    "teal": "#0D9488",
    "bg_light": "#F8FAFC",
    "surface": "#FFFFFF",
}

# Tingkat Kesulitan Soal (Spesifikasi Kalibrasi Kognitif)
DIFFICULTY_LEVELS = [
    "Basic / Standard (Dasar)",
    "Intermediate (Menengah)",
    "HOTS & FR (Tinggi / Field Report)"
]

# Kisi-Kisi Resmi Materi SKD (Diktum F.1 KepmenPANRB No. 674 Tahun 2026)
KISI_KISI_SKD_2026 = {
    "TWK": [
        "Nasionalisme",
        "Integritas",
        "Bela Negara",
        "Empat Konsensus Kebangsaan (Pancasila, UUD 1945, NKRI, Bhinneka Tunggal Ika)",
        "Bahasa Indonesia (Kebahasaan & Kemampuan Berbahasa)"
    ],
    "TIU": [
        "Kemampuan Verbal - Silogisme",
        "Kemampuan Verbal - Penalaran Induktif",
        "Kemampuan Verbal - Analitis",
        "Kemampuan Numerik - Berhitung",
        "Kemampuan Numerik - Deret Angka",
        "Kemampuan Numerik - Perbandingan Kuantitatif",
        "Kemampuan Numerik - Soal Cerita",
        "Kemampuan Figural - Serial",
        "Kemampuan Figural - Analogi",
        "Kemampuan Figural - Penalaran Matriks"
    ],
    "TKP": [
        "Pelayanan Publik",
        "Jejaring Kerja",
        "Sosial Budaya",
        "Adaptasi Terhadap Perkembangan TIK",
        "Profesionalisme",
        "Anti Radikalisme"
    ]
}

KISI_KISI_SKB_2026 = [
    "SKB - Kompetensi Teknis Jabatan Fungsional (JF)",
    "SKB - Kompetensi Teknis Jabatan Pelaksana",
    "SKB - Rumpun Teknologi Informasi & Pranata Komputer",
    "SKB - Rumpun Kesehatan, Dokter & Keperawatan",
    "SKB - Rumpun Pendidikan, Guru & Dosen",
    "SKB - Rumpun Ekonomi, Keuangan & Auditor",
    "SKB - Rumpun Hukum, Pemerintahan & Administrasi Publik",
    "SKB - Operasi Perhitungan Kuantitatif (Paket 80 Soal)"
]

# Nilai Ambang Batas & Skor Maksimal SKD (Diktum F.3 - F.5)
PASSING_GRADE_SKD = {
    "Umum": {"TWK": 65, "TIU": 80, "TKP": 166},
    "Cumlaude / Diaspora": {"TWK": 65, "TIU": 85, "TKP": 166},
    "Penyandang Disabilitas / Putra-Putri Papua": {"TWK": 60, "TIU": 60, "TKP": 166},
}

SKOR_MAKS_SKD = {"TWK": 150, "TIU": 175, "TKP": 225, "TOTAL": 550}
JUMLAH_SOAL_SKD = {"TWK": 30, "TIU": 35, "TKP": 45, "TOTAL": 110}

# Referensi Belajar untuk Rekomendasi Pasca-Ujian
REKOMENDASI_MATERI = {
    "TWK": "Perdalam implementasi nilai Pancasila, pasal-pasal kunci UUD NRI 1945, integritas ASN, bela negara, serta kaidah EYD V Bahasa Indonesia.",
    "TIU": "Latih kecepatan penarikan kesimpulan silogisme & penalaran induktif, pola deret bertingkat, perbandingan kuantitatif, dan rotasi figural.",
    "TKP": "Utamakan opsi jawaban yang mencerminkan pelayanan publik tanpa pamrih, kolaborasi jejaring kerja, etika TIK, dan ketegasan anti radikalisme.",
    "SKB": "Fokus pada regulasi PermenPANRB jabatan terkait, standar operasional prosedur teknis, serta ketelitian analisis studi kasus bidang formasi."
}
