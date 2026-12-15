# -*- coding: utf-8 -*-
"""
cat_engine.py
Mesin Simulasi Computer Assisted Test (CAT) Berstandar BKN 2026:
- Timer mundur real-time berbasis timestamp sesi (anti-reset saat navigasi soal)
- Mendukung waktu Reguler (100m SKD / 90m SKB) & Disabilitas Sensorik Netra (130m SKD / 120m SKB)
- Navigasi matriks nomor soal interaktif (Sudah Dijawab = Teal, Ragu-Ragu = Gold, Kosong = Putih)
- Perhitungan skor otomatis sesuai KepmenPANRB No. 674 Tahun 2026 (TWK, TIU, TKP skala 1-5, SKB)
- Visualisasi Grafik Radar / Batang Plotly & Rekomendasi Belajar Otomatis + Pembahasan Lengkap
"""

import time
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from config_regulasi import PASSING_GRADE_SKD, REKOMENDASI_MATERI
from database import fetch_exam_questions, save_exam_result


def start_cat_session(paket_info: dict, user_info: dict):
    """Menginisialisasi state ujian CAT baru ke dalam st.session_state."""
    jenis_ujian = paket_info["kategori_ujian"]
    total_soal = int(paket_info["jumlah_soal"])
    durasi_menit = int(paket_info["durasi_menit"])

    # Penyesuaian durasi khusus Disabilitas Sensorik Netra jika dipilih pengguna
    mode_waktu = user_info.get("mode_waktu_cat", "")
    if "130 Menit" in mode_waktu and total_soal >= 100:
        durasi_menit = 130 if jenis_ujian == "SKD" else 120

    questions = fetch_exam_questions(
        jenis_ujian=jenis_ujian,
        difficulty_level=paket_info["difficulty_level"],
        total_soal=total_soal
    )

    st.session_state["cat_active"] = True
    st.session_state["cat_finished"] = False
    st.session_state["cat_paket"] = paket_info
    st.session_state["cat_questions"] = questions
    st.session_state["cat_answers"] = {}      # {idx: 'A'/'B'/'C'/'D'/'E'}
    st.session_state["cat_ragu"] = set()      # set of idx
    st.session_state["cat_current_idx"] = 0
    st.session_state["cat_start_ts"] = time.time()
    st.session_state["cat_duration_sec"] = durasi_menit * 60
    st.session_state["cat_result_summary"] = None


def evaluate_and_finish_cat(user_info: dict):
    """Menghitung skor akhir ujian CAT, mengecek Passing Grade, dan menyimpan riwayat ke SQLite."""
    questions = st.session_state.get("cat_questions", [])
    answers = st.session_state.get("cat_answers", {})
    paket = st.session_state.get("cat_paket", {})
    start_ts = st.session_state.get("cat_start_ts", time.time())
    durasi_pakai = max(1, int(time.time() - start_ts))

    skor_twk, skor_tiu, skor_tkp, skor_skb = 0, 0, 0, 0
    sub_stats = {}
    review_items = []

    for idx, q in enumerate(questions):
        ans = answers.get(idx, "")
        kat = q["kategori"]
        sub = q["sub_materi"]
        kunci = q["kunci_jawaban"].strip().upper()
        poin = 0

        if ans in ["A", "B", "C", "D", "E"]:
            if kat == "TKP":
                poin = int(q.get(f"bobot_{ans.lower()}", 0))
            else:
                poin = 5 if ans == kunci else 0

        if kat == "TWK":
            skor_twk += poin
        elif kat == "TIU":
            skor_tiu += poin
        elif kat == "TKP":
            skor_tkp += poin
        else:
            skor_skb += poin

        sub_stats.setdefault(kat, {"skor": 0, "maks": 0, "benar": 0, "total": 0})
        sub_stats[kat]["skor"] += poin
        sub_stats[kat]["maks"] += 5
        sub_stats[kat]["total"] += 1
        if (kat == "TKP" and poin == 5) or (kat != "TKP" and ans == kunci):
            sub_stats[kat]["benar"] += 1

        review_items.append({
            "no": idx + 1,
            "kode": q["kode_soal"],
            "kategori": kat,
            "sub_materi": sub,
            "pertanyaan": q["pertanyaan"],
            "opsi": {
                "A": q["opsi_a"], "B": q["opsi_b"], "C": q["opsi_c"],
                "D": q["opsi_d"], "E": q["opsi_e"]
            },
            "jawaban_user": ans if ans else "Tidak Dijawab",
            "kunci": kunci,
            "poin": poin,
            "pembahasan": q["pembahasan"]
        })

    jenis_ujian = paket.get("kategori_ujian", "SKD")
    formasi_raw = user_info.get("jenis_formasi", "Formasi Umum")

    # Tentukan kategori Passing Grade
    pg_key = "Umum"
    if "Cumlaude" in formasi_raw:
        pg_key = "Cumlaude / Diaspora"
    elif "Disabilitas" in formasi_raw or "Papua" in formasi_raw:
        pg_key = "Penyandang Disabilitas / Putra-Putri Papua"
    elif "KDKMP" in formasi_raw or "KNMP" in formasi_raw:
        pg_key = "SDM KDKMP / KNMP"

    pg = PASSING_GRADE_SKD[pg_key]

    if jenis_ujian == "SKD":
        skor_total = skor_twk + skor_tiu + skor_tkp
        if len(questions) < 110:
            # Simulasi Kilat 10 Soal: pakai ambang proporsional 65%
            maks_sim = len(questions) * 5
            status_lulus = "LULUS SIMULASI KILAT" if skor_total >= int(maks_sim * 0.65) else "BELUM MEMENUHI TARGET"
        else:
            lulus_pg = (skor_twk >= pg["TWK"]) and (skor_tiu >= pg["TIU"]) and (skor_tkp >= pg["TKP"])
            status_lulus = "MEMENUHI PASSING GRADE (P/L)" if lulus_pg else "TIDAK MEMENUHI PASSING GRADE (TL)"
    else:
        # Afirmasi +10% untuk SDM KDKMP / KNMP jika berlaku pada SKB
        bonus = int(skor_skb * 0.10) if pg_key == "SDM KDKMP / KNMP" else 0
        skor_total = min(len(questions) * 5, skor_skb + bonus)
        maks_skb = max(1, len(questions) * 5)
        status_lulus = "KOMPETEN / DI ATAS RATA-RATA" if skor_total >= int(maks_skb * 0.60) else "PERLU PENINGKATAN SKB"

    summary = {
        "paket": paket.get("nama_paket", "Simulasi CAT"),
        "jenis_ujian": jenis_ujian,
        "pg_key": pg_key,
        "pg": pg,
        "skor_twk": skor_twk,
        "skor_tiu": skor_tiu,
        "skor_tkp": skor_tkp,
        "skor_skb": skor_skb,
        "skor_total": skor_total,
        "status_kelulusan": status_lulus,
        "durasi_pakai": durasi_pakai,
        "sub_stats": sub_stats,
        "review_items": review_items,
    }

    save_exam_result(
        user_email=user_info.get("email", "tamu@sahabatcpns.id"),
        nama_peserta=user_info.get("nama_lengkap", "Peserta Simulasi"),
        nama_paket=paket.get("nama_paket", "Simulasi CAT"),
        jenis_ujian=jenis_ujian,
        skor_twk=skor_twk,
        skor_tiu=skor_tiu,
        skor_tkp=skor_tkp,
        skor_skb=skor_skb,
        skor_total=skor_total,
        status_kelulusan=status_lulus,
        durasi_pakai_detik=durasi_pakai,
        detail_analisis=sub_stats
    )

    st.session_state["cat_active"] = False
    st.session_state["cat_finished"] = True
    st.session_state["cat_result_summary"] = summary


def render_cat_workspace(user_info: dict):
    """Merender layar ujian CAT aktif atau layar analisis hasil ujian."""
    if st.session_state.get("cat_finished") and st.session_state.get("cat_result_summary"):
        render_post_exam_analysis(st.session_state["cat_result_summary"])
        return

    questions = st.session_state.get("cat_questions", [])
    if not questions:
        st.warning("Bank soal untuk paket ini sedang disiapkan. Silakan pilih paket lain.")
        if st.button("Kembali ke Daftar Paket"):
            st.session_state["cat_active"] = False
            st.rerun()
        return

    paket = st.session_state["cat_paket"]
    elapsed = int(time.time() - st.session_state["cat_start_ts"])
    remaining = max(0, st.session_state["cat_duration_sec"] - elapsed)

    if remaining <= 0:
        evaluate_and_finish_cat(user_info)
        st.rerun()

    mins, secs = divmod(remaining, 60)
    hrs, mins = divmod(mins, 60)
    timer_str = f"{hrs:02d}:{mins:02d}:{secs:02d}"

    idx = st.session_state.get("cat_current_idx", 0)
    idx = max(0, min(idx, len(questions) - 1))
    st.session_state["cat_current_idx"] = idx
    q = questions[idx]

    dijawab_cnt = len(st.session_state["cat_answers"])
    belum_cnt = len(questions) - dijawab_cnt
    ragu_cnt = len(st.session_state["cat_ragu"])

    # Header Resmi Layar CAT BKN (Identitas Ujian + 4 Panel Statistik + Selesai Ujian)
    st.markdown(f"""
    <div class="bkn-header-bar">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
            <div>
                <div style="font-size:0.75rem; letter-spacing:0.06em; color:#FCD34D; font-weight:700; text-transform:uppercase;">
                    🏛️ COMPUTER ASSISTED TEST (CAT) • STANDAR SIMULASI BKN 2026
                </div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif; font-size:1.25rem; font-weight:800; color:#FFFFFF;">
                    {paket['nama_paket']}
                </div>
                <div style="font-size:0.82rem; color:#CBD5E1;">
                    Peserta: <b>{user_info.get('nama_lengkap', 'Peserta Simulasi')}</b> &nbsp;|&nbsp;
                    Formasi: <b>{user_info.get('jenis_formasi', 'Formasi Umum')}</b> &nbsp;|&nbsp;
                    Level: <b>{paket['difficulty_level']}</b>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    s1, s2, s3, s4, s5 = st.columns([1.4, 1.4, 1.4, 1.8, 2.0])
    with s1:
        st.markdown(f"<div class='bkn-stat-box'><div class='bkn-stat-title'>Jumlah Soal</div><div class='bkn-stat-num'>{len(questions)}</div></div>", unsafe_allow_html=True)
    with s2:
        st.markdown(f"<div class='bkn-stat-box' style='border-bottom:3px solid #0D9488;'><div class='bkn-stat-title'>Soal Dijawab</div><div class='bkn-stat-num' style='color:#0D9488;'>{dijawab_cnt}</div></div>", unsafe_allow_html=True)
    with s3:
        st.markdown(f"<div class='bkn-stat-box' style='border-bottom:3px solid #EF4444;'><div class='bkn-stat-title'>Belum Dijawab</div><div class='bkn-stat-num' style='color:#DC2626;'>{belum_cnt}</div></div>", unsafe_allow_html=True)
    with s4:
        st.markdown(f"<div class='cat-timer-box'>⏱️ {timer_str}</div>", unsafe_allow_html=True)
    with s5:
        if st.button("🏁 Selesai Ujian", type="primary", use_container_width=True):
            evaluate_and_finish_cat(user_info)
            st.rerun()

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    col_main, col_nav = st.columns([7.2, 2.8], gap="large")

    with col_main:
        st.markdown(f"""
        <div class="cat-question-box">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.4rem; margin-bottom:0.75rem; padding-bottom:0.55rem; border-bottom:1px solid #E2E8F0;">
                <span class="pill-tag pill-navy">SOAL NO. {idx + 1} / {len(questions)}</span>
                <span class="pill-tag pill-indigo">{q['kategori']} • {q['sub_materi']}</span>
            </div>
            <div style="font-size:1.06rem; line-height:1.7; color:#0A192F; font-weight:500;">
                {q['pertanyaan']}
            </div>
        </div>
        """, unsafe_allow_html=True)

        opsi_map = {
            "A": f"A. {q['opsi_a']}",
            "B": f"B. {q['opsi_b']}",
            "C": f"C. {q['opsi_c']}",
            "D": f"D. {q['opsi_d']}",
            "E": f"E. {q['opsi_e']}",
        }
        opsi_keys = list(opsi_map.keys())
        current_ans = st.session_state["cat_answers"].get(idx, None)
        default_radio_idx = opsi_keys.index(current_ans) if current_ans in opsi_keys else None

        chosen = st.radio(
            "Pilih Jawaban Anda:",
            options=opsi_keys,
            format_func=lambda k: opsi_map[k],
            index=default_radio_idx,
            key=f"radio_q_{idx}"
        )

        if chosen:
            st.session_state["cat_answers"][idx] = chosen

        # Tombol Aksi Resmi CAT BKN: Simpan dan Lanjutkan + Lewatkan Soal Ini
        b1, b2, b3, b4 = st.columns([2.4, 2.0, 1.5, 1.5])
        with b1:
            if st.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
                if chosen:
                    st.session_state["cat_answers"][idx] = chosen
                if idx < len(questions) - 1:
                    st.session_state["cat_current_idx"] = idx + 1
                st.rerun()
        with b2:
            if st.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
                if idx < len(questions) - 1:
                    st.session_state["cat_current_idx"] = idx + 1
                st.rerun()
        with b3:
            is_ragu = idx in st.session_state["cat_ragu"]
            ragu_label = "✅ Batal Ragu" if is_ragu else "🟨 Ragu"
            if st.button(ragu_label, use_container_width=True):
                if is_ragu:
                    st.session_state["cat_ragu"].remove(idx)
                else:
                    st.session_state["cat_ragu"].add(idx)
                st.rerun()
        with b4:
            if st.button("⬅️ Sebelumnya", disabled=(idx == 0), use_container_width=True):
                st.session_state["cat_current_idx"] = idx - 1
                st.rerun()

    with col_nav:
        st.markdown("#### 🧭 Navigasi Nomor Soal")
        st.caption(f"🟩 Dijawab: **{dijawab_cnt}** | 🟨 Ragu: **{ragu_cnt}** | 🟥 Belum: **{belum_cnt}**")

        # Grid 5 kolom nomor soal ala CAT BKN
        cols_per_row = 5
        for start_i in range(0, len(questions), cols_per_row):
            row_cols = st.columns(cols_per_row)
            for offset in range(cols_per_row):
                q_i = start_i + offset
                if q_i < len(questions):
                    if q_i in st.session_state["cat_ragu"]:
                        prefix = "🟨"
                    elif q_i in st.session_state["cat_answers"]:
                        prefix = "🟩"
                    else:
                        prefix = "🟥"
                    btn_type = "primary" if q_i == idx else "secondary"
                    if row_cols[offset].button(f"{prefix}{q_i+1}", key=f"nav_btn_{q_i}", type=btn_type, use_container_width=True):
                        st.session_state["cat_current_idx"] = q_i
                        st.rerun()


def render_post_exam_analysis(summary: dict):
    """Merender laporan hasil ujian komprehensif, grafik Plotly, rekomendasi & pembahasan."""
    st.success(f"🎉 Ujian Selesai! Status Hasil: **{summary['status_kelulusan']}**")

    jenis = summary["jenis_ujian"]
    if jenis == "SKD":
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Skor TWK", f"{summary['skor_twk']}", f"PG: {summary['pg']['TWK']}")
        c2.metric("Skor TIU", f"{summary['skor_tiu']}", f"PG: {summary['pg']['TIU']}")
        c3.metric("Skor TKP", f"{summary['skor_tkp']}", f"PG: {summary['pg']['TKP']}")
        c4.metric("Total Skor SKD", f"{summary['skor_total']} / 550", summary["status_kelulusan"])
    else:
        c1, c2 = st.columns(2)
        c1.metric("Total Skor SKB", f"{summary['skor_total']}", summary["status_kelulusan"])
        c2.metric("Durasi Pengerjaan", f"{summary['durasi_pakai'] // 60} Menit {summary['durasi_pakai'] % 60} Detik")

    # Grafik Perbandingan Capaian vs Passing Grade
    if jenis == "SKD":
        fig = go.Figure(data=[
            go.Bar(name="Skor Anda", x=["TWK", "TIU", "TKP"],
                   y=[summary["skor_twk"], summary["skor_tiu"], summary["skor_tkp"]],
                   marker_color="#4F46E5"),
            go.Bar(name="Ambang Batas (PG)", x=["TWK", "TIU", "TKP"],
                   y=[summary["pg"]["TWK"], summary["pg"]["TIU"], summary["pg"]["TKP"]],
                   marker_color="#F59E0B")
        ])
        fig.update_layout(
            title="Perbandingan Capaian Skor SKD vs Passing Grade KepmenPANRB 674/2026",
            barmode="group",
            height=340,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Rekomendasi Belajar Otomatis
    st.markdown("### 💡 Rekomendasi Strategi Belajar Personal")
    for kat, info in summary["sub_stats"].items():
        pct = (info["skor"] / max(1, info["maks"])) * 100
        status_ico = "🟢 Kuat" if pct >= 70 else ("🟡 Perlu Penguatan" if pct >= 50 else "🔴 Prioritas Belajar")
        st.info(f"**{kat}** ({status_ico} • Capaian {pct:.1f}%): {REKOMENDASI_MATERI.get(kat, '')}")

    # Pembahasan Lengkap Per Nomor
    with st.expander("📖 Buka Kunci Jawaban & Pembahasan Lengkap Semua Soal", expanded=True):
        for item in summary["review_items"]:
            st.markdown(f"**No. {item['no']} [{item['kategori']} - {item['sub_materi']}]** — Poin Diperoleh: **{item['poin']}**")
            st.write(item["pertanyaan"])
            st.caption(
                f"Jawaban Anda: **{item['jawaban_user']}** | Kunci Terbaik: **{item['kunci']}**  \n"
                f"💡 *Pembahasan:* {item['pembahasan']}"
            )
            st.divider()

    if st.button("⬅️ Kembali ke Dashboard Utama", type="primary"):
        st.session_state["cat_finished"] = False
        st.session_state["cat_result_summary"] = None
        st.rerun()
