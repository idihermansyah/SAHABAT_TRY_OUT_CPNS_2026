"""
MESIN PENILAIAN & ANALISIS DIAGNOSTIK MENDALAM CAT BKN 2026
Mengimplementasikan:
- Pembobotan SKD (TWK 5/0, TIU 5/0, TKP 1..5 & Kosong 0) sesuai KepmenPANRB 674/2026
- Pembobotan SKB (80 / 100 Soal) + Afirmasi +10% SDM KDKMP / KNMP (TPK >= 120)
- Diagnostik Akurasi per Sub-Materi, Tingkat Kesulitan, Kecepatan Waktu & Rekomendasi Belajar
"""
from config_regulasi import SKD_SPEC, SKB_SPEC, REKOMENDASI_MATERI_MAP

def _build_diagnostics(questions, answers, question_times):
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
        sub_m = q["sub_materi"]
        lvl = q["difficulty_level"]
        ans = answers.get(no, "KOSONG")
        skor = int(q["options"][ans]["score"]) if ans in q["options"] else 0
        dtk = int(question_times.get(no, 35))

        key_sub = f"{j_tes} - {sub_m}"
        if key_sub not in sub_stats:
            sub_stats[key_sub] = {"jenis_tes": j_tes, "sub_materi": sub_m, "jumlah": 0, "skor": 0, "maks": 0, "detik": 0}
        sub_stats[key_sub]["jumlah"] += 1
        sub_stats[key_sub]["skor"] += skor
        sub_stats[key_sub]["maks"] += 5
        sub_stats[key_sub]["detik"] += dtk

        if lvl not in level_stats:
            level_stats[lvl] = {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0}
        level_stats[lvl]["jumlah_soal"] += 1
        level_stats[lvl]["skor"] += skor
        level_stats[lvl]["maks"] += 5
        level_stats[lvl]["total_detik"] += dtk

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jawaban_user": ans,
            "skor": skor,
            "durasi_detik": dtk
        })

    ringkasan_submateri = []
    rekomendasi_list = []

    for key_sub, st_s in sub_stats.items():
        pct = round((st_s["skor"] / st_s["maks"]) * 100, 1) if st_s["maks"] > 0 else 0.0
        avg_dtk = round(st_s["detik"] / st_s["jumlah"], 1) if st_s["jumlah"] > 0 else 0.0
        status_label = "Sangat Baik" if pct >= 80 else ("Perlu Penguatan" if pct >= 60 else "Prioritas Utama")

        ringkasan_submateri.append({
            "Sub-Materi": key_sub,
            "Jumlah Soal": st_s["jumlah"],
            "Skor": f"{st_s['skor']} / {st_s['maks']}",
            "Penguasaan (%)": pct,
            "Rata-rata (dtk)": avg_dtk,
            "Status": status_label
        })

        if pct < 80.0 or avg_dtk > 55.0:
            ref = REKOMENDASI_MATERI_MAP.get(st_s["jenis_tes"], REKOMENDASI_MATERI_MAP["SKB"])
            prio = "PRIORITAS TINGGI" if pct < 60.0 else "PRIORITAS MENENGAH"
            rekomendasi_list.append({
                "bidang": key_sub,
                "prioritas": prio,
                "penguasaan_persen": pct,
                "avg_detik": avg_dtk,
                "fokus_peningkatan": ref["fokus"],
                "saran_aksi": ref["aksi"]
            })

    rekomendasi_list.sort(key=lambda x: x["penguasaan_persen"])
    ringkas_str = ", ".join([r["bidang"] for r in rekomendasi_list[:3]]) if rekomendasi_list else "Optimal (>= 80% semua bidang)"
    return ringkasan_submateri, rekomendasi_list, ringkas_str, level_stats, detail_jawaban

def hitung_hasil_skd(questions, answers, question_times):
    twk, tiu, tkp = 0, 0, 0
    cnt_twk, cnt_tiu, cnt_tkp = 0, 0, 0

    for q in questions:
        no = q["no"]
        j_tes = q["jenis_tes"]
        ans = answers.get(no)
        skor = int(q["options"][ans]["score"]) if ans in q["options"] else 0
        if j_tes == "TWK":
            twk += skor
            cnt_twk += 1
        elif j_tes == "TIU":
            tiu += skor
            cnt_tiu += 1
        elif j_tes == "TKP":
            tkp += skor
            cnt_tkp += 1

    # Proyeksi skala penuh 110 soal apabila jumlah soal bank di bawah kuota 30/35/45
    is_sample_mode = (cnt_twk < 30 or cnt_tiu < 35 or cnt_tkp < 45)
    proj_twk = round((twk / (cnt_twk * 5)) * 150) if cnt_twk > 0 else 0
    proj_tiu = round((tiu / (cnt_tiu * 5)) * 175) if cnt_tiu > 0 else 0
    proj_tkp = round((tkp / (cnt_tkp * 5)) * 225) if cnt_tkp > 0 else 0
    proj_total = proj_twk + proj_tiu + proj_tkp

    eval_twk = proj_twk if is_sample_mode else twk
    eval_tiu = proj_tiu if is_sample_mode else tiu
    eval_tkp = proj_tkp if is_sample_mode else tkp

    lulus_pg = (
        eval_twk >= SKD_SPEC["subtes"]["TWK"]["passing_grade_umum"] and
        eval_tiu >= SKD_SPEC["subtes"]["TIU"]["passing_grade_umum"] and
        eval_tkp >= SKD_SPEC["subtes"]["TKP"]["passing_grade_umum"]
    )
    status_pg = "MEMENUHI AMBANG BATAS (PG)" if lulus_pg else "BELUM MEMENUHI PG"

    ring_sub, rekom_list, ringkas_str, lvl_stats, det_jwb = _build_diagnostics(questions, answers, question_times)
    return {
        "twk": twk,
        "tiu": tiu,
        "tkp": tkp,
        "total_mentah": twk + tiu + tkp,
        "is_sample_mode": is_sample_mode,
        "proj_twk": proj_twk,
        "proj_tiu": proj_tiu,
        "proj_tkp": proj_tkp,
        "proj_total": proj_total,
        "status_pg": status_pg,
        "ringkasan_submateri": ring_sub,
        "rekomendasi_list": rekom_list,
        "ringkasan_rekomendasi": ringkas_str,
        "level_stats": lvl_stats,
        "detail_jawaban": det_jwb
    }

def hitung_hasil_skb(questions, answers, tipe_jabatan="NON_HITUNGAN_100", is_kdkmp_knmp=False, nilai_tpk=0, question_times=None):
    question_times = question_times or {}
    skema = SKB_SPEC["skema_jumlah_soal"].get(tipe_jabatan, SKB_SPEC["skema_jumlah_soal"]["NON_HITUNGAN_100"])
    nilai_maks = skema["nilai_maksimal"]
    target_soal = skema["jumlah_soal"]

    skor_mentah = 0
    for q in questions:
        ans = answers.get(q["no"])
        if ans in q["options"]:
            skor_mentah += int(q["options"][ans]["score"])

    # Proyeksi skala apabila soal contoh belum mencapai 80/100 butir
    if 0 < len(questions) < target_soal:
        skor_murni = round((skor_mentah / (len(questions) * 5)) * nilai_maks)
    else:
        skor_murni = skor_mentah

    # Diktum G.6 & G.7: Afirmasi +10% dari nilai maksimal SKB untuk KDKMP/KNMP dengan TPK >= 120
    tambahan_afirmasi = 0.0
    if is_kdkmp_knmp and nilai_tpk >= SKB_SPEC["afirmasi_kdkmp_knmp"]["syarat_tpk_minimal"]:
        tambahan_afirmasi = nilai_maks * SKB_SPEC["afirmasi_kdkmp_knmp"]["persentase_tambahan"]

    skor_akhir = min(float(nilai_maks), float(skor_murni) + tambahan_afirmasi)

    ring_sub, rekom_list, ringkas_str, lvl_stats, det_jwb = _build_diagnostics(questions, answers, question_times)
    return {
        "skor_murni": skor_murni,
        "tambahan_afirmasi": tambahan_afirmasi,
        "skor_akhir": skor_akhir,
        "nilai_maks": nilai_maks,
        "ringkasan_submateri": ring_sub,
        "rekomendasi_list": rekom_list,
        "ringkasan_rekomendasi": ringkas_str,
        "level_stats": lvl_stats,
        "detail_jawaban": det_jwb
    }
