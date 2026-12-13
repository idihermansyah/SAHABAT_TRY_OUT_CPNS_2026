"""
MODUL REGULASI KEPMENPANRB NOMOR 674 TAHUN 2026
Menyimpan seluruh spesifikasi materi SKD, SKB, pembobotan, durasi waktu,
afirmasi SDM KDKMP/KNMP, dan klasifikasi tingkat kesulitan soal.
"""

KEPMENPANRB_2026 = {
    "nomor": "Keputusan Menteri PANRB Nomor 674 Tahun 2026",
    "tentang": "Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas Seleksi Kompetensi Dasar Tahun Anggaran 2026",
    "skd": {
        "total_soal": 110,
        "nilai_maksimal": 550,
        "durasi_umum_menit": 100,
        "durasi_disabilitas_netra_menit": 130,
        "komponen": {
            "TWK": {
                "nama": "Tes Wawasan Kebangsaan",
                "jumlah_soal": 30,
                "nilai_maksimal": 150,
                "ambang_batas_umum": 65,
                "bobot_benar": 5,
                "bobot_salah": 0,
                "sub_materi": {
                    "Nasionalisme": "Mampu mewujudkan kepentingan nasional melalui cita-cita dan tujuan yang sama dengan tetap mempertahankan identitas nasional.",
                    "Integritas": "Mampu menjunjung tinggi kejujuran, ketangguhan, komitmen dan konsistensi sebagai satu kesatuan sikap untuk mencapai tujuan nasional.",
                    "Bela Negara": "Mampu berperan aktif dalam mempertahankan eksistensi bangsa dan negara.",
                    "Empat Konsensus Kebangsaan": "Pancasila, UUD NRI Tahun 1945, NKRI, dan Bhinneka Tunggal Ika.",
                    "Bahasa Indonesia": "Pengetahuan kebahasaan dan kemampuan menggunakan bahasa Indonesia dengan baik/benar untuk memahami, menggunakan, mengevaluasi, dan merefleksi informasi."
                }
            },
            "TIU": {
                "nama": "Tes Intelegensia Umum",
                "jumlah_soal": 35,
                "nilai_maksimal": 175,
                "ambang_batas_umum": 80,
                "bobot_benar": 5,
                "bobot_salah": 0,
                "sub_materi": {
                    "Verbal - Silogisme": "Bernalar secara deduktif dari premis-premis yang diberikan tanpa menambah asumsi di luar informasi.",
                    "Verbal - Penalaran Induktif": "Mengidentifikasi pola hubungan, tren, atau prinsip umum dari rangkaian informasi terpisah untuk merumuskan generalisasi paling berpeluang benar.",
                    "Verbal - Analitis": "Mengurai informasi kompleks, memetakan struktur hubungan antar variabel, serta menyusun kombinasi keputusan valid.",
                    "Numerik - Berhitung": "Mengukur kemampuan hitung sederhana.",
                    "Numerik - Deret Angka": "Melihat pola hubungan angka.",
                    "Numerik - Perbandingan Kuantitatif": "Menarik kesimpulan berdasarkan dua atau tiga data kuantitatif.",
                    "Numerik - Soal Cerita": "Melakukan analisis kuantitatif dari informasi yang diberikan.",
                    "Figural - Serial": "Melihat pola hubungan dalam bentuk gambar.",
                    "Figural - Analogi": "Bernalar melalui perbandingan dua gambar yang memiliki hubungan tertentu lalu menerapkannya pada situasi lain.",
                    "Figural - Penalaran Matriks": "Memahami pola melalui berbagai perspektif untuk menyelesaikan permasalahan."
                }
            },
            "TKP": {
                "nama": "Tes Karakteristik Pribadi",
                "jumlah_soal": 45,
                "nilai_maksimal": 225,
                "ambang_batas_umum": 166,
                "bobot_min": 1,
                "bobot_max": 5,
                "bobot_kosong": 0,
                "sub_materi": {
                    "Pelayanan Publik": "Menampilkan perilaku keramahtamahan dalam bekerja yang efektif agar bisa memenuhi kebutuhan dan kepuasan orang lain.",
                    "Jejaring Kerja": "Mampu membangun dan membina hubungan, bekerja sama, berbagi informasi dan berkolaborasi secara efektif.",
                    "Sosial Budaya": "Mampu beradaptasi dan bekerja secara efektif dalam masyarakat majemuk.",
                    "Adaptasi TIK": "Mampu memanfaatkan teknologi informasi secara efektif dan etis untuk meningkatkan kinerja.",
                    "Profesionalisme": "Mampu melaksanakan tugas dan fungsi sesuai tuntutan jabatan dengan akuntabilitas tinggi.",
                    "Anti Radikalisme": "Berpikir dan bertindak bijak, menolak kekerasan/pemaksaan kehendak atas keyakinan pribadi, serta menerima perbedaan ideologi yang tidak bertentangan dengan ideologi bangsa."
                }
            }
        }
    },
    "skb": {
        "durasi_umum_menit": 90,
        "durasi_disabilitas_netra_menit": 120,
        "soal_dominan_hitungan": 80,
        "maks_dominan_hitungan": 400,
        "soal_non_hitungan": 100,
        "maks_non_hitungan": 500,
        "bobot_benar": 5,
        "bobot_salah": 0,
        "afirmasi_kdkmp_knmp": {
            "syarat_tpk_min": 120,
            "persentase_tambahan": 0.10,
            "keterangan": "Pelamar SDM Koperasi Desa/Kelurahan Merah Putih (KDKMP) dan Kampung Nelayan Merah Putih (KNMP) dengan TPK >= 120 mendapat tambahan 10% dari nilai maksimal SKB (capped pada nilai maksimal SKB)."
        }
    }
}

DIFFICULTY_LEVELS = {
    "Basic / Standard": {
        "kode": "BASIC",
        "label": "Basic / Standard (Dasar)",
        "deskripsi": "Menguji fakta fundamental, definisi langsung, aritmatika dasar, dan situasional lugas untuk melatih kecepatan timer CAT.",
        "akses_tier": ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "Intermediate": {
        "kode": "INTERMEDIATE",
        "label": "Intermediate (Menengah)",
        "deskripsi": "Menggabungkan 2-3 konsep, penalaran logis multi-langkah, pola figural, serta gradasi skor TKP 1-5.",
        "akses_tier": ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "HOTS & FR": {
        "kode": "HOTS_FR",
        "label": "HOTS & FR (Tinggi / Field Report)",
        "deskripsi": "Higher-Order Thinking Skills & soal gaya Field Report (FR) ujian BKN terkini yang menuntut analisis dan sintesis mendalam.",
        "akses_tier": ["Member Gold (SKD & SKB)"]
    }
}

ROLE_QUOTA_SPEC = {
    "Member Gratis": {
        "deskripsi_akses": "Try Out SKD Dasar (110 Soal • 100 Menit) + Simulasi Mini 10 Soal (10 Menit) | Level: Basic / Standard",
        "paket_skd": 1,
        "paket_skb": 0,
        "level_soal": "Basic / Standard",
        "durasi_skd": 100,
        "durasi_skb": 0
    },
    "Member Premium SKD": {
        "deskripsi_akses": "5 Paket Try Out SKD (110 Soal • 100 Menit) + Simulasi Mini 10 Soal (10 Menit) | Level: Intermediate (Menengah)",
        "paket_skd": 5,
        "paket_skb": 0,
        "level_soal": "Intermediate",
        "durasi_skd": 100,
        "durasi_skb": 0
    },
    "Member Premium SKB": {
        "deskripsi_akses": "5 Paket Try Out SKB (100 Soal • 90 Menit) + Simulasi Mini 10 Soal (10 Menit) | Level: Intermediate (Menengah)",
        "paket_skd": 0,
        "paket_skb": 5,
        "level_soal": "Intermediate",
        "durasi_skd": 0,
        "durasi_skb": 90
    },
    "Member Gold (SKD & SKB)": {
        "deskripsi_akses": "10 Paket SKD (110 Soal • 100 Menit) + 5 Paket SKB (100 Soal • 90 Menit) + Simulasi Mini 10 Soal (10 Menit) | Level: HOTS & FR (Tinggi)",
        "paket_skd": 10,
        "paket_skb": 5,
        "level_soal": "HOTS & FR",
        "durasi_skd": 100,
        "durasi_skb": 90
    }
}

ALL_SUB_MATERI_LIST = (
    list(KEPMENPANRB_2026["skd"]["komponen"]["TWK"]["sub_materi"].keys())
    + list(KEPMENPANRB_2026["skd"]["komponen"]["TIU"]["sub_materi"].keys())
    + list(KEPMENPANRB_2026["skd"]["komponen"]["TKP"]["sub_materi"].keys())
    + [
        "Kompetensi Bidang JF - Tata Kelola TI",
        "Kompetensi Bidang JF - Basis Data & Keamanan",
        "Kompetensi Bidang JF - Regulasi & Kebijakan Publik",
        "Kompetensi Bidang Pelaksana - Administrasi & Pelayanan"
    ]
)
