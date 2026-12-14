# ==============================================================================
# ANTARMUKA SIMULASI CAT SISTEM BKN (ACAK RANDOM + ANALISIS MENDALAM)
# ==============================================================================
import time
import pandas as pd
import plotly.express as px
import streamlit as st
from cat_engine import draw_randomized_exam, evaluate_cat_submission
from database import get_master_items


def render_cat_bkn_interface(current_user: dict):
    st.markdown(
        """
        <div class="bkn-cat-header">
            <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
                <div>
                    <span style="background:#F59E0B;color:#0A192F;padding:3px 10px;border-radius:6px;font-size:11px;font-weight:800;">
                        COMPUTER ASSISTED TEST (CAT) — STANDAR BKN 2026
                    </span>
                    <h3 style="margin:6px 0 0 0;color:#FFFFFF;">Simulasi Ujian CAT BKN (Soal Teracak Random Anti-Kerjasama)</h3>
                </div>
                <div style="text-align:right;font-size:12px;color:#E2E8F0;">
                    Dasar Hukum: <strong>KepmenPANRB Nomor 674 Tahun 2026</strong>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Inisialisasi state ujian
    if "cat_active" not in st.session_state:
        st.session_state.cat_active = False
    if "cat_questions" not in st.session_state:
        st.session_state.cat_questions = []
    if "cat_answers" not in st.session_state:
        st.session_state.cat_answers = {}
    if "cat_current_idx" not in st.session_state:
        st.session_state.cat_current_idx = 0
    if "cat_start_ts" not in st.session_state:
        st.session_state.cat_start_ts = 0.0
    if "cat_duration_sec" not in st.session_state:
        st.session_state.cat_duration_sec = 600
    if "cat_result" not in st.session_state:
        st.session_state.cat_result = None
    if "cat_exam_title" not in st.session_state:
        st.session_state.cat_exam_title = "Simulasi Kilat CAT SKD (1 Try Out • 10 Soal)"
    if "cat_exam_type" not in st.session_state:
        st.session_state.cat_exam_type = "SKD"

    # Otomatis muat 1 Try Out 10 Soal SKD saat dibuka dari Dashboard Utama
    if not st.session_state.cat_active and st.session_state.cat_result is None and not st.session_state.cat_questions:
        preset = st.session_state.pop("preset_cat_config", None)
        if preset:
            q_list = draw_randomized_exam(
                jenis_ujian=preset["jenis_ujian"],
                total_soal=preset["total_soal"],
                difficulty_filter=preset["difficulty"],
            )
            st.session_state.cat_questions = q_list
            st.session_state.cat_answers = {}
            st.session_state.cat_current_idx = 0
            st.session_state.cat_duration_sec = preset["durasi_menit"] * 60
            st.session_state.cat_start_ts = time.time()
            st.session_state.cat_exam_title = preset["judul"]
            st.session_state.cat_exam_type = preset["jenis_ujian"]
            st.session_state.cat_active = True
        else:
            # Default Dashboard Utama: 1 Try Out 10 Soal SKD (10 Menit)
            q_list = draw_randomized_exam(jenis_ujian="SKD", total_soal=10, difficulty_filter="SEMUA")
            st.session_state.cat_questions = q_list
            st.session_state.cat_answers = {}
            st.session_state.cat_current_idx = 0
            st.session_state.cat_duration_sec = 10 * 60
            st.session_state.cat_start_ts = time.time()
            st.session_state.cat_exam_title = "1 Try Out Simulasi Kilat SKD (10 Soal • 10 Menit)"
            st.session_state.cat_exam_type = "SKD"
            st.session_state.cat_active = True

    # Pilihan konfigurasi paket simulasi di bagian atas
    formasi_items = get_master_items("JENIS_FORMASI")
    formasi_labels = [x["label_item"] for x in formasi_items] or ["Formasi Umum (PG: TWK 65, TIU 80, TKP 166)"]
    waktu_items = get_master_items("MODE_WAKTU_CAT")
    waktu_labels = [x["label_item"] for x in waktu_items] or ["Reguler (100 Menit SKD / 90 Menit SKB)"]

    with st.expander("🎛️ Ganti Paket Simulasi CAT BKN (10 Soal Kilat / 110 Soal SKD / 100 Soal SKB)", expanded=False):
        sc1, sc2, sc3 = st.columns(3)
        paket_sim_opt = sc1.selectbox(
            "Pilih Mode Paket Ujian:",
            [
                "Dashboard Utama: 1 Try Out 10 Soal SKD (10 Menit)",
                "SKD Lengkap Resmi BKN: 110 Soal (Basic / Standard)",
                "SKD Lengkap Resmi BKN: 110 Soal (Intermediate)",
                "SKD Lengkap Resmi BKN: 110 Soal (HOTS & FR)",
                "SKB Lengkap Resmi BKN: 100 Soal Non-Hitungan (Intermediate)",
                "SKB Lengkap Resmi BKN: 100 Soal Non-Hitungan (HOTS & FR)",
                "SKB Lengkap Resmi BKN: 80 Soal Dominan Hitungan",
            ],
        )
        mode_waktu_opt = sc2.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", waktu_labels)
        formasi_opt = sc3.selectbox("Jenis Penetapan Formasi:", formasi_labels)

        if st.button("🔄 Mulai Sesi Ujian Baru (Acak Ulang Soal)", type="primary"):
            is_disab = "Disabilitas" in mode_waktu_opt
            if "10 Soal" in paket_sim_opt:
                j_ujian, n_soal, dur_m, diff_f = "SKD", 10, 10, "SEMUA"
            elif "SKB" in paket_sim_opt:
                j_ujian = "SKB"
                n_soal = 80 if "80 Soal" in paket_sim_opt else 100
                dur_m = 120 if is_disab else 90
                diff_f = "HOTS & FR (Tinggi / Field Report)" if "HOTS" in paket_sim_opt else (
                    "Intermediate (Menengah)" if "Intermediate" in paket_sim_opt else "SEMUA"
                )
            else:
                j_ujian = "SKD"
                n_soal = 110
                dur_m = 130 if is_disab else 100
                diff_f = "HOTS & FR (Tinggi / Field Report)" if "HOTS" in paket_sim_opt else (
                    "Intermediate (Menengah)" if "Intermediate" in paket_sim_opt else "Basic / Standard (Dasar)"
                )

            st.session_state.cat_questions = draw_randomized_exam(j_ujian, n_soal, diff_f)
            st.session_state.cat_answers = {}
            st.session_state.cat_current_idx = 0
            st.session_state.cat_duration_sec = dur_m * 60
            st.session_state.cat_start_ts = time.time()
            st.session_state.cat_exam_title = paket_sim_opt
            st.session_state.cat_exam_type = j_ujian
            st.session_state.cat_formasi_selected = formasi_opt
            st.session_state.cat_result = None
            st.session_state.cat_active = True
            st.rerun()

    # ==========================================================================
    # TAMPILAN HASIL & ANALISIS DIAGNOSTIK MENDALAM SETELAH SELESAI UJIAN
    # ==========================================================================
    if st.session_state.cat_result is not None:
        res = st.session_state.cat_result
        st.success(f"🏁 Ujian Selesai! Status Kelulusan: **{res['status_kelulusan']}**")

        if res["jenis_ujian"] == "SKD":
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Skor TWK", f"{res['skor_twk']}", f"Ambang Batas: {res['pg_twk']}")
            m2.metric("Skor TIU", f"{res['skor_tiu']}", f"Ambang Batas: {res['pg_tiu']}")
            m3.metric("Skor TKP", f"{res['skor_tkp']}", f"Ambang Batas: {res['pg_tkp']}")
            m4.metric("Total Kumulatif SKD", f"{res['skor_total']}", f"Dari {res['total_soal'] * 5} Maks")
        else:
            m1, m2 = st.columns(2)
            m1.metric("Skor Akhir SKB", f"{res['skor_total']}", f"Dari {res['total_soal'] * 5} Maks")
            m2.metric("Status Kompetensi", res["status_kelulusan"])

        st.divider()
        st.subheader("📊 Analisis Diagnostik Mendalam Per Sub-Materi")
        stat_rows = []
        for mat, info in res["submateri_stats"].items():
            akr = round((info["skor_didapat"] / max(1, info["skor_maks"])) * 100, 1)
            stat_rows.append({
                "Subtes": info["subtes"],
                "Sub-Materi Kisi-Kisi 2026": mat,
                "Jumlah Soal": info["jumlah"],
                "Skor Didapat": info["skor_didapat"],
                "Skor Maksimal": info["skor_maks"],
                "Akurasi (%)": akr,
            })
        df_stat = pd.DataFrame(stat_rows)
        if not df_stat.empty:
            fig = px.bar(
                df_stat,
                x="Akurasi (%)",
                y="Sub-Materi Kisi-Kisi 2026",
                color="Subtes",
                orientation="h",
                color_discrete_map={"TWK": "#0D9488", "TIU": "#4F46E5", "TKP": "#F59E0B", "SKB_UMUM": "#0A192F"},
                title="Peta Penguasaan Kompetensi Berdasarkan Kisi-Kisi KepmenPANRB 674/2026",
            )
            fig.update_layout(height=360, xaxis_range=[0, 100])
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df_stat, use_container_width=True, hide_index=True)

        st.subheader("🎯 Rekomendasi Materi yang Perlu Ditingkatkan")
        if res["rekomendasi"]:
            for rec in res["rekomendasi"]:
                st.warning(
                    f"**[{rec['prioritas']}] {rec['subtes']} — {rec['sub_materi']} (Akurasi: {rec['akurasi_persen']}%)**

"
                    f"{rec['saran']}"
                )
        else:
            st.success("🌟 Luar biasa! Seluruh sub-materi mencapai tingkat penguasaan ≥ 75%. Pertahankan konsistensi Anda!")

        with st.expander("📖 Buka Kunci Jawaban & Pembahasan Lengkap Seluruh Soal"):
            for item in res["detail_pembahasan"]:
                badge = "✅" if item["poin"] == 5 else ("🟡" if item["poin"] > 0 else "❌")
                st.markdown(
                    f"**{badge} Soal No. {item['no']} [{item['subtes']} • {item['sub_materi']} • {item['difficulty']}]**

"
                    f"{item['pertanyaan']}

"
                    f"- Jawaban Anda: **{item['jawaban_user']}** | Kunci Terbaik: **{item['kunci']}** | Poin Diperoleh: **{item['poin']}**
"
                    f"- *Pembahasan:* {item['pembahasan']}"
                )
                st.divider()

        if st.button("🔄 Ulangi Simulasi CAT BKN (Acak Soal Baru)", type="primary"):
            st.session_state.cat_result = None
            st.session_state.cat_questions = []
            st.session_state.cat_active = False
            st.rerun()
        return

    # ==========================================================================
    # LEMBAR KERJA UJIAN CAT BKN AKTIF
    # ==========================================================================
    questions = st.session_state.cat_questions
    if not questions:
        st.warning("Bank soal belum tersedia.")
        return

    total_q = len(questions)
    idx = max(0, min(st.session_state.cat_current_idx, total_q - 1))
    q_now = questions[idx]
    no_soal = q_now["no_urut"]

    elapsed = int(time.time() - st.session_state.cat_start_ts)
    rem_sec = max(0, st.session_state.cat_duration_sec - elapsed)
    mins, secs = divmod(rem_sec, 60)
    hrs, mins = divmod(mins, 60)

    answered_count = len(st.session_state.cat_answers)
    unanswered_count = total_q - answered_count

    # Sub-header statistik khas layar CAT BKN
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Paket Aktif", f"{total_q} Soal")
    s2.metric("Sudah Dijawab", f"{answered_count}")
    s3.metric("Belum Dijawab", f"{unanswered_count}")
    s4.metric("Subtes Soal", q_now["kategori_subtes"])
    s5.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    col_left, col_right = st.columns([2.2, 1])

    with col_left:
        st.markdown(
            f"""
            <div class="bkn-question-box">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:6px;">
                    <span style="background:#0A192F;color:#FFFFFF;padding:4px 12px;border-radius:6px;font-weight:700;font-size:12px;">
                        Soal No. {no_soal} dari {total_q}
                    </span>
                    <span style="background:#EEF2FF;color:#4F46E5;padding:4px 10px;border-radius:6px;font-weight:700;font-size:11px;">
                        {q_now['kategori_subtes']} • {q_now['sub_materi']} • {q_now['difficulty_level']}
                    </span>
                </div>
                <div>{q_now['pertanyaan']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        opsi_map = {
            "A": f"A. {q_now['opsi_a']}",
            "B": f"B. {q_now['opsi_b']}",
            "C": f"C. {q_now['opsi_c']}",
            "D": f"D. {q_now['opsi_d']}",
            "E": f"E. {q_now['opsi_e']}",
        }
        letters = ["A", "B", "C", "D", "E"]
        saved_letter = st.session_state.cat_answers.get(no_soal, None)
        default_radio_idx = letters.index(saved_letter) if saved_letter in letters else None

        chosen_label = st.radio(
            "Pilih Jawaban Anda:",
            options=list(opsi_map.values()),
            index=default_radio_idx,
            key=f"radio_cat_q_{no_soal}",
        )

        nav1, nav2, nav3, nav4 = st.columns(4)
        if nav1.button("⬅️ Sebelumnya", use_container_width=True, disabled=(idx == 0)):
            st.session_state.cat_current_idx = idx - 1
            st.rerun()

        if nav2.button("💾 Simpan & Lanjutkan", type="primary", use_container_width=True):
            if chosen_label:
                chosen_letter = chosen_label.split(".")[0].strip()
                st.session_state.cat_answers[no_soal] = chosen_letter
                if idx < total_q - 1:
                    st.session_state.cat_current_idx = idx + 1
                st.rerun()
            else:
                st.warning("Pilih salah satu opsi jawaban terlebih dahulu.")

        if nav3.button("⏭️ Lewatkan Soal", use_container_width=True, disabled=(idx >= total_q - 1)):
            st.session_state.cat_current_idx = idx + 1
            st.rerun()

        if nav4.button("🏁 Selesai Ujian", use_container_width=True):
            formasi_aktif = st.session_state.get(
                "cat_formasi_selected",
                current_user.get("jenis_formasi", "Umum") if current_user else "Umum",
            )
            res = evaluate_cat_submission(
                questions=questions,
                answers=st.session_state.cat_answers,
                jenis_ujian=st.session_state.cat_exam_type,
                jenis_formasi=formasi_aktif,
                user_email=current_user["email"] if current_user else "tamu@sahabatcpns.id",
                nama_peserta=current_user["nama_lengkap"] if current_user else "Peserta Simulasi",
                judul_simulasi=st.session_state.cat_exam_title,
            )
            st.session_state.cat_result = res
            st.session_state.cat_active = False
            st.rerun()

    with col_right:
        st.markdown("#### 🔢 Navigasi Nomor CAT BKN")
        st.caption("🟢 Hijau = Sudah Dijawab | 🔴 Merah = Belum Dijawab")

        cols_per_row = 5
        for row_start in range(0, total_q, cols_per_row):
            btn_cols = st.columns(cols_per_row)
            for offset in range(cols_per_row):
                q_idx = row_start + offset
                if q_idx < total_q:
                    q_num = questions[q_idx]["no_urut"]
                    is_done = q_num in st.session_state.cat_answers
                    label_btn = f"🟢 {q_num}" if is_done else f"🔴 {q_num}"
                    if btn_cols[offset].button(label_btn, key=f"nav_box_{q_num}", use_container_width=True):
                        st.session_state.cat_current_idx = q_idx
                        st.rerun()
