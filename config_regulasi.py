"""
MODUL KONSTANTA & REGULASI RESMI KEPMENPANRB NOMOR 674 TAHUN 2026
Pengadaan Pegawai Negeri Sipil & Nilai Ambang Batas SKD TA 2026
"""

REGULASI_INFO = {
    "nomor": "Keputusan Menteri PANRB Nomor 674 Tahun 2026",
    "tentang": "Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas SKD TA 2026",
}

SKD_CONFIG = {
    "total_soal": 110,
    "durasi_reguler_menit": 100,
    "durasi_disabilitas_netra_menit": 130,
    "skor_maksimal_total": 550,
    "subtes": {
        "TWK": {
            "nama": "Tes Wawasan Kebangsaan",
            "jumlah_soal": 30,
            "ambang_batas": 65,
            "skor_maksimal": 150,
            "bobot_benar": 5,
            "bobot_salah_kosong": 0,
            "sub_materi": [
                "Nasionalisme",
                "Integritas",
                "Bela Negara",
                "Empat Konsensus Kebangsaan",
                "Bahasa Indonesia"
            ]
        },
        "TIU": {
            "nama": "Tes Intelegensia Umum",
            "jumlah_soal": 35,
            "ambang_batas": 80,
            "skor_maksimal": 175,
            "bobot_benar": 5,
            "bobot_salah_kosong": 0,
            "sub_materi": [
                "Verbal - Silogisme",
                "Verbal - Penalaran Induktif",
                "Verbal - Analitis",
                "Numerik - Berhitung",
                "Numerik - Deret Angka",
                "Numerik - Perbandingan Kuantitatif",
                "Numerik - Soal Cerita",
                "Figural - Serial",
                "Figural - Analogi",
                "Figural - Penalaran Matriks"
            ]
        },
        "TKP": {
            "nama": "Tes Karakteristik Pribadi",
            "jumlah_soal": 45,
            "ambang_batas": 166,
            "skor_maksimal": 225,
            "bobot_min": 1,
            "bobot_max": 5,
            "bobot_kosong": 0,
            "sub_materi": [
                "Pelayanan Publik",
                "Jejaring Kerja",
                "Sosial Budaya",
                "Adaptasi TIK",
                "Profesionalisme",
                "Anti Radikalisme"
            ]
        }
    }
}

SKB_CONFIG = {
    "durasi_reguler_menit": 90,
    "durasi_disabilitas_netra_menit": 120,
    "bobot_benar": 5,
    "bobot_salah_kosong": 0,
    "skema_jumlah": {
        "HITUNGAN_80": {"jumlah_soal": 80, "skor_maksimal": 400, "keterangan": "Jabatan dominan operasi perhitungan"},
        "NON_HITUNGAN_100": {"jumlah_soal": 100, "skor_maksimal": 500, "keterangan": "Jabatan tidak dominan operasi perhitungan"}
    },
    "afirmasi_kdkmp_knmp": {
        "syarat_tpk_minimal": 120,
        "persentase_tambahan": 0.10
    }
}

DIFFICULTY_LEVELS = {
    "Basic / Standard": "Menguji konsep dasar, definisi langsung, dan adaptasi waktu CAT BKN.",
    "Intermediate": "Menggabungkan 2-3 konsep analitis, deret bertingkat, serta opsi TKP berjenjang.",
    "HOTS & FR": "Higher-Order Thinking Skills & pola Field Report (FR) ujian BKN terkini."
}

ROLE_QUOTA_SPEC = {
    "Member Gratis": {
        "level_utama": "Basic / Standard",
        "paket_skd_jumlah": 1,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "deskripsi_akses": "Akses simulasi SKD 110 soal (100 menit) tingkat Basic / Standard + Simulasi Kilat 10 soal."
    },
    "Member Premium SKD": {
        "level_utama": "Intermediate",
        "paket_skd_jumlah": 5,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "deskripsi_akses": "Akses 5 Paket Try Out SKD (110 soal • 100 menit) tingkat Intermediate + Analisis Diagnostik Mendalam."
    },
    "Member Premium SKB": {
        "level_utama": "Intermediate",
        "paket_skd_jumlah": 0,
        "paket_skd_soal": 0,
        "paket_skd_menit": 0,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "deskripsi_akses": "Akses 5 Paket Try Out SKB Formasi (80/100 soal • 90 menit) tingkat Intermediate + Kalkulator Afirmasi."
    },
    "Member Gold (SKD & SKB)": {
        "level_utama": "HOTS & FR",
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "deskripsi_akses": "Akses VIP Penuh: 10 Paket Try Out SKD (110 soal) + 5 Paket Try Out SKB (100 soal) tingkat HOTS & FR."
    }
}
