"""
MESIN EVALUASI SKOR CAT BKN & DIAGNOSTIK REKOMENDASI BELAJAR:
- Menghitung skor SKD (TWK, TIU, TKP) & proyeksi skala penuh 110 soal (550 poin)
- Menghitung skor SKB (80 / 100 soal) + afirmasi +10% KDKMP/KNMP (TPK >= 120)
- Menganalisis kelemahan per sub-materi & tingkat kesulitan soal
"""
from config_regulasi import KEPMENPANRB_2026


def _cari_deskripsi_submateri(jenis_tes: str, sub_materi: str) -> str:
    komp = KEPMENPANRB_2026["skd"]["komponen"].get(jenis_tes, {})
    subs = komp.get("sub_materi", {})
    for k, v in subs.items():
        if k.lower() in sub_materi.lower() or sub_materi.lower() in k.lower():
            return v
    return "Penguasaan konsep kompetensi jabatan dan penalaran analitis berbasis studi kasus regulasi terkini."


def hitung_hasil_skd(questions: list, answers: dict, question_times: dict = None):
    question_times = question_times or {}
    skor = {"TWK": 0, "TIU": 0, "TKP": 0}
    jumlah_butir = {"TWK": 0, "TIU": 0, "TKP": 0}
    sub_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        j_tes = q["jenis_tes"]
        sub = q["sub_materi"]
        lvl = q["difficulty_level"]
        jumlah_butir[j_tes] = jumlah_butir.get(j_tes, 0) + 1

        ans_lbl = answers.get(q["no"], "-")
        pts = int(q["options"][ans_lbl]["score"]) if ans_lbl in q["options"] else 0
        dur = int(question_times.get(q["no"], 25))

        skor[j_tes] = skor.get(j_tes, 0) + pts

        key_sub = f"{j_tes} — {sub}"
        if key_sub not in sub_stats:
            sub_stats[key_sub] = {"jenis_tes": j_tes, "sub_materi": sub, "jumlah": 0, "skor": 0, "maks": 0, "detik": 0}
        sub_stats[key_sub]["jumlah"] += 1
        sub_stats[key_sub]["skor"] += pts
        sub_stats[key_sub]["maks"] += 5
        sub_stats[key_sub]["detik"] += dur

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += pts
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += dur

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jenis_tes": j_tes,
            "sub_materi": sub,
            "difficulty_level": lvl,
            "jawaban_user": ans_lbl,
            "skor_diperoleh": pts,
            "durasi_detik": dur,
        })

    is_sample_mode = len(questions) < 110
    proj_twk = round((skor["TWK"] / max(1, jumlah_butir["TWK"] * 5)) * 150) if jumlah_butir["TWK"] else 0
    proj_tiu = round((skor["TIU"] / max(1, jumlah_butir["TIU"] * 5)) * 175) if jumlah_butir["TIU"] else 0
    proj_tkp = round((skor["TKP"] / max(1, jumlah_butir["TKP"] * 5)) * 225) if jumlah_butir["TKP"] else 0
    proj_total = proj_twk + proj_tiu + proj_tkp

    eval_twk = proj_twk if is_sample_mode else skor["TWK"]
    eval_tiu = proj_tiu if is_sample_mode else skor["TIU"]
    eval_tkp = proj_tkp if is_sample_mode else skor["TKP"]

    lulus_pg = (eval_twk >= 65) and (eval_tiu >= 80) and (eval_tkp >= 166)
    status_pg = "LULUS PASSING GRADE (P/L)" if lulus_pg else "BELUM MEMENUHI AMBANG BATAS"

    ringkasan_submateri = []
    rekomendasi_list = []
    for key_sub, st_s in sub_stats.items():
        persen = round((st_s["skor"] / max(1, st_s["maks"])) * 100, 1)
        avg_dtk = round(st_s["detik"] / max(1, st_s["jumlah"]), 1)
        status_sub = "Kuat (>=80%)" if persen >= 80 else ("Perlu Penguatan" if persen >= 60 else "Prioritas Utama")
        ringkasan_submateri.append({
            "Sub-Materi": key_sub,
            "Jumlah Soal": st_s["jumlah"],
            "Skor": f"{st_s['skor']}/{st_s['maks']}",
            "Penguasaan (%)": persen,
            "Rata-rata Detik": avg_dtk,
            "Status": status_sub,
        })
        if persen < 80 or avg_dtk > 55:
            rekomendasi_list.append({
                "bidang": key_sub,
                "prioritas": "PRIORITAS TINGGI" if persen < 60 else "PRIORITAS MENENGAH",
                "penguasaan_persen": persen,
                "avg_detik": avg_dtk,
                "fokus_peningkatan": _cari_deskripsi_submateri(st_s["jenis_tes"], st_s["sub_materi"]),
                "saran_aksi": f"Kerjakan minimal 25 butir drill khusus '{st_s['sub_materi']}' mulai level Basic menuju HOTS & FR dengan target waktu <= 50 detik/soal."
            })

    ringkasan_rek = "; ".join([r["bidang"] for r in rekomendasi_list[:3]]) or "Seluruh sub-materi optimal (>=80%)"

    return {
        "twk": skor["TWK"],
        "tiu": skor["TIU"],
        "tkp": skor["TKP"],
        "total_mentah": skor["TWK"] + skor["TIU"] + skor["TKP"],
        "proj_twk": proj_twk,
        "proj_tiu": proj_tiu,
        "proj_tkp": proj_tkp,
        "proj_total": proj_total,
        "is_sample_mode": is_sample_mode,
        "status_pg": status_pg,
        "ringkasan_submateri": ringkasan_submateri,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": ringkasan_rek,
        "level_stats": level_stats,
        "detail_jawaban": detail_jawaban,
    }


def hitung_hasil_skb(questions: list, answers: dict, tipe_jabatan: str = "NON_HITUNGAN_100",
                     is_kdkmp_knmp: bool = False, nilai_tpk: int = 0, question_times: dict = None):
    question_times = question_times or {}
    nilai_maks = 400 if tipe_jabatan == "HITUNGAN_80" else 500
    skor_murni = 0
    sub_stats = {}
    level_stats = {
        "Basic / Standard": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "Intermediate": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
        "HOTS & FR": {"jumlah_soal": 0, "skor": 0, "maks": 0, "total_detik": 0},
    }
    detail_jawaban = []

    for q in questions:
        sub = q["sub_materi"]
        lvl = q["difficulty_level"]
        ans_lbl = answers.get(q["no"], "-")
        pts = int(q["options"][ans_lbl]["score"]) if ans_lbl in q["options"] else 0
        dur = int(question_times.get(q["no"], 30))
        skor_murni += pts

        if sub not in sub_stats:
            sub_stats[sub] = {"jumlah": 0, "skor": 0, "maks": 0, "detik": 0}
        sub_stats[sub]["jumlah"] += 1
        sub_stats[sub]["skor"] += pts
        sub_stats[sub]["maks"] += 5
        sub_stats[sub]["detik"] += dur

        if lvl in level_stats:
            level_stats[lvl]["jumlah_soal"] += 1
            level_stats[lvl]["skor"] += pts
            level_stats[lvl]["maks"] += 5
            level_stats[lvl]["total_detik"] += dur

        detail_jawaban.append({
            "kode_soal": q["kode_soal"],
            "jenis_tes": "SKB",
            "sub_materi": sub,
            "difficulty_level": lvl,
            "jawaban_user": ans_lbl,
            "skor_diperoleh": pts,
            "durasi_detik": dur,
        })

    tambahan_afirmasi = (0.10 * nilai_maks) if (is_kdkmp_knmp and nilai_tpk >= 120) else 0.0
    skor_akhir = min(float(nilai_maks), float(skor_murni) + tambahan_afirmasi)

    ringkasan_submateri = []
    rekomendasi_list = []
    for sub_name, st_s in sub_stats.items():
        persen = round((st_s["skor"] / max(1, st_s["maks"])) * 100, 1)
        avg_dtk = round(st_s["detik"] / max(1, st_s["jumlah"]), 1)
        ringkasan_submateri.append({
            "Sub-Materi": sub_name,
            "Jumlah Soal": st_s["jumlah"],
            "Skor": f"{st_s['skor']}/{st_s['maks']}",
            "Penguasaan (%)": persen,
            "Rata-rata Detik": avg_dtk,
            "Status": "Kuat (>=80%)" if persen >= 80 else "Perlu Pendalaman",
        })
        if persen < 80:
            rekomendasi_list.append({
                "bidang": sub_name,
                "prioritas": "PRIORITAS TINGGI" if persen < 60 else "PRIORITAS MENENGAH",
                "penguasaan_persen": persen,
                "avg_detik": avg_dtk,
                "fokus_peningkatan": "Pendalaman regulasi jabatan fungsional, standar teknis instansi pembina, dan studi kasus bidang.",
                "saran_aksi": f"Pelajari kembali modul regulasi dan kerjakan latihan terfokus pada '{sub_name}'."
            })

    return {
        "skor_murni": skor_murni,
        "nilai_maks": nilai_maks,
        "tambahan_afirmasi": tambahan_afirmasi,
        "skor_akhir": skor_akhir,
        "ringkasan_submateri": ringkasan_submateri,
        "rekomendasi_list": rekomendasi_list,
        "ringkasan_rekomendasi": "; ".join([r["bidang"] for r in rekomendasi_list[:3]]) or "Kompetensi SKB Optimal",
        "level_stats": level_stats,
        "detail_jawaban": detail_jawaban,
    }
