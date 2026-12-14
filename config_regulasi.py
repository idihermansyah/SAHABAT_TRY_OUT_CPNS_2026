"""
KONSTANTA & SPESIFIKASI RESMI KEPMENPANRB NOMOR 674 TAHUN 2026
Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas SKD TA 2026
"""

REGULASI_INFO = {
    "nomor": "KepmenPANRB Nomor 674 Tahun 2026",
    "tentang": "Mekanisme Seleksi Pengadaan Pegawai Negeri Sipil dan Nilai Ambang Batas SKD Tahun Anggaran 2026",
    "total_soal_skd": 110,
    "durasi_skd_reguler_menit": 100,
    "durasi_skd_disabilitas_menit": 130,
    "skor_maks_skd": 550,
    "durasi_skb_reguler_menit": 90,
    "durasi_skb_disabilitas_menit": 120,
    "soal_skb_hitungan": 80,
    "soal_skb_non_hitungan": 100,
    "afirmasi_kdkmp_knmp_persen": 10.0,
    "syarat_tpk_kdkmp_knmp": 120,
}

SKD_SUBTEST_SPEC = {
    "TWK": {
        "nama": "Tes Wawasan Kebangsaan",
        "jumlah_soal": 30,
        "skor_maks": 150,
        "passing_grade": 65,
        "bobot_benar": 5,
        "bobot_salah": 0,
        "bobot_kosong": 0,
        "sub_materi": [
            "Nasionalisme",
            "Integritas",
            "Bela Negara",
            "Empat Konsensus Kebangsaan",
            "Bahasa Indonesia",
        ],
    },
    "TIU": {
        "nama": "Tes Intelegensia Umum",
        "jumlah_soal": 35,
        "skor_maks": 175,
        "passing_grade": 80,
        "bobot_benar": 5,
        "bobot_salah": 0,
        "bobot_kosong": 0,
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
            "Figural - Penalaran Matriks",
        ],
    },
    "TKP": {
        "nama": "Tes Karakteristik Pribadi",
        "jumlah_soal": 45,
        "skor_maks": 225,
        "passing_grade": 166,
        "bobot_min": 1,
        "bobot_max": 5,
        "bobot_kosong": 0,
        "sub_materi": [
            "Pelayanan Publik",
            "Jejaring Kerja",
            "Sosial Budaya",
            "Adaptasi TIK",
            "Profesionalisme",
            "Anti Radikalisme",
        ],
    },
}

DIFFICULTY_LEVELS = {
    "Basic / Standard": {
        "label": "Basic / Standard (Dasar)",
        "deskripsi": "Menguji fakta fundamental, definisi langsung, aritmatika sederhana, dan situasi pelayanan lugas.",
        "warna": "#10B981",
        "badge_bg": "#DCFCE7",
        "badge_fg": "#166534",
    },
    "Intermediate": {
        "label": "Intermediate (Menengah)",
        "deskripsi": "Menggabungkan 2–3 konsep lintas materi, penalaran logis bertingkat, serta pembedaan halus opsi TKP (1–5).",
        "warna": "#F59E0B",
        "badge_bg": "#FEF3C7",
        "badge_fg": "#92400E",
    },
    "HOTS & FR": {
        "label": "HOTS & FR (Tinggi / Field Report)",
        "deskripsi": "Higher-Order Thinking Skills & pola soal Field Report ujian terkini dengan analisis mendalam di bawah tekanan waktu.",
        "warna": "#EF4444",
        "badge_bg": "#FEE2E2",
        "badge_fg": "#991B1B",
    },
}

ROLE_QUOTA_SPEC = {
    "Member Gratis": {
        "paket_skd_jumlah": 1,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "level_utama": "Basic / Standard",
        "deskripsi_akses": "Akses 1x Try Out SKD (110 Soal • 100 Menit • Tingkat Basic / Standard) + Simulasi Kilat 10 Soal (10 Menit).",
    },
    "Member Premium SKD": {
        "paket_skd_jumlah": 5,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 0,
        "paket_skb_soal": 0,
        "paket_skb_menit": 0,
        "level_utama": "Intermediate",
        "deskripsi_akses": "Akses 5x Try Out SKD (110 Soal • 100 Menit • Tingkat Intermediate) + Analisis Diagnostik Sub-Materi KepmenPANRB 674/2026.",
    },
    "Member Premium SKB": {
        "paket_skd_jumlah": 0,
        "paket_skd_soal": 0,
        "paket_skd_menit": 0,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "level_utama": "Intermediate",
        "deskripsi_akses": "Akses 5x Try Out SKB (80/100 Soal • 90 Menit • Tingkat Intermediate) + Kalkulator Afirmasi KDKMP/KNMP (+10%).",
    },
    "Member Gold (SKD & SKB)": {
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "level_utama": "HOTS & FR",
        "deskripsi_akses": "Akses VIP Penuh: 10x Try Out SKD (110 Soal • 100 Menit) + 5x Try Out SKB (100 Soal • 90 Menit) Tingkat HOTS & FR.",
    },
    "Member Operator": {
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "level_utama": "HOTS & FR",
        "deskripsi_akses": "Hak Akses Operator: Manajemen Bank Soal, Verifikasi Member, Pengaturan Paket, Data Induk & Berita.",
    },
    "Admin Utama": {
        "paket_skd_jumlah": 10,
        "paket_skd_soal": 110,
        "paket_skd_menit": 100,
        "paket_skb_jumlah": 5,
        "paket_skb_soal": 100,
        "paket_skb_menit": 90,
        "level_utama": "HOTS & FR",
        "deskripsi_akses": "Kendali Penuh Super Admin: Seluruh Fitur Sistem, Data Induk Terintegrasi, Manajemen User, Paket & Bank Soal.",
    },
}

PANDUAN_BELAJAR_SUBMATERI = {
    "Nasionalisme": {
        "fokus": "Implementasi rasa cinta tanah air, persatuan dalam keberagaman, dan identitas nasional dalam kebijakan publik.",
        "saran": "Pelajari studi kasus konflik sosial-kebangsaan dan peran ASN sebagai perekat pemersatu NKRI.",
    },
    "Integritas": {
        "fokus": "Keselarasan pikiran, perkataan, dan tindakan antikorupsi serta akuntabilitas jabatan publik.",
        "saran": "Latih soal dilema etik gratifikasi, benturan kepentingan, dan kode etik ASN.",
    },
    "Bela Negara": {
        "fokus": "Lima nilai dasar bela negara dan kewaspadaan nasional sesuai tugas profesi ASN.",
        "saran": "Pahami UU Pengelolaan Sumber Daya Nasional untuk Pertahanan Negara serta contoh bela negara non-militer.",
    },
    "Empat Konsensus Kebangsaan": {
        "fokus": "Pengamalan Pancasila, pasal kunci UUD NRI 1945, bentuk negara NKRI, dan Bhinneka Tunggal Ika.",
        "saran": "Bedah keterkaitan sila-sila Pancasila dengan pasal-pasal UUD 1945 pasca-amandemen.",
    },
    "Bahasa Indonesia": {
        "fokus": "Penggunaan EYD V, kalimat efektif, ide pokok paragraf, serta evaluasi dan refleksi informasi teks resmi.",
        "saran": "Perbanyak latihan penyuntingan kata baku/tidak baku, tanda baca, serta penarikan simpulan bacaan panjang.",
    },
    "Verbal - Silogisme": {
        "fokus": "Penarikan kesimpulan deduktif yang pasti benar dari premis tanpa menambah asumsi luar.",
        "saran": "Gunakan hukum silogisme (modus ponens, tollens, silogisme hipotetik) dan diagram himpunan.",
    },
    "Verbal - Penalaran Induktif": {
        "fokus": "Identifikasi pola, tren, dan generalisasi paling berpeluang benar dari rangkaian informasi terpisah.",
        "saran": "Latih soal evaluasi bukti empiris, sebab-akibat induktif, dan hindari kesimpulan absolut ('semua', 'pasti').",
    },
    "Verbal - Analitis": {
        "fokus": "Pemetaan syarat urutan, posisi duduk, jadwal, dan kombinasi keputusan valid.",
        "saran": "Biasakan membuat sketsa tabel/notasi simbolik singkat di kertas buram dalam < 45 detik.",
    },
    "Numerik - Berhitung": {
        "fokus": "Kecepatan operasi pecahan, persentase, desimal, dan sifat aljabar dasar.",
        "saran": "Hafalkan konversi pecahan istimewa (1/8 = 12,5%, 1/6 = 16,67%, dll.) untuk menghemat waktu.",
    },
    "Numerik - Deret Angka": {
        "fokus": "Deteksi pola larik tunggal, larik ganda, fibonacci, dan selisih bertingkat.",
        "saran": "Cek selisih antar-suku terlebih dahulu sebelum menguji pola perkalian atau lompat dua suku.",
    },
    "Numerik - Perbandingan Kuantitatif": {
        "fokus": "Menentukan hubungan kuantitatif P dan Q secara cepat tanpa menghitung penuh jika tidak perlu.",
        "saran": "Gunakan teknik penyederhanaan aljabar dan substitusi nilai batas.",
    },
    "Numerik - Soal Cerita": {
        "fokus": "Pemodelan aritmatika sosial, perbandingan senilai/berbalik nilai, kecepatan, dan peluang.",
        "saran": "Ubah kalimat soal menjadi persamaan matematika sederhana secara bertahap.",
    },
    "Figural - Serial": {
        "fokus": "Perubahan rotasi, pencerminan, penambahan elemen, dan pergeseran pola gambar berurutan.",
        "saran": "Amati satu elemen spesifik terlebih dahulu (misal sudut rotasi 45°/90°) untuk mengeliminasi opsi salah.",
    },
    "Figural - Analogi": {
        "fokus": "Menemukan transformasi gambar 1 ke gambar 2 lalu menerapkannya pada gambar 3.",
        "saran": "Identifikasi perubahan warna (hitam-putih), ukuran, dan posisi relatif antar-bangun.",
    },
    "Figural - Penalaran Matriks": {
        "fokus": "Pola baris dan kolom (3x3) secara horizontal maupun vertikal.",
        "saran": "Periksa operasi penggabungan atau eliminasi elemen (XOR) antar-kolom pada baris 1 dan 2.",
    },
    "Pelayanan Publik": {
        "fokus": "Responsivitas, keramahan, tanpa pamrih, dan perbaikan layanan berkelanjutan bagi masyarakat.",
        "saran": "Selalu pilih opsi yang memprioritaskan kepuasan dan kemudahan masyarakat sesuai SOP.",
    },
    "Jejaring Kerja": {
        "fokus": "Kolaborasi lintas unit/instansi, koordinasi aktif, dan sinergi mencapai target organisasi.",
        "saran": "Pilih tindakan yang membangun komunikasi terbuka dan pembagian peran yang konstruktif.",
    },
    "Sosial Budaya": {
        "fokus": "Penghargaan terhadap keberagaman adat, budaya, dan latar belakang sosial rekan maupun publik.",
        "saran": "Utamakan sikap inklusif, empatik, dan adaptif terhadap kearifan lokal tanpa diskriminasi.",
    },
    "Adaptasi TIK": {
        "fokus": "Pemanfaatan teknologi digital secara bijak, aman, dan etis untuk meningkatkan kinerja.",
        "saran": "Pilih opsi yang antusias mempelajari sistem digital baru sekaligus menjaga keamanan data.",
    },
    "Profesionalisme": {
        "fokus": "Akuntabilitas, integritas penyelesaian tugas, dan komitmen tinggi meski menghadapi hambatan.",
        "saran": "Prioritaskan penyelesaian tanggung jawab utama secara tuntas sebelum urusan pribadi.",
    },
    "Anti Radikalisme": {
        "fokus": "Sikap bijak menolak kekerasan, intoleransi, dan pemaksaan kehendak atas keyakinan pribadi.",
        "saran": "Pilih langkah pencegahan persuasif, menjaga netralitas ASN, serta melapor sesuai prosedur.",
    },
}
