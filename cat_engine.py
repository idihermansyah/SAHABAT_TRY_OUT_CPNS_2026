"""
MESIN PENILAIAN CAT BKN & ANALISIS DIAGNOSTIK MENDALAM
Sesuai Keputusan Menteri PANRB Nomor 674 Tahun 2026
"""
from config_regulasi import SKD_SUBTEST_SPEC, PANDUAN_BELAJAR_SUBMATERI


def hitung_hasil_skd(questions: list, answers: dict, question_times: dict):
    skor_sub = {"TWK": 0, "TIU": 0, "TKP": 0}
    jumlah_sub = {"TWK": 0, "TIU": 0, "TKP": 0}
    submateri_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        j_tes = q["jenis_tes"]
        sub_m = q["sub_materi"]
        lvl = q.get("difficulty_level", "Basic / Standard")
        ans = answers.get(q["no"], "")
        pts = int(q["options"][ans]["score"]) if ans in q["options"] else 0
        dur = int(question_times.get(q["no"], 30))

        skor_sub[j_tes] = skor_sub.get(j_tes, 0) + pts
        jumlah_sub[j_tes] = jumlah_sub.get(j_tes, 0) + 1

        if sub_m not in submateri_stats:
            submateri_stats[sub_m] = {"jenis": j_tes, "jumlah": 0, "skor": 0, "maks": 0, "detik": 0}
        submateri_stats[sub_m]["jumlah"] += 1
        submateri_stats[sub_m]["skor"] += pts
        submateri_stats[sub_m]["maks"] += 5
        submateri_stats[sub_m]["detik"] += dur

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += pts
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += dur

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jawaban_user": ans or "-",
            "skor_diperoleh": pts,
            "durasi_detik": dur,
        })

    is_sample_mode = len(questions) < 110
    proj_twk = round((skor_sub["TWK"] / max(1, jumlah_sub["TWK"])) * 30) if is_sample_mode else skor_sub["TWK"]
    proj_tiu = round((skor_sub["TIU"] / max(1, jumlah_sub["TIU"])) * 35) if is_sample_mode else skor_sub["TIU"]
    proj_tkp = round((skor_sub["TKP"] / max(1, jumlah_sub["TKP"])) * 45) if is_sample_mode else skor_sub["TKP"]
    proj_total = proj_twk + proj_tiu + proj_tkp

    lulus_pg = (
        proj_twk >= SKD_SUBTEST_SPEC["TWK"]["passing_grade"]
        and proj_tiu >= SKD_SUBTEST_SPEC["TIU"]["passing_grade"]
        and proj_tkp >= SKD_SUBTEST_SPEC["TKP"]["passing_grade"]
    )
    status_pg = "MEMENUHI PASSING GRADE" if lulus_pg else "BELUM MEMENUHI PG"

    ringkasan_submateri = []
    rekomendasi_list = []
    for sub_name, st_s in submateri_stats.items():
        persen = round((st_s["skor"] / max(1, st_s["maks"])) * 100, 1)
        avg_dtk = round(st_s["detik"] / max(1, st_s["jumlah"]), 1)
        status_sub = "Kuat" if persen >= 80 else ("Perlu Penguatan" if persen >= 60 else "Prioritas Utama")
        ringkasan_submateri.append({
            "Sub-Tes": st_s["jenis"],
            "Sub-Materi": sub_name,
            "Butir": st_s["jumlah"],
            "Skor": f"{st_s['skor']}/{st_s['maks']}",
            "Penguasaan (%)": persen,
            "Rata Waktu (dtk)": avg_dtk,
            "Status": status_sub,
        })
        if persen < 80 or avg_dtk > 55:
            panduan = PANDUAN_BELAJAR_SUBMATERI.get(sub_name, {
                "fokus": f"Penguasaan konsep inti dan ketelitian pada materi {sub_name}.",
                "saran": f"Lakukan latihan drill terfokus pada sub-materi {sub_name} dengan batas waktu 50 detik/soal.",
            })
            rekomendasi_list.append({
                "bidang": f"{st_s['jenis']} — {sub_name}",
                "prioritas": "PRIORITAS TINGGI" if persen < 60 else "PERLU PENGUATAN",
                "penguasaan_persen": persen,
                "avg_detik": avg_dtk,
                "fokus_peningkatan": panduan["fokus"],
                "saran_aksi": panduan["saran"],
            })

    rekomendasi_list.sort(key=lambda x: x["penguasaan_persen"])
    ringkasan_rek = ", ".join([r["bidang"] for r in rekomendasi_list[:3]]) if rekomendasi_list else "Seluruh sub-materi optimal (>=80%)"

    return {
        "twk": skor_sub["TWK"],
        "tiu": skor_sub["TIU"],
        "tkp": skor_sub["TKP"],
        "is_sample_mode": is_sample_mode,
        "proj_twk": proj_twk,
        "proj_tiu": proj_tiu,
        "proj_tkp": proj_tkp,
        "proj_total": proj_total,
        "status_pg": status_pg,
        "ringkasan_submateri": ringkasan_submateri,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_rek,
        "level_stats": level_stats,
        "detail_jawaban": detail_jawaban,
    }


def hitung_hasil_skb(questions: list, answers: dict, tipe_jabatan: str, is_kdkmp_knmp: bool = False, nilai_tpk: int = 0, question_times: dict = None):
    question_times = question_times or {}
    skor_murni = 0
    submateri_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        sub_m = q["sub_materi"]
        lvl = q.get("difficulty_level", "Basic / Standard")
        ans = answers.get(q["no"], "")
        pts = int(q["options"][ans]["score"]) if ans in q["options"] else 0
        dur = int(question_times.get(q["no"], 35))
        skor_murni += pts

        if sub_m not in submateri_stats:
            submateri_stats[sub_m] = {"jumlah": 0, "skor": 0, "maks": 0, "detik": 0}
        submateri_stats[sub_m]["jumlah"] += 1
        submateri_stats[sub_m]["skor"] += pts
        submateri_stats[sub_m]["maks"] += 5
        submateri_stats[sub_m]["detik"] += dur

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += pts
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += dur

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jawaban_user": ans or "-",
            "skor_diperoleh": pts,
            "durasi_detik": dur,
        })

    nilai_maks = 400 if tipe_jabatan == "HITUNGAN_80" else 500
    tambahan_afirmasi = (0.10 * nilai_maks) if (is_kdkmp_knmp and nilai_tpk >= 120) else 0.0
    skor_akhir = min(float(nilai_maks), float(skor_murni) + tambahan_afirmasi)

    ringkasan_submateri = []
    rekomendasi_list = []
    for sub_name, st_s in submateri_stats.items():
        persen = round((st_s["skor"] / max(1, st_s["maks"])) * 100, 1)
        avg_dtk = round(st_s["detik"] / max(1, st_s["jumlah"]), 1)
        ringkasan_submateri.append({
            "Sub-Tes": "SKB",
            "Sub-Materi": sub_name,
            "Butir": st_s["jumlah"],
            "Skor": f"{st_s['skor']}/{st_s['maks']}",
            "Penguasaan (%)": persen,
            "Rata Waktu (dtk)": avg_dtk,
            "Status": "Kuat" if persen >= 80 else "Perlu Penguatan",
        })
        if persen < 80:
            rekomendasi_list.append({
                "bidang": f"SKB — {sub_name}",
                "prioritas": "PRIORITAS TINGGI" if persen < 60 else "PERLU PENGUATAN",
                "penguasaan_persen": persen,
                "avg_detik": avg_dtk,
                "fokus_peningkatan": f"Pendalaman standar kompetensi teknis jabatan pada aspek {sub_name}.",
                "saran_aksi": f"Pelajari regulasi teknis, PermenPANRB terkait jabatan, dan studi kasus {sub_name}.",
            })

    ringkasan_rek = ", ".join([r["bidang"] for r in rekomendasi_list[:3]]) if rekomendasi_list else "Kompetensi SKB sangat baik (>=80%)"
    return {
        "skor_murni": skor_murni,
        "nilai_maks": nilai_maks,
        "tambahan_afirmasi": tambahan_afirmasi,
        "skor_akhir": skor_akhir,
        "ringkasan_submateri": ringkasan_submateri,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_rek,
        "level_stats": level_stats,
        "detail_jawaban": detail_jawaban,
    }
