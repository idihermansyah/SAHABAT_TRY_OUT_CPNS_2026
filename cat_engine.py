# -*- coding: utf-8 -*-
"""
cat_engine.py
Mesin Pengacakan Soal Anti-Kerjasama & Kalkulator Penilaian Resmi
Sesuai Keputusan Menteri PANRB Nomor 674 Tahun 2026.
"""

import random
import pandas as pd
from database import get_connection, init_db
from config_regulasi import (
    PASSING_GRADE_SKD,
    SKOR_MAKS_SKD,
    REKOMENDASI_MATERI,
)


def draw_randomized_exam(jenis_ujian: str = "SKD", jumlah_soal: int = 110, difficulty_filter: str = "SEMUA"):
    """
    Menarik dan mengacak soal secara random untuk mencegah kerja sama antar peserta.
    - Jika SKD 110 soal: proporsi resmi 30 TWK, 35 TIU, 45 TKP.
    - Jika SKD 10 soal (Dashboard Kilat): proporsi 3 TWK, 3 TIU, 4 TKP.
    - Jika SKB 80/100 soal: proporsi merata dari bank soal SKB.
    """
    init_db()
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM bank_soal WHERE jenis_ujian = ?", conn, params=[jenis_ujian])
    conn.close()

    if df.empty:
        return []

    if difficulty_filter != "SEMUA":
        df_sub = df[df["difficulty_level"] == difficulty_filter]
        if not df_sub.empty:
            df = df_sub

    selected_records = []
    if jenis_ujian == "SKD":
        if jumlah_soal == 10:
            kuota = {"TWK": 3, "TIU": 3, "TKP": 4}
        else:
            kuota = {"TWK": 30, "TIU": 35, "TKP": 45}

        for kat in ["TWK", "TIU", "TKP"]:
            pool = df[df["kategori"] == kat].to_dict("records")
            if not pool:
                pool = df.to_dict("records")
            random.shuffle(pool)
            needed = kuota[kat]
            for idx in range(needed):
                base_q = dict(pool[idx % len(pool)])
                if idx >= len(pool):
                    base_q["kode_soal"] = f"{base_q['kode_soal']}-V{idx + 1}"
                selected_records.append(base_q)
    else:
        pool = df.to_dict("records")
        random.shuffle(pool)
        for idx in range(jumlah_soal):
            base_q = dict(pool[idx % len(pool)])
            if idx >= len(pool):
                base_q["kode_soal"] = f"{base_q['kode_soal']}-V{idx + 1}"
            selected_records.append(base_q)

    # Tambahkan nomor urut tampilan 1..N (khusus SKD tetap terurut TWK -> TIU -> TKP namun soal di dalamnya teracak)
    for i, item in enumerate(selected_records, start=1):
        item["nomor_tampil"] = i
    return selected_records


def evaluate_cat_exam(questions: list, answers: dict, jenis_ujian: str, formasi_label: str = "Umum"):
    """
    Menghitung skor akhir, status ambang batas (Passing Grade), akurasi per sub-materi,
    dan menyusun rekomendasi peningkatan pengetahuan yang mendalam & akurat.
    """
    skor_twk = 0
    skor_tiu = 0
    skor_tkp = 0
    skor_skb = 0

    sub_stats = {}
    detail_rows = []

    for q in questions:
        no = q["nomor_tampil"]
        kat = q["kategori"]
        sub = q["sub_materi"]
        ans = answers.get(no, "")
        kunci = q["kunci_jawaban"].strip().upper()

        if sub not in sub_stats:
            sub_stats[sub] = {"kategori": kat, "total": 0, "skor": 0, "maks": 0, "benar": 0}
        sub_stats[sub]["total"] += 1
        sub_stats[sub]["maks"] += 5

        poin_soal = 0
        if ans in ["A", "B", "C", "D", "E"]:
            if kat == "TKP":
                bobot_map = {
                    "A": int(q.get("bobot_a") or 1),
                    "B": int(q.get("bobot_b") or 1),
                    "C": int(q.get("bobot_c") or 1),
                    "D": int(q.get("bobot_d") or 1),
                    "E": int(q.get("bobot_e") or 1),
                }
                poin_soal = bobot_map.get(ans, 0)
                if poin_soal == 5:
                    sub_stats[sub]["benar"] += 1
            else:
                if ans == kunci:
                    poin_soal = 5
                    sub_stats[sub]["benar"] += 1
                else:
                    poin_soal = 0

        sub_stats[sub]["skor"] += poin_soal
        if kat == "TWK":
            skor_twk += poin_soal
        elif kat == "TIU":
            skor_tiu += poin_soal
        elif kat == "TKP":
            skor_tkp += poin_soal
        else:
            skor_skb += poin_soal

        detail_rows.append({
            "No": no,
            "Kategori": kat,
            "Sub-Materi": sub,
            "Kesulitan": q["difficulty_level"],
            "Jawaban Anda": ans if ans else "Kosong",
            "Kunci": kunci,
            "Poin": poin_soal,
            "Pembahasan": q.get("pembahasan", "-")
        })

    # Tentukan Passing Grade sesuai Jenis Penetapan Formasi
    pg_key = "Umum"
    if "Cumlaude" in formasi_label or "Diaspora" in formasi_label:
        pg_key = "Cumlaude / Diaspora"
    elif "Disabilitas" in formasi_label or "Papua" in formasi_label:
        pg_key = "Penyandang Disabilitas / Putra-Putri Papua"

    pg = PASSING_GRADE_SKD[pg_key]
    total_soal = len(questions)

    if jenis_ujian == "SKD":
        # Skala proporsional apabila simulasi kilat 10 soal
        scale = 110 / total_soal if total_soal > 0 else 1.0
        est_twk = round(skor_twk * scale)
        est_tiu = round(skor_tiu * scale)
        est_tkp = round(skor_tkp * scale)
        skor_total = skor_twk + skor_tiu + skor_tkp

        lulus_pg = (est_twk >= pg["TWK"]) and (est_tiu >= pg["TIU"]) and (est_tkp >= pg["TKP"])
        status_kelulusan = "MEMENUHI NILAI AMBANG BATAS (LULUS PG)" if lulus_pg else "BELUM MEMENUHI NILAI AMBANG BATAS"
    else:
        maks_skb = total_soal * 5
        afirmasi_bonus = 0
        if "KDKMP" in formasi_label or "KNMP" in formasi_label:
            # Diktum G.6 & G.7: +10% dari nilai maksimal SKB, dibatasi maks_skb
            afirmasi_bonus = int(0.10 * maks_skb)
        skor_akhir_skb = min(maks_skb, skor_skb + afirmasi_bonus)
        skor_total = skor_akhir_skb
        persen = (skor_akhir_skb / maks_skb * 100) if maks_skb > 0 else 0
        status_kelulusan = f"SKOR AKHIR SKB: {skor_akhir_skb}/{maks_skb} ({persen:.1f}%)"

    # Susun Analisis Sub-Materi & Rekomendasi Peningkatan Pengetahuan
    analisis_sub = []
    rekomendasi_list = []
    for sub_name, st_val in sub_stats.items():
        akurasi = (st_val["skor"] / st_val["maks"] * 100) if st_val["maks"] > 0 else 0
        status_sub = "Kuat (≥80%)" if akurasi >= 80 else ("Cukup (60–79%)" if akurasi >= 60 else "Prioritas Ditingkatkan (<60%)")
        analisis_sub.append({
            "Kategori": st_val["kategori"],
            "Sub-Materi (KepmenPANRB 674/2026)": sub_name,
            "Jumlah Soal": st_val["total"],
            "Skor Diperoleh": f"{st_val['skor']} / {st_val['maks']}",
            "Tingkat Penguasaan (%)": round(akurasi, 1),
            "Status Diagnostik": status_sub
        })
        if akurasi < 75:
            saran_dasar = REKOMENDASI_MATERI.get(st_val["kategori"], REKOMENDASI_MATERI["SKB"])
            rekomendasi_list.append(
                f"• **{st_val['kategori']} — {sub_name}** (Penguasaan {akurasi:.1f}%): {saran_dasar}"
            )

    if not rekomendasi_list:
        rekomendasi_list.append(
            "• **Performa Sangat Baik (≥75% di seluruh sub-materi):** Pertahankan konsistensi manajemen waktu (<50 detik/soal) dan tingkatkan latihan pada level **HOTS & FR**."
        )

    return {
        "skor_twk": skor_twk,
        "skor_tiu": skor_tiu,
        "skor_tkp": skor_tkp,
        "skor_skb": skor_skb,
        "skor_total": skor_total,
        "status_kelulusan": status_kelulusan,
        "pg_applied": pg,
        "analisis_sub_df": pd.DataFrame(analisis_sub),
        "detail_df": pd.DataFrame(detail_rows),
        "rekomendasi": rekomendasi_list,
    }
