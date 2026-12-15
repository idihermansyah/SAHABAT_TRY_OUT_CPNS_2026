# -*- coding: utf-8 -*-
"""
ui_cat_bkn.py
Antarmuka Simulasi CAT Persis Sistem Resmi BKN (KepmenPANRB No. 674 Tahun 2026)
- Pengacakan soal otomatis untuk mencegah kerja sama antar peserta.
- Matriks tombol nomor soal (Hijau = Sudah Dijawab, Merah = Belum Dijawab).
- Hitung mundur waktu realtime & auto-submit saat waktu habis.
- Setelah selesai ujian: Analisis Diagnostik Mendalam, Akurat, Profesional & Rekomendasi Belajar.
"""

import time
from datetime import datetime
import streamlit as st
import plotly.express as px

from database import get_connection, get_master_items, init_db
from cat_engine import draw_randomized_exam, evaluate_cat_exam


def start_cat_session(
    title: str,
    jenis_ujian: str,
    jumlah_soal: int,
    durasi_menit: int,
    difficulty_filter: str,
    formasi_label: str = "Umum",
):
    """Memulai sesi ujian CAT BKN baru dengan pengacakan soal penuh."""
    questions = draw_randomized_exam(jenis_ujian, jumlah_soal, difficulty_filter)
    st.session_state.cat_questions = questions
    st.session_state.cat_answers = {}
    st.session_state.cat_current_idx = 0
    st.session_state.cat_duration_sec = durasi_menit * 60
    st.session_state.cat_start_ts = time.time()
    st.session_state.cat_exam_title = title
    st.session_state.cat_exam_type = jenis_ujian
    st.session_state.cat_formasi_selected = formasi_label
    st.session_state.cat_result = None
    st.session_state.cat_active = True


def _finalize_exam():
    """Menghitung skor akhir dan menyimpan riwayat hasil ke database SQLite."""
    questions = st.session_state.get("cat_questions", [])
    answers = st.session_state.get("cat_answers", {})
    jenis = st.session_state.get("cat_exam_type", "SKD")
    title = st.session_state.get("cat_exam_title", "Simulasi CAT BKN")
    formasi = st.session_state.get("cat_formasi_selected", "Umum")
    elapsed = int(time.time() - st.session_state.get("cat_start_ts", time.time()))

    res = evaluate_cat_exam(questions, answers, jenis, formasi)
    st.session_state.cat_result = res
    st.session_state.cat_active = False

    user = st.session_state.get("current_user")
    email_u = user["email"] if user else "peserta_umum@sahabatcpns.id"
    nama_u  = user["nama_lengkap"] if user else "Peserta Simulasi Dashboard"

    conn = get_connection()
    conn.execute("""
    INSERT INTO riwayat_ujian
    (user_email, nama_peserta, nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb, skor_total, status_kelulusan, durasi_pakai_detik, detail_analisis, waktu_selesai)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email_u, nama_u, title, jenis,
        res["skor_twk"], res["skor_tiu"], res["skor_tkp"], res["skor_skb"],
        res["skor_total"], res["status_kelulusan"], elapsed,
        " | ".join(res["rekomendasi"]),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))
    conn.commit()
    conn.close()


def render_cat_bkn_interface():
    init_db()
    user = st.session_state.get("current_user")

    # Default saat dibuka dari Dashboard Utama: 1 Try Out 10 Soal SKD (10 Menit)
    if not st.session_state.get("cat_questions") and st.session_state.get("cat_result") is None:
        default_formasi = user.get("jenis_formasi", "Umum") if user else "Umum"
        start_cat_session(
            title="Simulasi Kilat Dashboard — 1 Try Out SKD (10 Soal • 10 Menit)",
            jenis_ujian="SKD",
            jumlah_soal=10,
            durasi_menit=10,
            difficulty_filter="SEMUA",
            formasi_label=default_formasi
        )

    # Panel Pemilihan / Penggantian Paket Simulasi (Terintegrasi Data Induk Admin)
    with st.expander("🎛️ Pilih / Ganti Paket Simulasi CAT BKN, Mode Waktu & Formasi (Acak Random)", expanded=False):
        df_waktu = get_master_items("MODE_WAKTU_CAT")
        df_formasi = get_master_items("JENIS_FORMASI")
        waktu_labels = (
            df_waktu["label_item"].tolist()
            if not df_waktu.empty
            else ["Reguler (100 Menit SKD / 90 Menit SKB)", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)"]
        )
        formasi_labels = (
            df_formasi["label_item"].tolist()
            if not df_formasi.empty
            else ["Formasi Umum (PG: TWK 65, TIU 80, TKP 166)"]
        )

        default_waktu_idx = 0
        default_formasi_idx = 0
        if user:
            for idx, w in enumerate(waktu_labels):
                if user.get("mode_waktu_cat", "") in w or w in user.get("mode_waktu_cat", ""):
                    default_waktu_idx = idx
                    break
            for idx, f in enumerate(formasi_labels):
                if user.get("jenis_formasi", "") in f or f in user.get("jenis_formasi", ""):
                    default_formasi_idx = idx
                    break

        paket_list = [
            "1 Try Out Kilat SKD (10 Soal • 10 Menit • Acak Random)",
            "Member Premium SKD — Intermediate (110 Soal • 100 Menit)",
            "Member Premium SKB — Intermediate (100 Soal • 90 Menit)",
            "Member Premium SKB Dominan Hitungan — Intermediate (80 Soal • 90 Menit)",
            "Member Gold VIP — SKD HOTS & FR (110 Soal • 100 Menit)",
            "Member Gold VIP — SKB HOTS & FR (100 Soal • 90 Menit)"
        ]
        sc1, sc2, sc3 = st.columns([2, 1.5, 1.5])
        paket_sim_opt = sc1.selectbox("Pilih Paket Try Out:", paket_list)
        mode_waktu_opt = sc2.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", waktu_labels, index=default_waktu_idx)
        formasi_opt = sc3.selectbox("Jenis Penetapan Formasi:", formasi_labels, index=default_formasi_idx)

        if st.button("🚀 Mulai / Terapkan Paket Simulasi CAT BKN", type="primary"):
            is_disab = "Disabilitas" in mode_waktu_opt or "130" in mode_waktu_opt or "120" in mode_waktu_opt
            if "10 Soal" in paket_sim_opt:
                j_ujian = "SKD"
                n_soal = 10
                dur_m = 10
                diff_f = "SEMUA"
            elif "SKB" in paket_sim_opt:
                j_ujian = "SKB"
                n_soal = 80 if "80 Soal" in paket_sim_opt else 100
                dur_m = 120 if is_disab else 90
                diff_f = "HOTS & FR (Tinggi / Field Report)" if "HOTS" in paket_sim_opt else "Intermediate (Menengah)"
            else:
                j_ujian = "SKD"
                n_soal = 110
                dur_m = 130 if is_disab else 100
                diff_f = "HOTS & FR (Tinggi / Field Report)" if "HOTS" in paket_sim_opt else (
                    "Intermediate (Menengah)" if "Intermediate" in paket_sim_opt else "Basic / Standard (Dasar)"
                )

            start_cat_session(paket_sim_opt, j_ujian, n_soal, dur_m, diff_f, formasi_opt)
            st.rerun()

    # ==========================================================================
    # TAMPILAN HASIL & ANALISIS DIAGNOSTIK MENDALAM SETELAH SELESAI UJIAN
    # ==========================================================================
    if st.session_state.get("cat_result") is not None:
        res = st.session_state.cat_result
        jenis = st.session_state.get("cat_exam_type", "SKD")
        title = st.session_state.get("cat_exam_title", "Simulasi CAT BKN")

        st.markdown(f"""
        <div class="hero-navy">
            <span class="badge-gold">LAPORAN HASIL & DIAGNOSTIK KOMPETENSI CAT BKN</span>
            <h1>{title}</h1>
            <p>Status Evaluasi: <strong>{res['status_kelulusan']}</strong></p>
        </div>
        """, unsafe_allow_html=True)

        if jenis == "SKD":
            pg = res["pg_applied"]
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Skor TWK", f"{res['skor_twk']}", f"Ambang Batas: {pg['TWK']}")
            m2.metric("Skor TIU", f"{res['skor_tiu']}", f"Ambang Batas: {pg['TIU']}")
            m3.metric("Skor TKP", f"{res['skor_tkp']}", f"Ambang Batas: {pg['TKP']}")
            m4.metric("Total Skor Kumulatif", f"{res['skor_total']}", "Maks: 550")
        else:
            m1, m2 = st.columns(2)
            m1.metric("Skor Mentah SKB", f"{res['skor_skb']}")
            m2.metric("Skor Akhir SKB (Termasuk Afirmasi jika ada)", f"{res['skor_total']}")

        st.subheader("📊 Analisis Mendalam Penguasaan per Sub-Materi (KepmenPANRB 674/2026)")
        df_sub = res["analisis_sub_df"]
        if not df_sub.empty:
            fig = px.bar(
                df_sub,
                x="Penguasaan (%)",
                y="Sub-Materi (KepmenPANRB 674/2026)",
                color="Kategori",
                orientation="h",
                range_x=[0, 100],
                color_discrete_map={"TWK": "#0D9488", "TIU": "#4F46E5", "TKP": "#F59E0B", "SKB": "#0A192F"},
                title="Peta Akurasi & Penguasaan Sub-Materi Ujian (%)"
            )
            fig.update_layout(height=360, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df_sub, use_container_width=True, hide_index=True)

        st.subheader("🎯 Rekomendasi Pengetahuan yang Perlu Ditingkatkan")
        st.info("\n\n".join(res["rekomendasi"]))

        with st.expander("📖 Buka Kunci Jawaban & Pembahasan Lengkap Seluruh Soal"):
            st.dataframe(res["detail_df"], use_container_width=True, hide_index=True)
            csv_hasil = res["detail_df"].to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Unduh Laporan Pembahasan Ujian (.CSV)",
                data=csv_hasil,
                file_name=f"hasil_cat_bkn_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                mime="text/csv"
            )

        if st.button("🔄 Ulangi Simulasi dengan Paket Soal Acak Baru", type="primary"):
            st.session_state.cat_result = None
            st.session_state.cat_questions = []
            st.rerun()
        return

    # ==========================================================================
    # LAYAR UJIAN AKTIF PERSIS SISTEM CAT BKN
    # ==========================================================================
    questions = st.session_state.get("cat_questions", [])
    if not questions:
        st.warning("Bank soal belum tersedia untuk paket ini.")
        return

    total_q = len(questions)
    idx = st.session_state.get("cat_current_idx", 0)
    idx = max(0, min(idx, total_q - 1))
    st.session_state.cat_current_idx = idx
    q = questions[idx]

    answers = st.session_state.get("cat_answers", {})
    answered_count = len([k for k, v in answers.items() if v])
    unanswered_count = total_q - answered_count

    elapsed = int(time.time() - st.session_state.get("cat_start_ts", time.time()))
    remaining = max(0, st.session_state.get("cat_duration_sec", 600) - elapsed)
    if remaining == 0:
        _finalize_exam()
        st.rerun()

    hh = remaining // 3600
    mm = (remaining % 3600) // 60
    ss = remaining % 60
    timer_str = f"{hh:02d}:{mm:02d}:{ss:02d}"

    nama_peserta = user["nama_lengkap"] if user else "PESERTA SIMULASI UMUM"
    st.markdown(f"""
    <div class="bkn-header">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
            <div>
                <span style="background:#F59E0B; color:#0A192F; padding:2px 8px; border-radius:4px; font-weight:800; font-size:11px;">CAT BKN • KEPMENPANRB 674/2026</span>
                <h3 style="color:#FFFFFF; margin:4px 0 0 0; font-size:1.1rem;">{st.session_state.get('cat_exam_title')}</h3>
            </div>
            <div style="text-align:right; font-size:12px;">
                <div>Peserta: <strong>{nama_peserta}</strong></div>
                <div>Formasi: <strong>{st.session_state.get('cat_formasi_selected', 'Umum')}</strong></div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Bar Statistik CAT BKN
    s1, s2, s3, s4, s5 = st.columns([1, 1, 1, 1.2, 1])
    s1.metric("Jumlah Soal", f"{total_q}")
    s2.metric("Sudah Dijawab", f"{answered_count}")
    s3.metric("Belum Dijawab", f"{unanswered_count}")
    s4.metric("Sisa Waktu", timer_str)
    with s5:
        if st.button("✅ Selesai Ujian", type="primary", use_container_width=True):
            _finalize_exam()
            st.rerun()

    col_kiri, col_kanan = st.columns([2.2, 1])

    # Kolom Kiri: Lembar Soal & Pilihan Jawaban
    with col_kiri:
        st.markdown(f"""
        <div class="bkn-question-box">
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:6px; border-bottom:1px solid #E2E8F0; padding-bottom:8px; margin-bottom:12px;">
                <span>
                    <strong style="background:#0A192F; color:#fff; padding:3px 10px; border-radius:6px; font-size:12px;">Soal No. {q['nomor_tampil']}</strong>
                    <span class="badge-indigo" style="margin-left:6px;">{q['kategori']} — {q['sub_materi']}</span>
                </span>
                <span class="badge-gold">{q['difficulty_level']}</span>
            </div>
            <p style="font-size:15px; line-height:1.65; color:#0F172A; margin-bottom:0;">{q['pertanyaan']}</p>
        </div>
        """, unsafe_allow_html=True)

        opsi_dict = {
            "A": f"A. {q['opsi_a']}",
            "B": f"B. {q['opsi_b']}",
            "C": f"C. {q['opsi_c']}",
            "D": f"D. {q['opsi_d']}",
            "E": f"E. {q['opsi_e']}",
        }
        cur_ans = answers.get(q["nomor_tampil"], None)
        keys_list = list(opsi_dict.keys())
        default_radio_idx = keys_list.index(cur_ans) if cur_ans in keys_list else None

        chosen = st.radio(
            "Pilih Jawaban Anda:",
            options=keys_list,
            format_func=lambda k: opsi_dict[k],
            index=default_radio_idx,
            key=f"radio_bkn_{q['nomor_tampil']}_{q['kode_soal']}"
        )

        nav1, nav2, nav3 = st.columns(3)
        if nav1.button("⬅️ Sebelumnya", use_container_width=True, disabled=(idx == 0)):
            st.session_state.cat_current_idx = idx - 1
            st.rerun()

        if nav2.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
            if chosen:
                st.session_state.cat_answers[q["nomor_tampil"]] = chosen
                if idx + 1 < total_q:
                    st.session_state.cat_current_idx = idx + 1
                st.rerun()
            else:
                st.warning("Silakan pilih salah satu opsi jawaban (A–E) terlebih dahulu.")

        if nav3.button("Lewatkan Soal Ini ➡️", use_container_width=True, disabled=(idx >= total_q - 1)):
            st.session_state.cat_current_idx = idx + 1
            st.rerun()

    # Kolom Kanan: Matriks Nomor Soal CAT BKN (Hijau = Dijawab, Merah = Belum)
    with col_kanan:
        st.markdown("**Navigasi Nomor Soal CAT BKN**")
        st.caption("🟩 Hijau = Sudah Dijawab • 🟥 Merah = Belum Dijawab")
        cols_per_row = 5
        for row_start in range(0, total_q, cols_per_row):
            row_cols = st.columns(cols_per_row)
            for c_i in range(cols_per_row):
                q_idx = row_start + c_i
                if q_idx < total_q:
                    no_soal = q_idx + 1
                    is_done = bool(answers.get(no_soal))
                    marker = "🟩" if is_done else "🟥"
                    label_btn = f"{marker}{no_soal}"
                    if row_cols[c_i].button(label_btn, key=f"nav_box_{no_soal}", use_container_width=True):
                        st.session_state.cat_current_idx = q_idx
                        st.rerun()
