"""
MESIN PENILAIAN CAT BKN & DIAGNOSTIK ANALISIS KOMPETENSI MENDALAM
Sesuai KepmenPANRB Nomor 674 Tahun 2026 (TWK 65, TIU 80, TKP 166, SKB & Afirmasi KDKMP/KNMP +10%)
"""


def _build_diagnostics(sub_stats: dict, level_stats: dict, detail_jawaban: list):
    ringkasan_sub = []
    rekomendasi_list = []

    for sub_name, st_s in sub_stats.items():
        if st_s["maks"] > 0:
            pct = round((st_s["skor"] / st_s["maks"]) * 100, 1)
            avg_detik = round(st_s["detik"] / max(1, st_s["jumlah"]), 1)
            status_lbl = "Sangat Baik" if pct >= 80 else ("Perlu Penguatan" if pct >= 60 else "Prioritas Utama")
            ringkasan_sub.append({
                "Sub-Materi": sub_name,
                "Jumlah Soal": st_s["jumlah"],
                "Skor": f"{st_s['skor']} / {st_s['maks']}",
                "Penguasaan (%)": pct,
                "Rata-rata Waktu (dtk)": avg_detik,
                "Status": status_lbl
            })
            if pct < 80 or avg_detik > 55:
                prio = "PRIORITAS TINGGI" if pct < 60 else "PRIORITAS MENENGAH"
                rekomendasi_list.append({
                    "bidang": sub_name,
                    "prioritas": prio,
                    "penguasaan_persen": pct,
                    "avg_detik": avg_detik,
                    "fokus_peningkatan": f"Penguasaan baru mencapai {pct}% dengan kecepatan {avg_detik} detik/soal (target CAT BKN <= 54 detik/soal).",
                    "saran_aksi": f"Lakukan latihan terfokus (Mini Drill) pada sub-materi {sub_name} dan evaluasi pembahasan butir soal yang belum maksimal."
                })

    ringkasan_txt = ", ".join([r["bidang"] for r in rekomendasi_list[:3]]) if rekomendasi_list else "Kompetensi merata di atas 80%"
    return {
        "ringkasan_submateri": ringkasan_sub,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_txt,
        "level_stats": level_stats,
        "detail_jawaban": detail_jawaban
    }


def hitung_hasil_skd(questions: list, answers: dict, question_times: dict):
    twk = tiu = tkp = 0
    maks_twk = maks_tiu = maks_tkp = 0
    sub_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        no = q["no"]
        j_tes = q["jenis_tes"]
        sub_m = f"{j_tes} - {q['sub_materi']}"
        lvl = q["difficulty_level"]
        ans_lbl = answers.get(no, "")
        detik = int(question_times.get(no, 30))
        skor = int(q["options"][ans_lbl]["score"]) if ans_lbl in q["options"] else 0

        if j_tes == "TWK":
            twk += skor
            maks_twk += 5
        elif j_tes == "TIU":
            tiu += skor
            maks_tiu += 5
        elif j_tes == "TKP":
            tkp += skor
            maks_tkp += 5

        sub_stats.setdefault(sub_m, {"jumlah": 0, "skor": 0, "maks": 0, "detik": 0})
        sub_stats[sub_m]["jumlah"] += 1
        sub_stats[sub_m]["skor"] += skor
        sub_stats[sub_m]["maks"] += 5
        sub_stats[sub_m]["detik"] += detik

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += skor
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += detik

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jawaban_user": ans_lbl or "KOSONG",
            "skor_diperoleh": skor,
            "durasi_detik": detik
        })

    is_sample_mode = len(questions) < 110
    proj_twk = round((twk / max(1, maks_twk)) * 150) if is_sample_mode else twk
    proj_tiu = round((tiu / max(1, maks_tiu)) * 175) if is_sample_mode else tiu
    proj_tkp = round((tkp / max(1, maks_tkp)) * 225) if is_sample_mode else tkp
    proj_total = proj_twk + proj_tiu + proj_tkp

    lulus_pg = (proj_twk >= 65) and (proj_tiu >= 80) and (proj_tkp >= 166)
    status_pg = "MEMENUHI AMBANG BATAS (PG)" if lulus_pg else "BELUM MEMENUHI PG"

    diag = _build_diagnostics(sub_stats, level_stats, detail_jawaban)
    return {
        "twk": twk,
        "tiu": tiu,
        "tkp": tkp,
        "is_sample_mode": is_sample_mode,
        "proj_twk": proj_twk,
        "proj_tiu": proj_tiu,
        "proj_tkp": proj_tkp,
        "proj_total": proj_total,
        "status_pg": status_pg,
        **diag
    }


def hitung_hasil_skb(questions: list, answers: dict, tipe_jabatan: str = "NON_HITUNGAN_100", is_kdkmp_knmp: bool = False, nilai_tpk: int = 0, question_times: dict = None):
    question_times = question_times or {}
    nilai_maks = 400 if tipe_jabatan == "HITUNGAN_80" else 500
    skor_mentah = 0
    maks_mentah = len(questions) * 5
    sub_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        no = q["no"]
        sub_m = f"SKB - {q['sub_materi']}"
        lvl = q["difficulty_level"]
        ans_lbl = answers.get(no, "")
        detik = int(question_times.get(no, 35))
        skor = int(q["options"][ans_lbl]["score"]) if ans_lbl in q["options"] else 0
        skor_mentah += skor

        sub_stats.setdefault(sub_m, {"jumlah": 0, "skor": 0, "maks": 0, "detik": 0})
        sub_stats[sub_m]["jumlah"] += 1
        sub_stats[sub_m]["skor"] += skor
        sub_stats[sub_m]["maks"] += 5
        sub_stats[sub_m]["detik"] += detik

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += skor
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += detik

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jawaban_user": ans_lbl or "KOSONG",
            "skor_diperoleh": skor,
            "durasi_detik": detik
        })

    skor_murni = round((skor_mentah / max(1, maks_mentah)) * nilai_maks)
    tambahan_afirmasi = (0.10 * nilai_maks) if (is_kdkmp_knmp and nilai_tpk >= 120) else 0.0
    skor_akhir = min(float(nilai_maks), float(skor_murni) + tambahan_afirmasi)

    diag = _build_diagnostics(sub_stats, level_stats, detail_jawaban)
    return {
        "skor_murni": skor_murni,
        "tambahan_afirmasi": tambahan_afirmasi,
        "skor_akhir": skor_akhir,
        "nilai_maks": nilai_maks,
        **diag
    }
