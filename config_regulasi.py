# -*- coding: utf-8 -*-
"""
config_regulasi.py
Konstanta Resmi, Matriks Kisi-Kisi, Pembobotan, dan Nilai Ambang Batas
Keputusan Menteri PANRB Nomor 674 Tahun 2026
Tentang Mekanisme Seleksi Pengadaan PNS dan Nilai Ambang Batas SKD TA 2026.
"""

APP_NAME = "Sahabat Try Out CPNS 2026"
APP_SUBTITLE = "Platform Simulasi CAT Berstandar BKN • KepmenPANRB No. 674 Tahun 2026"

# Akun Administrator Utama & Kontak Verifikasi Resmi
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

# Spesifikasi Klasifikasi Tingkat Kesulitan Soal (difficulty_level)
DIFFICULTY_LEVELS = [
    "Basic / Standard (Dasar)",
    "Intermediate (Menengah)",
    "HOTS & FR (Tinggi / Field Report)"
]

# Kisi-Kisi Resmi Materi SKD (Diktum F.1 KepmenPANRB No. 674 Tahun 2026)
KISI_KISI_SKD_2026 = {
    "TWK": [
        "1) Nasionalisme",
        "2) Integritas",
        "3) Bela Negara",
        "4) Empat Konsensus Kebangsaan (Pancasila, UUD 1945, NKRI, Bhinneka Tunggal Ika)",
        "5) Bahasa Indonesia (Kebahasaan & Kemampuan Berbahasa)"
    ],
    "TIU": [
        "1a) Kemampuan Verbal - Silogisme",
        "1b) Kemampuan Verbal - Penalaran Induktif",
        "1c) Kemampuan Verbal - Analitis",
        "2a) Kemampuan Numerik - Berhitung",
        "2b) Kemampuan Numerik - Deret Angka",
        "2c) Kemampuan Numerik - Perbandingan Kuantitatif",
        "2d) Kemampuan Numerik - Soal Cerita",
        "3a) Kemampuan Figural - Serial",
        "3b) Kemampuan Figural - Analogi",
        "3c) Kemampuan Figural - Penalaran Matriks"
    ],
    "TKP": [
        "1) Pelayanan Publik",
        "2) Jejaring Kerja",
        "3) Sosial Budaya",
        "4) Adaptasi Terhadap Perkembangan TIK",
        "5) Profesionalisme",
        "6) Anti Radikalisme"
    ]
}

# Kisi-Kisi Materi SKB (Diktum G.1 - G.4 KepmenPANRB No. 674 Tahun 2026)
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
    "SDM KDKMP / KNMP": {"TWK": 65, "TIU": 80, "TKP": 166},
}

SKOR_MAKS_SKD = {"TWK": 150, "TIU": 175, "TKP": 225, "TOTAL": 550}
JUMLAH_SOAL_SKD = {"TWK": 30, "TIU": 35, "TKP": 45, "TOTAL": 110}

# Referensi Strategi Belajar untuk Rekomendasi Pasca-Ujian
REKOMENDASI_MATERI = {
    "TWK": (
        "Perdalam implementasi nilai Pancasila, pasal-pasal kunci UUD NRI 1945, "
        "integritas & anti-korupsi ASN, bela negara, serta kaidah EYD V Bahasa Indonesia."
    ),
    "TIU": (
        "Latih kecepatan penarikan kesimpulan silogisme & penalaran induktif (generalisasi tren), "
        "pola deret bertingkat, perbandingan kuantitatif, analitis syarat batas, serta rotasi figural."
    ),
    "TKP": (
        "Utamakan opsi jawaban yang mencerminkan pelayanan publik tanpa pamrih, kolaborasi "
        "jejaring kerja lintas unit, etika TIK, dan ketegasan prosedural anti radikalisme."
    ),
    "SKB": (
        "Fokus pada regulasi PermenPANRB jabatan terkait, standar operasional prosedur teknis, "
        "serta ketelitian analisis studi kasus dan perhitungan bidang formasi."
    )
}
