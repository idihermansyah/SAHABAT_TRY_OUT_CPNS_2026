"""
MODUL KONSTANTA REGULASI RESMI:
KEPUTUSAN MENTERI PANRB NOMOR 674 TAHUN 2026
Tentang Mekanisme Seleksi Pengadaan PNS dan Nilai Ambang Batas SKD TA 2026.
"""

KEPMENPANRB_2026 = {
    "nomor_regulasi": "Keputusan Menteri PANRB Nomor 674 Tahun 2026",
    "skd": {
        "durasi_umum_menit": 100,
        "durasi_disabilitas_netra_menit": 130,
        "total_soal": 110,
        "nilai_maksimal_kumulatif": 550,
        "komponen": {
            "TWK": {
                "nama": "Tes Wawasan Kebangsaan",
                "jumlah_soal": 30,
                "ambang_batas": 65,
                "nilai_maksimal": 150,
                "bobot": "Benar = 5, Salah / Tidak Menjawab = 0",
                "sub_materi": {
                    "Nasionalisme": "Mampu memahami, menghayati, dan mengaktualisasikan nilai cinta tanah air, kesadaran berbangsa dan bernegara, penghargaan terhadap keberagaman, serta komitmen menjaga persatuan bangsa.",
                    "Integritas": "Keselarasan antara pikiran, perkataan, sikap, dan tindakan berdasarkan prinsip kejujuran, tanggung jawab, konsistensi, keteguhan moral, serta komitmen kepentingan negara.",
                    "Bela Negara": "Kecintaan kepada tanah air, kesetiaan kepada Pancasila sebagai ideologi negara, kerelaan berkorban, serta kemampuan awal bela negara guna menjaga kedaulatan negara.",
                    "Empat Konsensus Kebangsaan": "Pancasila sebagai dasar & ideologi negara, UUD NRI Tahun 1945 sebagai hukum dasar tertulis, NKRI sebagai bentuk negara, dan Bhinneka Tunggal Ika sebagai semboyan negara.",
                    "Bahasa Indonesia": "Pengetahuan kebahasaan (EYD V, kalimat efektif, diksi) dan kemampuan berbahasa Indonesia sebagai bahasa negara untuk memahami, mengevaluasi, dan merefleksi informasi."
                }
            },
            "TIU": {
                "nama": "Tes Intelegensia Umum",
                "jumlah_soal": 35,
                "ambang_batas": 80,
                "nilai_maksimal": 175,
                "bobot": "Benar = 5, Salah / Tidak Menjawab = 0",
                "sub_materi": {
                    "Verbal - Silogisme": "Bernalar secara deduktif dengan menghubungkan premis-premis yang diberikan untuk menarik satu kesimpulan logis yang pasti benar tanpa asumsi tambahan.",
                    "Verbal - Penalaran Induktif": "Mengidentifikasi pola hubungan, tren, atau prinsip umum dari serangkaian informasi terpisah untuk merumuskan generalisasi atau perkiraan paling berpeluang benar.",
                    "Verbal - Analitis": "Mengurai informasi kompleks, memetakan struktur hubungan antar variabel, serta menyusun atau mengevaluasi kombinasi keputusan valid berdasarkan syarat dan batasan.",
                    "Numerik - Berhitung": "Kemampuan operasi hitung aritmatika dan aljabar sederhana secara cepat dan akurat.",
                    "Numerik - Deret Angka": "Kemampuan melihat pola hubungan barisan dan deret bilangan.",
                    "Numerik - Perbandingan Kuantitatif": "Menarik kesimpulan hubungan kuantitatif berdasarkan dua atau tiga variabel data.",
                    "Numerik - Soal Cerita": "Melakukan analisis kuantitatif dari permasalahan kontekstual yang diberikan.",
                    "Figural - Serial": "Melihat pola hubungan perubahan dalam bentuk rangkaian gambar.",
                    "Figural - Analogi": "Bernalar melalui perbandingan dua gambar yang memiliki hubungan tertentu kemudian menerapkan konsep hubungan tersebut pada situasi lain.",
                    "Figural - Penalaran Matriks": "Memahami pola gambar melalui berbagai perspektif baris/kolom untuk menentukan elemen pelengkap yang tepat."
                }
            },
            "TKP": {
                "nama": "Tes Karakteristik Pribadi",
                "jumlah_soal": 45,
                "ambang_batas": 166,
                "nilai_maksimal": 225,
                "bobot": "Skala berjenjang 1, 2, 3, 4, 5 (Paling tepat = 5, paling rendah = 1), Tidak Menjawab = 0",
                "sub_materi": {
                    "Pelayanan Publik": "Menampilkan pelayanan terbaik kepada publik melalui sikap ramah, respons cekatan, tanpa pamrih, serta perbaikan kualitas berkelanjutan.",
                    "Jejaring Kerja": "Membangun dan memelihara kolaborasi internal dan eksternal yang mendorong peran aktif berbagai pihak mencapai tujuan organisasi.",
                    "Sosial Budaya": "Membangun hubungan sosial positif dengan menghargai keragaman latar belakang sosial budaya untuk mewujudkan komunitas harmonis.",
                    "Adaptasi TIK": "Menyesuaikan diri terhadap perkembangan teknologi informasi dan komunikasi melalui pemanfaatan TIK secara bijak dan etis.",
                    "Profesionalisme": "Menampilkan keahlian di bidangnya, mengedepankan akuntabilitas dan integritas, serta komitmen berkontribusi dalam organisasi.",
                    "Anti Radikalisme": "Berpikir dan bertindak bijak, menolak segala bentuk perilaku kekerasan/pemaksaan kehendak atas keyakinan pribadi, serta menjaga ideologi Pancasila."
                }
            }
        }
    },
    "skb": {
        "durasi_umum_menit": 90,
        "durasi_disabilitas_netra_menit": 120,
        "soal_hitungan_dominan": 80,
        "maksimal_hitungan_dominan": 400,
        "soal_non_hitungan": 100,
        "maksimal_non_hitungan": 500,
        "bobot": "Benar = 5, Salah / Tidak Menjawab = 0",
        "afirmasi_kdkmp_knmp": {
            "syarat_tpk_minimal": 120,
            "persentase_tambahan": 0.10,
            "keterangan": "Pelamar SDM Koperasi Desa/Kelurahan Merah Putih (KDKMP) & Kampung Nelayan Merah Putih (KNMP) dengan TPK >= 120 mendapat tambahan +10% dari nilai maksimal SKB (capped maksimal SKB)."
        }
    }
}

DIFFICULTY_LEVELS = {
    "Basic / Standard": {
        "kode": "BASIC",
        "label": "Basic / Standard (Dasar)",
        "deskripsi": "Menguji konsep fundamental, definisi langsung, aritmatika dasar, dan pembiasaan ritme timer CAT BKN.",
        "akses_tier": ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "Intermediate": {
        "kode": "INTERMEDIATE",
        "label": "Intermediate (Menengah)",
        "deskripsi": "Menggabungkan 2-3 konsep, penalaran analitis/induktif multi-langkah, serta gradasi skor TKP 1-5 yang halus.",
        "akses_tier": ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
    },
    "HOTS & FR": {
        "kode": "HOTS_FR",
        "label": "HOTS & FR (Tinggi / Field Report)",
        "deskripsi": "Higher-Order Thinking Skills & soal gaya Field Report (FR) ujian terkini dengan studi kasus kompleks.",
        "akses_tier": ["Member Gold (SKD & SKB)", "Member Operator", "Admin Utama"]
    }
}

ROLE_QUOTA_SPEC = {
    "Member Gratis": {
        "paket_skd_jumlah": 1,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "simulasi_kilat": "10 Soal • 10 Menit",
        "level_utama": "Basic / Standard",
        "deskripsi_akses": "1 Try Out SKD Dasar (110 Soal • 100 Menit) + Simulasi Kilat (10 Soal • 10 Menit) tingkat Basic / Standard."
    },
    "Member Premium SKD": {
        "paket_skd_jumlah": 5,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "simulasi_kilat": "10 Soal • 10 Menit",
        "level_utama": "Intermediate",
        "deskripsi_akses": "5 Try Out SKD Intermediate (110 Soal • 100 Menit) + Simulasi Kilat (10 Soal • 10 Menit) + Evaluasi Nilai SKD 2024."
    },
    "Member Premium SKB": {
        "paket_skd_jumlah": 0,
        "paket_skd_soal": 0,
        "paket_skd_menit": 0,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "simulasi_kilat": "10 Soal • 10 Menit",
        "level_utama": "Intermediate",
        "deskripsi_akses": "5 Try Out SKB Intermediate (100 Soal • 90 Menit / 80 Soal Hitungan) + Kalkulator Afirmasi +10% KDKMP/KNMP."
    },
    "Member Gold (SKD & SKB)": {
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "simulasi_kilat": "10 Soal • 10 Menit",
        "level_utama": "HOTS & FR",
        "deskripsi_akses": "10 Try Out SKD HOTS & FR (110 Soal • 100 Menit) + 5 Try Out SKB HOTS & FR (100 Soal • 90 Menit) + Simulasi Kilat."
    }
}
