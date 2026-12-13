"""
MESIN PENILAIAN, DIAGNOSTIK MENDALAM & REKOMENDASI CAT BKN 2026
Sesuai Keputusan Menteri PANRB Nomor 674 Tahun 2026 (Diktum F & G)
"""
from datetime import datetime
from config_regulasi import KEPMENPANRB_2026
from database import get_connection, log_activity

def _cari_deskripsi_submateri(jenis_tes: str, sub_materi: str) -> str:
    """Mengambil indikator kompetensi resmi dari KepmenPANRB 674/2026 berdasarkan sub-materi."""
    if jenis_tes in ("TWK", "TIU", "TKP"):
        komp = KEPMENPANRB_2026["skd"]["komponen"].get(jenis_tes, {})
        sub_dict = komp.get("sub_materi", {})
        if sub_materi in sub_dict:
            return sub_dict[sub_materi]
        for k, v in sub_dict.items():
            if k.lower() in sub_materi.lower() or sub_materi.lower() in k.lower():
                return v
    return "Mengukur penguasaan kompetensi teknis bidang sesuai standar jabatan fungsional/pelaksana yang dilamar."

def _susun_analisis_dan_rekomendasi(questions, user_answers, question_times=None):
    """
    Menganalisis performa secara granular, akurat, dan profesional per:
    1) Sub-Materi Resmi KepmenPANRB 674/2026
    2) Tingkatan Kesulitan Soal (Basic / Standard, Intermediate, HOTS & FR)
    3) Kecepatan Waktu Pengerjaan per Butir Soal (Standar CAT: 54.5 detik/soal)
    4) Daftar Rekomendasi Prioritas Pengetahuan yang Perlu Ditingkatkan
    """
    question_times = question_times or {}
    detail_jawaban = []
    sub_stats = {}
    level_stats = {
        "Basic / Standard": {"skor": 0, "maks": 0, "jumlah_soal": 0, "total_detik": 0},
        "Intermediate": {"skor": 0, "maks": 0, "jumlah_soal": 0, "total_detik": 0},
        "HOTS & FR": {"skor": 0, "maks": 0, "jumlah_soal": 0, "total_detik": 0},
    }

    for q in questions:
        lvl = q.get("difficulty_level", "Intermediate")
        j_tes = q["jenis_tes"]
        sub_m = q["sub_materi"]
        key_sub = f"[{j_tes}] {sub_m}"
        detik_butir = int(question_times.get(q["no"], 45))

        if key_sub not in sub_stats:
            sub_stats[key_sub] = {
                "jenis_tes": j_tes,
                "sub_materi": sub_m,
                "skor": 0,
                "maks": 0,
                "jumlah_soal": 0,
                "terjawab": 0,
                "total_detik": 0
            }

        ans_lbl = user_answers.get(q["no"])
        pts = int(q["options"][ans_lbl]["score"]) if (ans_lbl and ans_lbl in q["options"]) else 0

        sub_stats[key_sub]["skor"] += pts
        sub_stats[key_sub]["maks"] += 5
        sub_stats[key_sub]["jumlah_soal"] += 1
        sub_stats[key_sub]["total_detik"] += detik_butir
        if ans_lbl:
            sub_stats[key_sub]["terjawab"] += 1

        if lvl in level_stats:
            level_stats[lvl]["skor"] += pts
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["total_detik"] += detik_butir

        detail_jawaban.append({
            "no": q["no"],
            "kode_soal": q["kode_soal"],
            "jenis_tes": j_tes,
            "sub_materi": sub_m,
            "difficulty_level": lvl,
            "jawaban_peserta": ans_lbl if ans_lbl else "Kosong",
            "skor_diperoleh": pts,
            "durasi_detik": detik_butir,
            "status_butir": "Optimal (5/5)" if pts == 5 else (f"Parsial ({pts}/5)" if pts > 0 else "Perlu Perbaikan (0/5)")
        })

    # Evaluasi akurasi & kecepatan per sub-materi & susun rekomendasi peningkatan pengetahuan
    rekomendasi_list = []
    ringkasan_submateri = []
    for k_sub, st_val in sub_stats.items():
        persen = round((st_val["skor"] / st_val["maks"]) * 100, 1) if st_val["maks"] > 0 else 0.0
        avg_sec = round(st_val["total_detik"] / st_val["jumlah_soal"], 1) if st_val["jumlah_soal"] > 0 else 0.0
        kategori_penguasaan = (
            "Sangat Baik (≥ 80%)" if persen >= 80
            else ("Cukup (60% - 79%)" if persen >= 60 else "Prioritas Peningkatan (< 60%)")
        )
        ringkasan_submateri.append({
            "Sub-Materi": k_sub,
            "Skor": f"{st_val['skor']} / {st_val['maks']}",
            "Penguasaan (%)": persen,
            "Rata-rata Waktu (dtk)": avg_sec,
            "Status": kategori_penguasaan
        })

        if persen < 80.0 or avg_sec > 60.0:
            prioritas = "TINGGI (Mendesak)" if persen < 60.0 else ("SEDANG (Penguatan Konsep)" if persen < 80.0 else "OPTIMASI WAKTU")
            tujuan_resmi = _cari_deskripsi_submateri(st_val["jenis_tes"], st_val["sub_materi"])
            catatan_waktu = f" (Rata-rata waktu {avg_sec} dtk/soal melebihi target ideal 54 dtk/soal)." if avg_sec > 60.0 else ""
            rekomendasi_list.append({
                "prioritas": prioritas,
                "bidang": k_sub,
                "penguasaan_persen": persen,
                "avg_detik": avg_sec,
                "fokus_peningkatan": tujuan_resmi,
                "saran_aksi": (
                    f"Tingkatkan penguasaan konsep pada {st_val['sub_materi']}{catatan_waktu} "
                    f"Lakukan latihan berjenjang dari level Basic ke HOTS & FR serta evaluasi setiap opsi pengecoh."
                )
            })

    rekomendasi_list.sort(key=lambda x: x["penguasaan_persen"])
    ringkasan_teks = (
        "; ".join([f"{r['bidang']} ({r['penguasaan_persen']}%)" for r in rekomendasi_list[:3]])
        if rekomendasi_list else "Seluruh sub-materi mencapai penguasaan >= 80%"
    )

    return detail_jawaban, ringkasan_submateri, level_stats, rekomendasi_list, ringkasan_teks

def hitung_hasil_skd(questions, user_answers, question_times=None):
    """Menghitung skor TWK, TIU, TKP, proyeksi skala penuh 550, status PG 2026, dan analisis diagnostik mendalam."""
    twk, tiu, tkp = 0, 0, 0
    cnt_twk, cnt_tiu, cnt_tkp = 0, 0, 0
    for q in questions:
        if q["jenis_tes"] == "TWK":
            cnt_twk += 1
        elif q["jenis_tes"] == "TIU":
            cnt_tiu += 1
        elif q["jenis_tes"] == "TKP":
            cnt_tkp += 1

        ans_lbl = user_answers.get(q["no"])
        if ans_lbl and ans_lbl in q["options"]:
            pts = int(q["options"][ans_lbl]["score"])
            if q["jenis_tes"] == "TWK":
                twk += pts
            elif q["jenis_tes"] == "TIU":
                tiu += pts
            elif q["jenis_tes"] == "TKP":
                tkp += pts

    # Proyeksi skor setara 110 butir soal resmi (TWK 30, TIU 35, TKP 45) jika bank soal masih mode sampel
    proj_twk = round((twk / (cnt_twk * 5)) * 150) if cnt_twk > 0 else 0
    proj_tiu = round((tiu / (cnt_tiu * 5)) * 175) if cnt_tiu > 0 else 0
    proj_tkp = round((tkp / (cnt_tkp * 5)) * 225) if cnt_tkp > 0 else 0

    detail_jawaban, ringkasan_submateri, level_stats, rekomendasi_list, ringkasan_teks = _susun_analisis_dan_rekomendasi(questions, user_answers, question_times)
    lulus_pg_aktual = (twk >= 65) and (tiu >= 80) and (tkp >= 166)
    lulus_pg_proyeksi = (proj_twk >= 65) and (proj_tiu >= 80) and (proj_tkp >= 166)

    return {
        "twk": twk,
        "tiu": tiu,
        "tkp": tkp,
        "total": twk + tiu + tkp,
        "proj_twk": proj_twk,
        "proj_tiu": proj_tiu,
        "proj_tkp": proj_tkp,
        "proj_total": proj_twk + proj_tiu + proj_tkp,
        "is_sample_mode": (cnt_twk + cnt_tiu + cnt_tkp) < 110,
        "status_pg": "LULUS PASSING GRADE" if (lulus_pg_aktual or lulus_pg_proyeksi) else "BELUM MEMENUHI PG",
        "detail_jawaban": detail_jawaban,
        "ringkasan_submateri": ringkasan_submateri,
        "level_stats": level_stats,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_teks
    }

def hitung_hasil_skb(questions, user_answers, jenis_jabatan="NON_HITUNGAN_100", is_kdkmp_knmp=False, nilai_tpk=0, question_times=None):
    """Menghitung skor SKB sesuai Diktum G.4 - G.7 KepmenPANRB 674/2026 + analisis mendalam."""
    skor_murni = 0
    for q in questions:
        ans_lbl = user_answers.get(q["no"])
        if ans_lbl and ans_lbl in q["options"]:
            skor_murni += int(q["options"][ans_lbl]["score"])

    detail_jawaban, ringkasan_submateri, level_stats, rekomendasi_list, ringkasan_teks = _susun_analisis_dan_rekomendasi(questions, user_answers, question_times)
    nilai_maks = 400 if jenis_jabatan == "HITUNGAN_80" else 500
    tambahan_afirmasi = (0.10 * nilai_maks) if (is_kdkmp_knmp and nilai_tpk >= 120) else 0.0
    skor_akhir = min(float(nilai_maks), float(skor_murni) + tambahan_afirmasi)

    return {
        "skor_murni": skor_murni,
        "nilai_maks": nilai_maks,
        "tambahan_afirmasi": tambahan_afirmasi,
        "skor_akhir": skor_akhir,
        "detail_jawaban": detail_jawaban,
        "ringkasan_submateri": ringkasan_submateri,
        "level_stats": level_stats,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_teks
    }

def simpan_riwayat_ujian(user_nik, kategori, twk=0, tiu=0, tkp=0, skb_murni=0, skb_akhir=0.0, status_pg="SELESAI", rekomendasi_ringkas="", detail_jawaban=None):
    """Menyimpan sesi hasil ujian, rekomendasi perbaikan, serta rincian jawaban ke database SQLite."""
    conn = get_connection()
    cur = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur.execute("""
        INSERT INTO exam_sessions (
            user_nik, kategori_ujian, skor_twk, skor_tiu, skor_tkp,
            skor_skb_murni, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_nik, kategori, twk, tiu, tkp, skb_murni, skb_akhir, status_pg, rekomendasi_ringkas, now))
    session_id = cur.lastrowid

    if detail_jawaban:
        cur.executemany("""
            INSERT INTO exam_session_answers (
                session_id, kode_soal, jenis_tes, difficulty_level,
                jawaban_peserta, skor_diperoleh, durasi_detik, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (session_id, d["kode_soal"], d["jenis_tes"], d["difficulty_level"], d["jawaban_peserta"], d["skor_diperoleh"], d.get("durasi_detik", 0), now)
            for d in detail_jawaban
        ])

    conn.commit()
    conn.close()
    log_activity(user_nik, "SELESAI_UJIAN_CAT", f"Menyelesaikan {kategori} (Status: {status_pg}, Session ID: {session_id})")
    return session_id
