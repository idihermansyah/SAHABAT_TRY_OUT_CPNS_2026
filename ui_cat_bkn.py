"""
MODUL SIMULASI CAT SISTEM RESMI BKN (ui_cat_bkn.py)
- Dashboard Utama menampilkan default 1 Try Out 10 Soal SKD (10 Menit)
- Soal & Posisi Opsi A-E Diacak Random Anti-Kerja Sama
- Indikator Hijau (Dijawab) & Merah (Belum Dijawab)
- Analisis Diagnostik Mendalam & Rekomendasi Peningkatan Pengetahuan
"""
import json
import time
import pandas as pd
import plotly.express as px
import streamlit as st
from database import (
    get_master_options,
    get_randomized_exam_questions,
    save_cat_draft_db,
    simpan_riwayat_ujian,
)
from cat_engine import hitung_hasil_skd, hitung_hasil_skb


def render_cat_bkn_workspace(active_user: dict | None):
    peserta_nama = active_user["nama_lengkap"].upper() if active_user else "PESERTA UJI COBA TAMU"
    peserta_nik = active_user["nik"] if active_user else "GUEST-TRIAL"

    st.markdown(f"""
    <div class="bkn-header">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div style="display:flex; align-items:center; gap:12px;">
                <div style="width:44px; height:44px; border-radius:10px; background:#FFFFFF; color:#082F49; display:flex; flex-direction:column; align-items:center; justify-content:center; font-weight:800; border:2px solid #FBBF24;">
                    <span style="font-size:9px; color:#D97706; line-height:1;">CAT</span>
                    <span style="font-size:13px; line-height:1.1;">BKN</span>
                </div>
                <div>
                    <span style="background:#FBBF24; color:#082F49; padding:2px 8px; border-radius:4px; font-weight:800; font-size:10px;">
                        COMPUTER ASSISTED TEST (CAT) — STANDAR BKN TA 2026
                    </span>
                    <h3 style="margin:4px 0 2px 0; font-size:1.15rem;">Simulasi Ujian CAT Anti-Kerja Sama (Soal & Opsi Diacak Otomatis)</h3>
                    <span style="font-size:12px; color:#BAE6FD;">Peserta Aktif: <b>{peserta_nama}</b> (ID: {peserta_nik})</span>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    MODES_CAT_LIST = [
        "Simulasi Kilat (10 Soal • 10 Menit)",
        "SKD (110 Soal • 100 Menit)",
        "SKB (100 Soal • 90 Menit)",
        "SKB Hitungan (80 Soal • 90 Menit)",
    ]
    LEVELS_CAT_LIST = ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"]

    # Dashboard Utama (pengunjung/tamu) otomatis menampilkan 1 Try Out 10 Soal SKD (10 Menit)
    default_mode_utama = "Simulasi Kilat (10 Soal • 10 Menit)" if active_user is None else "SKD (110 Soal • 100 Menit)"
    preset_mode = st.session_state.get("preset_cat_mode", default_mode_utama)
    preset_lvl = st.session_state.get("preset_cat_level", "Semua")

    c_top0, c_top_lvl, c_top1, c_top2, c_top3 = st.columns([1.25, 1.05, 1.25, 0.95, 1.05])
    if active_user is None:
        skema_ujian_cat = c_top0.selectbox(
            "Skema & Durasi CAT (Dashboard Utama):",
            ["Simulasi Kilat (10 Soal • 10 Menit)"],
            index=0,
        )
    else:
        skema_ujian_cat = c_top0.selectbox(
            "Skema & Durasi CAT:",
            MODES_CAT_LIST,
            index=MODES_CAT_LIST.index(preset_mode) if preset_mode in MODES_CAT_LIST else 0,
        )

    level_ujian_cat = c_top_lvl.selectbox(
        "Tingkat Soal:",
        LEVELS_CAT_LIST,
        index=LEVELS_CAT_LIST.index(preset_lvl) if preset_lvl in LEVELS_CAT_LIST else 0,
    )

    default_dis_idx = 1 if (active_user and "130" in active_user.get("mode_disabilitas", "")) else 0
    opsi_waktu_cat_sys = get_master_options(
        "MODE_WAKTU_CAT",
        ["Reguler (100m SKD / 90m SKB)", "Disabilitas Netra (130m SKD / 120m SKB)"],
    )
    if default_dis_idx >= len(opsi_waktu_cat_sys):
        default_dis_idx = 0
    mode_waktu = c_top1.selectbox(
        "Mode Peserta (Diktum F.2 & G.3):",
        opsi_waktu_cat_sys,
        index=default_dis_idx,
    )

    if "Simulasi Kilat" in skema_ujian_cat:
        jenis_paket_cat = "SKD_MINI_10"
        limit_butir = 10
        durasi_detik = 10 * 60
    elif "SKB Hitungan" in skema_ujian_cat:
        jenis_paket_cat = "SKB"
        limit_butir = 80
        durasi_detik = (120 if "Disabilitas" in mode_waktu else 90) * 60
    elif "SKB" in skema_ujian_cat:
        jenis_paket_cat = "SKB"
        limit_butir = 100
        durasi_detik = (120 if "Disabilitas" in mode_waktu else 90) * 60
    else:
        jenis_paket_cat = "SKD"
        limit_butir = 110
        durasi_detik = (130 if "Disabilitas" in mode_waktu else 100) * 60

    session_key_sig = f"{skema_ujian_cat}::{level_ujian_cat}"
    if ("cat_session_seed" not in st.session_state) or (st.session_state.get("cat_mode_active") != session_key_sig):
        st.session_state.cat_mode_active = session_key_sig
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(
            jenis_paket_cat,
            st.session_state.cat_session_seed,
            limit_soal=limit_butir,
            target_difficulty=level_ujian_cat,
        )
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)

    if c_top2.button("🔀 Acak Ulang Soal", use_container_width=True):
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(
            jenis_paket_cat,
            st.session_state.cat_session_seed,
            limit_soal=limit_butir,
            target_difficulty=level_ujian_cat,
        )
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)
        st.rerun()

    if c_top3.button("🏁 Selesai Ujian & Simpan", type="primary", use_container_width=True):
        st.session_state.cat_finished = True

    questions = st.session_state.cat_questions
    total_q = len(questions)
    answered_q = len(st.session_state.cat_answers)
    unanswered_q = total_q - answered_q

    elapsed = int(time.time() - st.session_state.cat_start_time)
    rem = max(0, durasi_detik - elapsed)
    mins, secs = divmod(rem, 60)
    hrs, mins = divmod(mins, 60)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Jumlah Soal Aktif", f"{total_q} Butir", f"Target Paket: {limit_butir} Soal")
    s2.metric("Sudah Dijawab (Hijau)", f"{answered_q} Soal")
    s3.metric("Belum Dijawab (Merah)", f"{unanswered_q} Soal")
    s4.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    if st.session_state.cat_finished:
        q_times = st.session_state.get("cat_question_times", {})
        if jenis_paket_cat in ("SKD", "SKD_MINI_10"):
            res = hitung_hasil_skd(questions, st.session_state.cat_answers, q_times)
            save_twk = res["proj_twk"] if res["is_sample_mode"] else res["twk"]
            save_tiu = res["proj_tiu"] if res["is_sample_mode"] else res["tiu"]
            save_tkp = res["proj_tkp"] if res["is_sample_mode"] else res["tkp"]

            if "saved_cat_session_id" not in st.session_state:
                if active_user:
                    st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                        active_user["nik"],
                        skema_ujian_cat,
                        twk=save_twk,
                        tiu=save_tiu,
                        tkp=save_tkp,
                        status_pg=res["status_pg"],
                        rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                        detail_jawaban=res["detail_jawaban"],
                    )
                else:
                    st.session_state.saved_cat_session_id = "TRIAL-TAMU"
            sid = st.session_state.saved_cat_session_id
            if active_user:
                st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")
            else:
                st.info(f"ℹ️ **{skema_ujian_cat.upper()} SELESAI (Mode Uji Coba Tamu • {res['status_pg']})!** Login/Daftar akun agar riwayat hasil ujian tersimpan permanen.")

            if res["is_sample_mode"]:
                st.info(f"ℹ️ **Mode Kalibrasi ({total_q} Butir Soal):** Menampilkan skor mentah sekaligus proyeksi skala penuh 110 soal (550 poin) sesuai KepmenPANRB 674/2026.")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Skor Proyeksi SKD (110 Soal)", f"{res['proj_total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{save_twk} / 150", f"Mentah: {res['twk']}")
            r3.metric("TIU (PG: 80)", f"{save_tiu} / 175", f"Mentah: {res['tiu']}")
            r4.metric("TKP (PG: 166)", f"{save_tkp} / 225", f"Mentah: {res['tkp']}")
            diag_data = res
        else:
            is_afirmasi = active_user is not None and (
                "KDKMP" in active_user.get("jenis_formasi", "") or "KNMP" in active_user.get("jenis_formasi", "")
            )
            tpk_val = 120 if is_afirmasi else 0
            tipe_jab_kode = "HITUNGAN_80" if limit_butir == 80 else "NON_HITUNGAN_100"
            res_skb = hitung_hasil_skb(
                questions,
                st.session_state.cat_answers,
                tipe_jab_kode,
                is_kdkmp_knmp=is_afirmasi,
                nilai_tpk=tpk_val,
                question_times=q_times,
            )
            if "saved_cat_session_id" not in st.session_state:
                if active_user:
                    st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                        active_user["nik"],
                        skema_ujian_cat,
                        skb_murni=res_skb["skor_murni"],
                        skb_akhir=res_skb["skor_akhir"],
                        status_pg="TERSIMPAN",
                        rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                        detail_jawaban=res_skb["detail_jawaban"],
                    )
                else:
                    st.session_state.saved_cat_session_id = "TRIAL-TAMU"
            sid = st.session_state.saved_cat_session_id
            if active_user:
                st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")
            else:
                st.info(f"ℹ️ **{skema_ujian_cat.upper()} SELESAI (Mode Uji Coba Tamu)!** Login/Daftar akun agar riwayat tersimpan permanen.")
            r_sb1, r_sb2, r_sb3, r_sb4 = st.columns(4)
            r_sb1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r_sb2.metric("Afirmasi KDKMP/KNMP", f"+{res_skb['tambahan_afirmasi']:.0f} pts")
            r_sb3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}")
            r_sb4.metric("Status", "TERSIMPAN", f"Sesi #{sid}")
            diag_data = res_skb

        st.divider()
        st.subheader("🧠 Analisis Diagnostik Mendalam & Rekomendasi Peningkatan Pengetahuan")
        tab_rek, tab_grafik, tab_lvl, tab_bhs = st.tabs([
            "🎯 Prioritas Materi yang Perlu Ditingkatkan",
            "📊 Grafik Penguasaan Sub-Materi",
            "🎚️ Analisis Tingkat Kesulitan & Kecepatan",
            "📖 Kunci Jawaban & Pembahasan Resmi",
        ])

        with tab_rek:
            rekom_items = diag_data.get("rekomendasi_list", [])
            if not rekom_items:
                st.success("🏆 **Luar Biasa!** Seluruh sub-materi yang diujikan telah mencapai tingkat penguasaan >= 80% dengan kecepatan waktu ideal.")
            else:
                st.warning(f"Ditemukan **{len(rekom_items)} bidang sub-materi** yang direkomendasikan untuk ditingkatkan berdasarkan akurasi skor dan durasi pengerjaan:")
                for rk in rekom_items:
                    card_cls = "rekom-card" if "TINGGI" in rk["prioritas"] else "rekom-card rekom-card-med"
                    st.markdown(f"""
                    <div class="{card_cls}">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong style="color:#0F172A; font-size:0.95rem;">📌 {rk['bidang']}</strong>
                            <span style="background:#FEE2E2; color:#991B1B; padding:2px 10px; border-radius:12px; font-size:11px; font-weight:700;">
                                {rk['prioritas']} • Penguasaan: {rk['penguasaan_persen']}% ({rk['avg_detik']} dtk/soal)
                            </span>
                        </div>
                        <p style="font-size:0.82rem; color:#475569; margin:6px 0;"><b>Indikator KepmenPANRB 674/2026:</b> {rk['fokus_peningkatan']}</p>
                        <p style="font-size:0.84rem; color:#0F2942; margin:0;"><b>Rekomendasi Belajar:</b> {rk['saran_aksi']}</p>
                    </div>
                    """, unsafe_allow_html=True)

        with tab_grafik:
            df_sub_diag = pd.DataFrame(diag_data["ringkasan_submateri"])
            if not df_sub_diag.empty:
                st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
                if not st.session_state.low_bandwidth_mode:
                    fig_diag = px.bar(
                        df_sub_diag,
                        x="Penguasaan (%)",
                        y="Sub-Materi",
                        orientation="h",
                        color="Status",
                        title="Persentase Penguasaan per Sub-Materi (%)",
                        range_x=[0, 100],
                    )
                    st.plotly_chart(fig_diag, use_container_width=True)

                    if len(df_sub_diag) >= 3:
                        fig_radar = px.line_polar(
                            df_sub_diag,
                            r="Penguasaan (%)",
                            theta="Sub-Materi",
                            line_close=True,
                            range_r=[0, 100],
                            title="Peta Radar Keseimbangan Kompetensi ASN 2026",
                        )
                        fig_radar.update_traces(fill="toself")
                        st.plotly_chart(fig_radar, use_container_width=True)

        with tab_lvl:
            lvl_rows = []
            for lvl_name, st_l in diag_data["level_stats"].items():
                if st_l["jumlah_soal"] > 0:
                    akurasi = round((st_l["skor"] / st_l["maks"]) * 100, 1)
                    avg_w = round(st_l["total_detik"] / st_l["jumlah_soal"], 1)
                    lvl_rows.append({
                        "Tingkatan Soal": lvl_name,
                        "Jumlah Butir": st_l["jumlah_soal"],
                        "Skor Diperoleh": f"{st_l['skor']} / {st_l['maks']}",
                        "Akurasi (%)": akurasi,
                        "Rata-rata Waktu (dtk/soal)": avg_w,
                    })
            if lvl_rows:
                df_lvl = pd.DataFrame(lvl_rows)
                st.dataframe(df_lvl, use_container_width=True, hide_index=True)
                st.caption("Standar Ideal CAT BKN: 100 menit untuk 110 soal = maksimal 54,5 detik per butir soal.")

        with tab_bhs:
            for q in questions:
                ans_lbl = st.session_state.cat_answers.get(q["no"], "Tidak Dijawab")
                pts_now = int(q["options"][ans_lbl]["score"]) if (ans_lbl in q["options"]) else 0
                st.markdown(f"**No. {q['no']} [{q['jenis_tes']} — {q['sub_materi']}]** • Level: `{q['difficulty_level']}` • Skor Anda: **{pts_now}/5**")
                st.write(q["pertanyaan"])
                if q["jenis_tes"] == "TKP":
                    sorted_opts = sorted(q["options"].items(), key=lambda x: x[1]["score"], reverse=True)
                    rincian_tkp = " | ".join([f"**{lbl}** (Bobot {opt['score']})" for lbl, opt in sorted_opts])
                    best_lbl, best_opt = sorted_opts[0]
                    st.info(
                        f"🎯 **Pemetaan Bobot TKP (Skala 5–4–3–2–1 | Kosong = 0):** {rincian_tkp}\n\n"
                        f"🏆 **Analisis Jawaban Tertinggi (Skor 5 — Opsi {best_lbl}):** {best_opt['text']}"
                    )
                st.caption(f"Jawaban Anda: **{ans_lbl}** (Skor: {pts_now}) | Pembahasan Resmi: {q['pembahasan']}")
                st.divider()
    else:
        col_left, col_right = st.columns([2.2, 1])
        idx = st.session_state.cat_current_idx
        curr_q = questions[idx]

        def _catat_durasi_butir(q_no):
            dur = max(1, int(time.time() - st.session_state.get("cat_q_enter_time", time.time())))
            st.session_state.cat_question_times[q_no] = st.session_state.cat_question_times.get(q_no, 0) + dur
            st.session_state.cat_q_enter_time = time.time()

        with col_left:
            with st.container(border=True):
                bobot_info = "Bobot: Skala 1, 2, 3, 4, 5 | Kosong = 0" if curr_q["jenis_tes"] == "TKP" else "Bobot: Benar = 5 | Salah / Kosong = 0"
                st.markdown(f"""
                <div class="bkn-question-bar">
                    <div>
                        <span style="background:#0C4A6E; color:#FFFFFF; padding:4px 10px; border-radius:6px; font-weight:700; font-size:12px;">Soal No. {curr_q['no']} / {total_q}</span>
                        <span style="background:#DCFCE7; color:#166534; padding:4px 9px; border-radius:6px; font-weight:800; font-size:11px; margin-left:6px;">{curr_q['difficulty_level'].upper()}</span>
                        <span style="font-weight:700; color:#1E293B; font-size:12.5px; margin-left:8px;">{curr_q['jenis_tes']} — {curr_q['sub_materi']}</span>
                    </div>
                    <span style="font-size:11px; font-weight:600; color:#64748B;">{bobot_info}</span>
                </div>
                """, unsafe_allow_html=True)
                st.write(curr_q["pertanyaan"])

                opts_labels = ["A", "B", "C", "D", "E"]
                opts_display = [f"{lbl}. {curr_q['options'][lbl]['text']}" for lbl in opts_labels]
                saved_ans = st.session_state.cat_answers.get(curr_q["no"])
                saved_idx = opts_labels.index(saved_ans) if saved_ans in opts_labels else None

                choice = st.radio(
                    "Pilih Jawaban Anda:",
                    opts_display,
                    index=saved_idx,
                    key=f"radio_q_{curr_q['no']}",
                )

                btn1, btn2, btn3 = st.columns([1, 1.3, 1.1])
                if btn1.button("⬅️ Sebelumnya", use_container_width=True, disabled=idx == 0):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx -= 1
                    st.rerun()

                if btn2.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
                    if choice:
                        _catat_durasi_butir(curr_q["no"])
                        chosen_letter = choice.split(".")[0]
                        st.session_state.cat_answers[curr_q["no"]] = chosen_letter
                        if active_user:
                            save_cat_draft_db(
                                active_user["nik"],
                                json.dumps({
                                    "mode": jenis_paket_cat,
                                    "seed": st.session_state.cat_session_seed,
                                    "answers": st.session_state.cat_answers,
                                }),
                            )
                        if idx < total_q - 1:
                            st.session_state.cat_current_idx += 1
                        st.rerun()
                    else:
                        st.warning("Silakan pilih salah satu opsi A–E terlebih dahulu.")

                if btn3.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    if idx < total_q - 1:
                        st.session_state.cat_current_idx += 1
                        st.rerun()

        with col_right:
            st.markdown("#### Navigasi Nomor Soal")
            st.caption("🟩 Hijau = Sudah Dijawab | 🟥 Merah = Belum Dijawab")
            grid_cols = st.columns(5)
            for i, q_item in enumerate(questions):
                q_no = q_item["no"]
                is_ans = q_no in st.session_state.cat_answers
                label_btn = f"🟩 {q_no}" if is_ans else f"🟥 {q_no}"
                if grid_cols[i % 5].button(label_btn, key=f"nav_{q_no}", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx = i
                    st.rerun()
