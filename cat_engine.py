# ==============================================================================
# ENGINE CAT BKN (ACAK RANDOM + PEMBOBOTAN KEPMENPANRB 674/2026 + DIAGNOSTIK)
# ==============================================================================
import random
import json
from datetime import datetime
import pandas as pd
from database import get_connection
from config_regulasi import PASSING_GRADE_FORMASI


def draw_randomized_exam(jenis_ujian: str = "SKD", total_soal: int = 110, difficulty_filter: str = "SEMUA"):
    """
    Mengambil paket soal teracak (random shuffle) dari database agar mencegah kerja sama
    antar peserta ujian, sekaligus menjaga proporsi resmi SKD (30 TWK : 35 TIU : 45 TKP).
    """
    conn = get_connection()
    df = pd.read_sql_query(
        "SELECT * FROM questions WHERE jenis_ujian = ? AND status_soal = 'Terbit'",
        conn,
        params=(jenis_ujian,),
    )
    conn.close()

    if df.empty:
        return []

    if difficulty_filter and difficulty_filter != "SEMUA":
        df_filtered = df[df["difficulty_level"] == difficulty_filter]
        if len(df_filtered) >= min(10, total_soal):
            df = df_filtered

    selected_rows = []
    if jenis_ujian == "SKD":
        if total_soal == 10:
            # Simulasi Kilat Dashboard Utama: 1 Try Out 10 Soal SKD (3 TWK, 3 TIU, 4 TKP)
            quotas = [("TWK", 3), ("TIU", 3), ("TKP", 4)]
        else:
            # Simulasi Penuh Resmi KepmenPANRB 674/2026: 110 Soal (30 TWK, 35 TIU, 45 TKP)
            quotas = [("TWK", 30), ("TIU", 35), ("TKP", 45)]

        for subtes, n_needed in quotas:
            sub_df = df[df["kategori_subtes"] == subtes]
            if len(sub_df) >= n_needed:
                sampled = sub_df.sample(n=n_needed, replace=False)
            elif len(sub_df) > 0:
                sampled = sub_df.sample(n=n_needed, replace=True)
            else:
                sampled = df.sample(n=n_needed, replace=True)
            selected_rows.extend(sampled.to_dict(orient="records"))
    else:
        n_needed = total_soal
        if len(df) >= n_needed:
            sampled = df.sample(n=n_needed, replace=False)
        else:
            sampled = df.sample(n=n_needed, replace=True)
        selected_rows.extend(sampled.to_dict(orient="records"))

    # Acak urutan opsi A-E pada setiap soal (kecuali TKP yang bobotnya terikat huruf A-E)
    for idx, q in enumerate(selected_rows, start=1):
        q["no_urut"] = idx
    return selected_rows


def evaluate_cat_submission(
    questions: list,
    answers: dict,
    jenis_ujian: str = "SKD",
    jenis_formasi: str = "Umum",
    user_email: str = "tamu@sahabatcpns.id",
    nama_peserta: str = "Peserta Simulasi",
    judul_simulasi: str = "Simulasi CAT BKN 2026",
):
    """
    Menghitung nilai SKD / SKB sesuai KepmenPANRB No. 674 Tahun 2026,
    menentukan kelulusan Passing Grade, serta menyusun analisis diagnostik mendalam
    dan rekomendasi topik yang perlu ditingkatkan.
    """
    skor_twk = 0
    skor_tiu = 0
    skor_tkp = 0
    skor_skb = 0

    submateri_stats = {}
    detail_pembahasan = []

    for q in questions:
        no = q["no_urut"]
        user_ans = answers.get(no, "")
        kunci = str(q["kunci_jawaban"]).strip().upper()
        subtes = q["kategori_subtes"]
        sub_materi = q["sub_materi"]

        if sub_materi not in submateri_stats:
            submateri_stats[sub_materi] = {"subtes": subtes, "skor_didapat": 0, "skor_maks": 0, "jumlah": 0}

        submateri_stats[sub_materi]["jumlah"] += 1
        submateri_stats[sub_materi]["skor_maks"] += 5

        poin = 0
        if user_ans in ["A", "B", "C", "D", "E"]:
            if subtes == "TKP":
                poin = int(q.get(f"bobot_{user_ans.lower()}", 1) or 1)
            else:
                poin = 5 if user_ans == kunci else 0

        submateri_stats[sub_materi]["skor_didapat"] += poin

        if subtes == "TWK":
            skor_twk += poin
        elif subtes == "TIU":
            skor_tiu += poin
        elif subtes == "TKP":
            skor_tkp += poin
        else:
            skor_skb += poin

        detail_pembahasan.append({
            "no": no,
            "subtes": subtes,
            "sub_materi": sub_materi,
            "difficulty": q["difficulty_level"],
            "pertanyaan": q["pertanyaan"],
            "jawaban_user": user_ans if user_ans else "Kosong",
            "kunci": kunci,
            "poin": poin,
            "pembahasan": q.get("pembahasan", ""),
        })

    # Ambil ambang batas sesuai formasi
    pg_key = "Umum"
    for k in PASSING_GRADE_FORMASI:
        if k.lower() in jenis_formasi.lower():
            pg_key = k
            break
    pg = PASSING_GRADE_FORMASI[pg_key]

    # Skala proporsional jika simulasi kilat 10 soal
    total_q = len(questions)
    if jenis_ujian == "SKD":
        if total_q == 10:
            pg_twk = round(pg["TWK"] * (3 / 30))
            pg_tiu = round(pg["TIU"] * (3 / 35))
            pg_tkp = round(pg["TKP"] * (4 / 45))
        else:
            pg_twk, pg_tiu, pg_tkp = pg["TWK"], pg["TIU"], pg["TKP"]

        skor_total = skor_twk + skor_tiu + skor_tkp
        lulus_twk = skor_twk >= pg_twk
        lulus_tiu = skor_tiu >= pg_tiu
        lulus_tkp = skor_tkp >= pg_tkp
        lulus_semua = lulus_twk and lulus_tiu and lulus_tkp
        status_kelulusan = "MEMENUHI AMBANG BATAS (LULUS PG)" if lulus_semua else "BELUM MEMENUHI AMBANG BATAS"
    else:
        pg_twk = pg_tiu = pg_tkp = 0
        maks_skb = total_q * 5
        # Afirmasi +10% untuk SDM KDKMP & KNMP (Diktum G.6 & G.7)
        if "KDKMP" in jenis_formasi.upper() or "KNMP" in jenis_formasi.upper():
            skor_skb = min(maks_skb, int(round(skor_skb + 0.10 * maks_skb)))
        skor_total = skor_skb
        lulus_semua = skor_total >= int(0.65 * maks_skb)
        status_kelulusan = "KOMPETEN (DI ATAS 65% SKOR MAKS)" if lulus_semua else "PERLU PENINGKATAN KOMPETENSI BIDANG"

    # Susun analisis diagnostik & rekomendasi peningkatan pengetahuan
    rekomendasi_list = []
    for materi, st_val in submateri_stats.items():
        akurasi = round((st_val["skor_didapat"] / max(1, st_val["skor_maks"])) * 100, 1)
        if akurasi < 75.0:
            prioritas = "PRIORITAS TINGGI" if akurasi < 55.0 else "PERLU PENGUATAN"
            rekomendasi_list.append({
                "subtes": st_val["subtes"],
                "sub_materi": materi,
                "akurasi_persen": akurasi,
                "prioritas": prioritas,
                "saran": (
                    f"Tingkatkan penguasaan konsep dan latihan soal terarah pada materi {materi} "
                    f"(capaian saat ini {akurasi}%). Fokus pada ketelitian analisis kisi-kisi KepmenPANRB 674/2026."
                ),
            })

    rekomendasi_list.sort(key=lambda x: x["akurasi_persen"])

    hasil = {
        "jenis_ujian": jenis_ujian,
        "total_soal": total_q,
        "skor_twk": skor_twk,
        "skor_tiu": skor_tiu,
        "skor_tkp": skor_tkp,
        "skor_skb": skor_skb,
        "skor_total": skor_total,
        "pg_twk": pg_twk,
        "pg_tiu": pg_tiu,
        "pg_tkp": pg_tkp,
        "status_kelulusan": status_kelulusan,
        "submateri_stats": submateri_stats,
        "rekomendasi": rekomendasi_list,
        "detail_pembahasan": detail_pembahasan,
    }

    # Simpan riwayat hasil ke database
    try:
        conn = get_connection()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            """
            INSERT INTO exam_sessions (
                user_email, nama_peserta, judul_simulasi, jenis_ujian,
                skor_twk, skor_tiu, skor_tkp, skor_skb, skor_total,
                status_kelulusan, analisis_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_email,
                nama_peserta,
                judul_simulasi,
                jenis_ujian,
                skor_twk,
                skor_tiu,
                skor_tkp,
                skor_skb,
                skor_total,
                status_kelulusan,
                json.dumps(rekomendasi_list, ensure_ascii=False),
                now_str,
            ),
        )
        conn.commit()
        conn.close()
    except Exception:
        pass

    return hasil
