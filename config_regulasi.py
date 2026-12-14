# ==============================================================================
# MODUL KONFIGURASI REGULASI RESMI KEPMENPANRB NOMOR 674 TAHUN 2026
# ==============================================================================

REGULASI_INFO = {
    "nomor": "Keputusan Menteri PANRB Nomor 674 Tahun 2026",
    "tentang": "Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas SKD TA 2026",
    "tahun_anggaran": 2026,
    "admin_email": "idihermansyah677@gmail.com",
    "admin_wa": "085290324023",
    "rekening_pembayaran": (
        "Rekening BRI: 5733 0102 0163 535 An. Idi Hermansyah | "
        "Rekening BSI: 1171168879 An. Idi Hermansyah"
    ),
}

# Diktum F.1, F.3, F.4, F.5: Struktur Soal & Pembobotan Nilai SKD
SKD_SPEC = {
    "total_soal": 110,
    "durasi_reguler_menit": 100,
    "durasi_disabilitas_netra_menit": 130,
    "skor_maksimal_total": 550,
    "subtes": {
        "TWK": {
            "nama": "Tes Wawasan Kebangsaan",
            "jumlah_soal": 30,
            "bobot_benar": 5,
            "bobot_salah": 0,
            "bobot_kosong": 0,
            "skor_maksimal": 150,
            "ambang_batas_umum": 65,
            "kisi_kisi": [
                "Nasionalisme (Cinta tanah air, kesadaran berbangsa & bernegara, penghargaan keberagaman)",
                "Integritas (Keselarasan pikiran, perkataan, sikap, kejujuran, tanggung jawab, keteguhan moral)",
                "Bela Negara (Kecintaan tanah air, kesetiaan Pancasila, kerelaan berkorban, kemampuan awal bela negara)",
                "Empat Konsensus Kebangsaan (Pancasila, UUD NRI Tahun 1945, NKRI, Bhinneka Tunggal Ika)",
                "Bahasa Indonesia (Kebahasaan & kemampuan berbahasa Indonesia untuk memahami, mengevaluasi, merefleksi informasi)",
            ],
        },
        "TIU": {
            "nama": "Tes Intelegensia Umum",
            "jumlah_soal": 35,
            "bobot_benar": 5,
            "bobot_salah": 0,
            "bobot_kosong": 0,
            "skor_maksimal": 175,
            "ambang_batas_umum": 80,
            "kisi_kisi": [
                "Kemampuan Verbal — Silogisme (Penalaran deduktif dari premis tanpa asumsi luar)",
                "Kemampuan Verbal — Penalaran Induktif (Identifikasi pola hubungan, tren, generalisasi berpeluang benar)",
                "Kemampuan Verbal — Analitis (Mengurai informasi kompleks, memetakan variabel, evaluasi syarat & batasan)",
                "Kemampuan Numerik — Berhitung (Operasi hitung sederhana)",
                "Kemampuan Numerik — Deret Angka (Pola hubungan barisan angka)",
                "Kemampuan Numerik — Perbandingan Kuantitatif (Kesimpulan dari dua atau tiga data kuantitatif)",
                "Kemampuan Numerik — Soal Cerita (Analisis kuantitatif dari informasi kontekstual)",
                "Kemampuan Figural — Serial (Pola hubungan dalam bentuk gambar)",
                "Kemampuan Figural — Analogi (Perbandingan dua gambar & penerapan konsep ke situasi lain)",
                "Kemampuan Figural — Penalaran Matriks (Pemahaman pola dari berbagai perspektif)",
            ],
        },
        "TKP": {
            "nama": "Tes Karakteristik Pribadi",
            "jumlah_soal": 45,
            "bobot_min": 1,
            "bobot_max": 5,
            "bobot_kosong": 0,
            "skor_maksimal": 225,
            "ambang_batas_umum": 166,
            "kisi_kisi": [
                "Pelayanan Publik (Ramah, cekatan, tanpa pamrih, perbaikan kualitas layanan berkesinambungan)",
                "Jejaring Kerja (Kolaborasi internal & eksternal untuk mencapai tujuan organisasi)",
                "Sosial Budaya (Hubungan sosial positif & penghargaan keragaman latar belakang)",
                "Adaptasi Teknologi Informasi dan Komunikasi (Pemanfaatan TIK secara bijak & etis)",
                "Profesionalisme (Keahlian bidang, akuntabilitas, integritas, komitmen kontribusi organisasi)",
                "Anti Radikalisme (Bijak, menolak kekerasan/pemaksaan kehendak, menerima perbedaan ideologi sesuai Pancasila)",
            ],
        },
    },
}

# Diktum G.1 s.d. G.7: Struktur Soal & Pembobotan Nilai SKB
SKB_SPEC = {
    "durasi_reguler_menit": 90,
    "durasi_disabilitas_netra_menit": 120,
    "jumlah_soal_hitungan": 80,
    "jumlah_soal_non_hitungan": 100,
    "bobot_benar": 5,
    "bobot_salah": 0,
    "bobot_kosong": 0,
    "afirmasi_kdkmp_knmp_persen": 0.10,
}

# Spesifikasi Klasifikasi Tingkat Kesulitan Soal (difficulty_level)
DIFFICULTY_LEVELS = {
    "Basic / Standard (Dasar)": {
        "kode": "BASIC",
        "warna": "#0D9488",
        "deskripsi": "Menguji konsep fundamental, definisi langsung, dan adaptasi kecepatan CAT 110 soal / 100 menit.",
    },
    "Intermediate (Menengah)": {
        "kode": "INTERMEDIATE",
        "warna": "#4F46E5",
        "deskripsi": "Menggabungkan 2-3 konsep, penalaran analitis/induktif bertingkat, serta pembedaan halus opsi TKP (1-5).",
    },
    "HOTS & FR (Tinggi / Field Report)": {
        "kode": "HOTS_FR",
        "warna": "#F59E0B",
        "deskripsi": "Higher-Order Thinking Skills & soal gaya Field Report (FR) ujian terkini berbasis sintesis multi-aturan.",
    },
}

# Nilai Ambang Batas berdasarkan Jenis Penetapan Formasi (Diktum F.6.a.4)
PASSING_GRADE_FORMASI = {
    "Umum": {"TWK": 65, "TIU": 80, "TKP": 166},
    "Cumlaude / Lulusan Terbaik": {"TWK": 65, "TIU": 85, "TKP": 166},
    "Diaspora": {"TWK": 65, "TIU": 85, "TKP": 166},
    "Penyandang Disabilitas": {"TWK": 60, "TIU": 60, "TKP": 166},
    "Putra/Putri Papua": {"TWK": 60, "TIU": 60, "TKP": 166},
    "Putra/Putri Kalimantan (IKN)": {"TWK": 65, "TIU": 80, "TKP": 166},
    "SDM KDKMP & KNMP (Afirmasi SKB +10%)": {"TWK": 65, "TIU": 80, "TKP": 166},
}
