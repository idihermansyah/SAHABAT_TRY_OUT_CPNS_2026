"""Mesin Antarmuka Ujian CAT BKN Interaktif dengan Analisis, Visualisasi & Rekomendasi Materi."""

import pandas as pd
import streamlit as st
from config_regulasi import PASSING_GRADE_SKD
from database import save_exam_result

REKOMENDASI_MATERI = {
    "TWK": [
        "Nasionalisme, Bela Negara, dan Integritas ASN",
        "Pilar Negara (Pancasila, UUD 1945, Bhinneka Tunggal Ika, NKRI)",
        "Bahasa Indonesia (EYD, Ide Pokok, Kalimat Efektif)",
    ],
    "TIU": [
        "Kemampuan Verbal (Analogi, Silogisme, Analitis)",
        "Kemampuan Numerik (Berhitung Cepat, Deret Angka, Perbandingan, Soal Cerita)",
        "Kemampuan Figural (Analogi, Ketidaksamaan, Serial Gambar)",
    ],
    "TKP": [
        "Pelayanan Publik & Jejaring Kerja",
        "Sosial Budaya & Teknologi Informasi Komunikasi (TIK)",
        "Profesionalisme & Anti-Radikalisme",
    ],
    "SKB": [
        "Penguasaan Substansi Teknis Formasi Jabatan",
        "Regulasi Terbaru & Studi Kasus Kedinasan",
    ],
}


def analyze_exam_results(questions: list, answers: dict) -> dict:
    """Menghitung metrik presisi per kategori serta menyusun rekomendasi belajar."""
    total_q = len(questions)
    benar_total = 0
    salah_total = 0
    kosong_total = 0

    stats = {}
    for i, item in enumerate(questions):
        kat = str(item.get("kategori", "SKD")).upper()
        if kat not in stats:
            stats[kat] = {"total": 0, "benar": 0, "salah": 0, "kosong": 0, "skor": 0}
        stats[kat]["total"] += 1

        ans = answers.get(i, "")
        if not ans:
            kosong_total += 1
            stats[kat]["kosong"] += 1
        elif ans.startswith(f"{item['kunci']}."):
            benar_total += 1
            stats[kat]["benar"] += 1
            stats[kat]["skor"] += 5
        else:
            salah_total += 1
            stats[kat]["salah"] += 1

    rows = []
    rekomendasi = []
    for kat, d in stats.items():
        akurasi = (d["benar"] / d["total"] * 100.0) if d["total"] > 0 else 0.0
        pg = PASSING_GRADE_SKD.get(kat, 0)
        if pg > 0:
            status = "✅ Lulus PG" if d["skor"] >= pg else "❌ Belum Lulus PG"
        else:
            status = "✅ Baik" if akurasi >= 70 else "⚠️ Perlu Ditingkatkan"

        rows.append({
            "Kategori": kat,
            "Jumlah Soal": d["total"],
            "Benar": d["benar"],
            "Salah": d["salah"],
            "Kosong": d["kosong"],
            "Skor": d["skor"],
            "Passing Grade": pg if pg > 0 else "-",
            "Akurasi (%)": round(akurasi, 1),
            "Status": status,
        })

        if (pg > 0 and d["skor"] < pg) or akurasi < 70.0:
            rekomendasi.append({
                "kategori": kat,
                "akurasi": round(akurasi, 1),
                "skor": d["skor"],
                "pg": pg,
                "materi": REKOMENDASI_MATERI.get(kat, ["Latihan soal intensif dan review pembahasan kategori ini."]),
            })

    skor_total = benar_total * 5
    akurasi_total = (benar_total / total_q * 100.0) if total_q > 0 else 0.0
    return {
        "total": total_q,
        "benar": benar_total,
        "salah": salah_total,
        "kosong": kosong_total,
        "skor_total": skor_total,
        "akurasi_total": round(akurasi_total, 1),
        "df_kategori": pd.DataFrame(rows),
        "rekomendasi": rekomendasi,
    }


def render_cat_exam_interface(title: str, questions: list, duration_minutes: int = 100, session_prefix: str = "cat"):
    """Menampilkan antarmuka ujian CAT interaktif dan menyimpan hasil ke SQLite."""
    st.subheader(f"🖥️ {title}")
    st.caption(f"Total Soal: **{len(questions)} Butir** | Durasi: **{duration_minutes} Menit** | Tersinkronisasi Database")

    if not questions:
        st.warning("Belum ada soal tersedia pada database. Silakan tambahkan melalui menu Bank Soal Admin.")
        return

    ans_key = f"{session_prefix}_answers"
    if ans_key not in st.session_state:
        st.session_state[ans_key] = {}

    idx_key = f"{session_prefix}_idx"
    if idx_key not in st.session_state:
        st.session_state[idx_key] = 0

    done_key = f"{session_prefix}_done"
    if done_key not in st.session_state:
        st.session_state[done_key] = False

    total = len(questions)
    idx = max(0, min(st.session_state[idx_key], total - 1))
    q = questions[idx]

    st.progress((idx + 1) / total, text=f"Progres Pengerjaan: Soal {idx + 1} dari {total}")
    st.markdown(f"**Kategori:** `{q.get('kategori', 'SKD')}` | **Tingkat:** `{q.get('tingkat_kesulitan', 'Basic / Standard')}`")
    st.markdown(f"#### {q['pertanyaan']}")

    prev_ans = st.session_state[ans_key].get(idx)
    opsi_list = q["opsi"]
    default_index = opsi_list.index(prev_ans) if prev_ans in opsi_list else None

    pilihan = st.radio(
        "Pilih jawaban terbaik Anda:",
        opsi_list,
        index=default_index,
        key=f"{session_prefix}_radio_{idx}",
    )
    if pilihan is not None:
        st.session_state[ans_key][idx] = pilihan

    col_prev, col_info, col_next, col_finish = st.columns([1.2, 1.5, 1.2, 1.5])
    with col_prev:
        if st.button("⬅️ Sebelumnya", disabled=(idx == 0), use_container_width=True, key=f"{session_prefix}_prev"):
            st.session_state[idx_key] = max(0, idx - 1)
            st.rerun()
    with col_info:
        dijawab = len(st.session_state[ans_key])
        st.info(f"Terjawab: **{dijawab} / {total}**")
    with col_next:
        if st.button("Selanjutnya ➡️", disabled=(idx == total - 1), use_container_width=True, key=f"{session_prefix}_next"):
            st.session_state[idx_key] = min(total - 1, idx + 1)
            st.rerun()
    with col_finish:
        if st.button("✅ Selesai & Simpan Skor", type="primary", use_container_width=True, key=f"{session_prefix}_finish"):
            analysis = analyze_exam_results(questions, st.session_state[ans_key])
            user = st.session_state.get("user_info")
            uid = user.get("id") if isinstance(user, dict) else None
            save_exam_result(uid, session_prefix, analysis["skor_total"])
            st.session_state[done_key] = True
            st.session_state[f"{session_prefix}_analysis"] = analysis
            st.rerun()

    if st.session_state.get(done_key):
        analysis = st.session_state.get(f"{session_prefix}_analysis") or analyze_exam_results(questions, st.session_state[ans_key])
        st.success(
            f"🎉 Ujian selesai & skor tersimpan ke database! "
            f"Jawaban benar: **{analysis['benar']}/{analysis['total']}** | Skor Total: **{analysis['skor_total']}**"
        )

        # --- ANALISIS & VISUALISASI PRESISI HASIL TRY OUT ---
        st.markdown("---")
        st.markdown("### 📊 Analisis & Visualisasi Hasil Try Out")
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Skor Total", f"{analysis['skor_total']}")
        m2.metric("Akurasi", f"{analysis['akurasi_total']}%")
        m3.metric("Benar", f"{analysis['benar']}")
        m4.metric("Salah", f"{analysis['salah']}")
        m5.metric("Kosong", f"{analysis['kosong']}")

        df_kat = analysis["df_kategori"]
        if not df_kat.empty:
            st.dataframe(df_kat, use_container_width=True, hide_index=True)

            col_chart1, col_chart2 = st.columns(2)
            with col_chart1:
                st.caption("📈 Perbandingan Skor per Kategori")
                st.bar_chart(df_kat.set_index("Kategori")[["Skor"]], color="#4F46E5")
            with col_chart2:
                st.caption("🎯 Tingkat Akurasi (%) per Kategori")
                st.bar_chart(df_kat.set_index("Kategori")[["Akurasi (%)"]], color="#0D9488")

        # --- REKOMENDASI MATERI YANG PERLU DIPELAJARI ULANG ---
        st.markdown("### 📚 Rekomendasi Materi yang Perlu Dipelajari Ulang")
        rekom = analysis["rekomendasi"]
        if not rekom:
            st.success("🌟 Luar biasa! Seluruh kategori telah melampaui ambang batas (akurasi ≥ 70%). Pertahankan performa Anda dengan latihan soal HOTS.")
        else:
            for item in rekom:
                pg_info = f" | Passing Grade: **{item['pg']}**" if item["pg"] > 0 else ""
                with st.expander(f"⚠️ Prioritas Belajar: **{item['kategori']}** (Skor: {item['skor']}{pg_info} • Akurasi: {item['akurasi']}%)", expanded=True):
                    for m in item["materi"]:
                        st.markdown(f"- {m}")

        st.markdown("---")
        if st.button("🔄 Mulai Try Out Baru", type="primary", use_container_width=True, key=f"{session_prefix}_restart"):
            prev_ids_key = f"{session_prefix}_used_ids"
            existing_ids = set(st.session_state.get(prev_ids_key, []))
            current_ids = {q["id"] for q in questions if isinstance(q.get("id"), int) and q["id"] > 0}
            st.session_state[prev_ids_key] = list(existing_ids.union(current_ids))
            st.session_state.pop(f"{session_prefix}_active_questions", None)
            st.session_state[ans_key] = {}
            st.session_state[idx_key] = 0
            st.session_state[done_key] = False
            st.session_state.pop(f"{session_prefix}_analysis", None)
            st.rerun()
