"""
MODUL KONSTANTA REGULASI RESMI PENGADAAN PNS TA 2026
Berdasarkan Keputusan Menteri PANRB Republik Indonesia Nomor 674 Tahun 2026
Tentang Mekanisme Seleksi Pengadaan PNS dan Nilai Ambang Batas SKD TA 2026.
"""

REGULASI_META = {
    "nomor": "Keputusan Menteri PANRB Nomor 674 Tahun 2026",
    "tentang": "Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas Seleksi Kompetensi Dasar Tahun Anggaran 2026",
    "admin_verifikasi_email": "idihermansyah677@gmail.com",
    "admin_verifikasi_wa": "085290324023",
    "rekening_resmi": "BRI 5733 0102 0163 535 An. Idi Hermansyah / BSI 1171168879 An. Idi Hermansyah"
}

# Ketentuan SKD (Diktum F.1, F.2, F.3, F.4, F.5)
SKD_SPEC = {
    "durasi_reguler_menit": 100,
    "durasi_disabilitas_netra_menit": 130,
    "total_soal": 110,
    "nilai_maksimal_total": 550,
    "subtes": {
        "TWK": {
            "nama": "Tes Wawasan Kebangsaan",
            "jumlah_soal": 30,
            "bobot_benar": 5,
            "bobot_salah_kosong": 0,
            "nilai_maksimal": 150,
            "passing_grade_umum": 65,
            "kisi_kisi": [
                "Nasionalisme",
                "Integritas",
                "Bela Negara",
                "Empat Konsensus Kebangsaan (Pancasila, UUD 1945, NKRI, Bhinneka Tunggal Ika)",
                "Bahasa Indonesia (Kebahasaan & Kemampuan Berbahasa)"
            ]
        },
        "TIU": {
            "nama": "Tes Intelegensia Umum",
            "jumlah_soal": 35,
            "bobot_benar": 5,
            "bobot_salah_kosong": 0,
            "nilai_maksimal": 175,
            "passing_grade_umum": 80,
            "kisi_kisi": [
                "Verbal: Silogisme",
                "Verbal: Penalaran Induktif",
                "Verbal: Analitis",
                "Numerik: Berhitung",
                "Numerik: Deret Angka",
                "Numerik: Perbandingan Kuantitatif",
                "Numerik: Soal Cerita",
                "Figural: Serial",
                "Figural: Analogi",
                "Figural: Penalaran Matriks"
            ]
        },
        "TKP": {
            "nama": "Tes Karakteristik Pribadi",
            "jumlah_soal": 45,
            "bobot_min": 1,
            "bobot_maks": 5,
            "bobot_kosong": 0,
            "nilai_maksimal": 225,
            "passing_grade_umum": 166,
            "kisi_kisi": [
                "Pelayanan Publik",
                "Jejaring Kerja",
                "Sosial Budaya",
                "Adaptasi terhadap Perkembangan TIK",
                "Profesionalisme",
                "Anti Radikalisme"
            ]
        }
    }
}

# Ketentuan SKB (Diktum G.3, G.4, G.5, G.6, G.7)
SKB_SPEC = {
    "durasi_reguler_menit": 90,
    "durasi_disabilitas_netra_menit": 120,
    "bobot_benar": 5,
    "bobot_salah_kosong": 0,
    "skema_jumlah_soal": {
        "HITUNGAN_80": {
            "jumlah_soal": 80,
            "nilai_maksimal": 400,
            "keterangan": "Jabatan dengan materi SKB dominan memuat operasi perhitungan"
        },
        "NON_HITUNGAN_100": {
            "jumlah_soal": 100,
            "nilai_maksimal": 500,
            "keterangan": "Jabatan dengan materi SKB tidak dominan memuat operasi perhitungan"
        }
    },
    "afirmasi_kdkmp_knmp": {
        "syarat_tpk_minimal": 120,
        "persentase_tambahan": 0.10,
        "keterangan": "Pelamar SDM Koperasi Desa/Kelurahan Merah Putih (KDKMP) dan Kampung Nelayan Merah Putih (KNMP) diberikan penambahan nilai sebesar 10% dari nilai maksimal SKB (dibatasi nilai maksimal SKB)."
    }
}

# Spesifikasi Klasifikasi Tingkat Kesulitan Soal (Difficulty Level)
DIFFICULTY_LEVELS = {
    "BASIC": {
        "kode": "Basic / Standard",
        "label": "Basic / Standard (Dasar)",
        "deskripsi": "Menguji fakta fundamental, definisi langsung, aritmatika sederhana, dan pemahaman awal regulasi.",
        "akses_tier": ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "INTERMEDIATE": {
        "kode": "Intermediate",
        "label": "Intermediate (Menengah)",
        "deskripsi": "Menggabungkan 2–3 konsep sekaligus, penalaran deduktif/induktif multi-langkah, serta pembeda halus opsi TKP 1–5.",
        "akses_tier": ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "HOTS_FR": {
        "kode": "HOTS & FR",
        "label": "HOTS & FR (Tinggi / Field Report)",
        "deskripsi": "Higher-Order Thinking Skills & soal gaya Field Report (FR) BKN terkini berbasis analisis kasus mendalam.",
        "akses_tier": ["Member Gold (SKD & SKB)"]
    }
}

# Spesifikasi Kuota Try Out per Role Member
ROLE_QUOTA_SPEC = {
    "Member Gratis": {
        "level_utama": "Basic / Standard",
        "paket_skd_jumlah": 1,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "deskripsi_akses": "Try Out SKD Dasar (110 Soal • 100 Menit • Basic / Standard) + Simulasi Kilat 10 Soal (10 Menit)."
    },
    "Member Premium SKD": {
        "level_utama": "Intermediate",
        "paket_skd_jumlah": 5,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "deskripsi_akses": "5 Try Out SKD Intermediate (110 Soal • 100 Menit) + Pembahasan Lengkap & Analitik Diagnostik."
    },
    "Member Premium SKB": {
        "level_utama": "Intermediate",
        "paket_skd_jumlah": 0,
        "paket_skd_soal": 0,
        "paket_skd_menit": 0,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "deskripsi_akses": "5 Try Out SKB Intermediate (100 Soal • 90 Menit) + Simulasi Kompetensi Bidang & Afirmasi +10%."
    },
    "Member Gold (SKD & SKB)": {
        "level_utama": "HOTS & FR",
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "deskripsi_akses": "VIP Bundling: 10 Try Out SKD HOTS & FR (110 Soal • 100 Menit) + 5 Try Out SKB HOTS & FR (100 Soal • 90 Menit)."
    }
}

# Panduan Rekomendasi Peningkatan Pengetahuan per Sub-Materi
REKOMENDASI_MATERI_MAP = {
    "TWK": {
        "fokus": "Nasionalisme, Integritas, Bela Negara, Empat Konsensus Kebangsaan (Pancasila, UUD 1945, NKRI, Bhinneka Tunggal Ika), serta Kaidah Bahasa Indonesia (EYD V & Penalaran Wacana).",
        "aksi": "Pelajari kembali pasal-pasal kunci UUD NRI 1945 pasca-amandemen, studi kasus integritas ASN (UU ASN & antikorupsi), serta latihan pembedahan ide pokok dan kalimat efektif Bahasa Indonesia."
    },
    "TIU": {
        "fokus": "Penalaran Verbal (Silogisme, Penalaran Induktif, Analitis), Kemampuan Numerik (Berhitung, Deret, Perbandingan Kuantitatif, Soal Cerita), dan Figural (Serial, Analogi, Matriks).",
        "aksi": "Latih penarikan kesimpulan deduktif/induktif tanpa asumsi luar teks, hafalkan pola pecahan/persentase istimewa, serta biasakan manajemen waktu maksimal 45 detik per butir TIU."
    },
    "TKP": {
        "fokus": "Pelayanan Publik, Jejaring Kerja, Sosial Budaya, Adaptasi TIK, Profesionalisme, dan Anti Radikalisme (Skala Bobot 1–5).",
        "aksi": "Prioritaskan opsi yang menunjukkan solusi proaktif, kolaboratif, taat prosedur hukum, memanfaatkan teknologi secara etis, dan menolak tegas intoleransi/radikalisme."
    },
    "SKB": {
        "fokus": "Penguasaan Kompetensi Teknis Jabatan Fungsional / Pelaksana sesuai PermenPANRB dan regulasi instansi pembina.",
        "aksi": "Peta ulang kisi-kisi Jabatan Fungsional tujuan, latih soal studi kasus regulasi teknis terkini, serta kuasai standar operasional prosedur (SOP) jabatan."
    }
}
