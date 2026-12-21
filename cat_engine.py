# -*- coding: utf-8 -*-
"""
cat_engine.py
Mesin Ujian CAT BKN Interaktif untuk Ruang Try Out Member & Simulasi Kilat SKD.
"""
import time
import streamlit as st


def render_cat_exam_interface(
    exam_title: str,
    questions: list,
    duration_minutes: int,
    session_prefix: str = "cat_bkn",
):
    """Menampilkan antarmuka simulasi CAT BKN lengkap dengan header, timer, dan navigasi."""
    total_soal = len(questions)
    if total_soal == 0:
        st.warning("Belum ada soal yang tersedia untuk sesi simulasi ini.")
        return

    idx_key = f"{session_prefix}_idx"
    ans_key = f"{session_prefix}_ans"
    flag_key = f"{session_prefix}_flag"
    start_key = f"{session_prefix}_start_ts"

    if idx_key not in st.session_state:
        st.session_state[idx_key] = 0
    if ans_key not in st.session_state:
        st.session_state[ans_key] = {}
    if flag_key not in st.session_state:
        st.session_state[flag_key] = set()
    if start_key not in st.session_state:
        st.session_state[start_key] = time.time()

    elapsed = int(time.time() - st.session_state[start_key])
    remaining = max(0, (duration_minutes * 60) - elapsed)
    mm, ss = divmod(remaining, 60)
    hh, mm = divmod(mm, 60)

    dijawab = len(st.session_state[ans_key])
    belum = total_soal - dijawab

    st.markdown(
        f"""
        <div class="bkn-header-bar">
            <h3 style="margin:0;color:#FFFFFF;">🖥️ {exam_title}</h3>
            <p style="margin:4px 0 0 0;color:#CBD5E1;font-size:0.9rem;">
                Computer Assisted Test (CAT) Standar BKN • KepmenPANRB No. 674 Tahun 2026
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"<div class='bkn-stat-box'><small>Jumlah Soal</small><h3 style='margin:0;'>{total_soal}</h3></div>", unsafe_allow_html=True)
    with c2:
        st.markdown(f"<div class='bkn-stat-box'><small>Soal Dijawab</small><h3 style='margin:0;color:#0D9488;'>{dijawab}</h3></div>", unsafe_allow_html=True)
    with c3:
        st.markdown(f"<div class='bkn-stat-box'><small>Belum Dijawab</small><h3 style='margin:0;color:#DC2626;'>{belum}</h3></div>", unsafe_allow_html=True)
    with c4:
        st.markdown(f"<div class='cat-timer-box'>{hh:02d}:{mm:02d}:{ss:02d}</div>", unsafe_allow_html=True)

    st.markdown("---")
    current_idx = st.session_state[idx_key]
    q = questions[current_idx]

    st.subheader(f"Soal No. {current_idx + 1} dari {total_soal} — {q.get('kategori', 'SKD')}")
    st.write(q.get("pertanyaan", ""))

    opsi_list = q.get("opsi", ["A. Pilihan A", "B. Pilihan B", "C. Pilihan C", "D. Pilihan D", "E. Pilihan E"])
    saved_val = st.session_state[ans_key].get(current_idx)
    default_pos = opsi_list.index(saved_val) if saved_val in opsi_list else None

    pilihan = st.radio("Pilih jawaban Anda:", opsi_list, index=default_pos, key=f"{session_prefix}_radio_{current_idx}")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        if st.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
            if pilihan is not None:
                st.session_state[ans_key][current_idx] = pilihan
            if current_idx < total_soal - 1:
                st.session_state[idx_key] = current_idx + 1
            st.rerun()
    with col_b:
        if st.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
            if current_idx < total_soal - 1:
                st.session_state[idx_key] = current_idx + 1
            st.rerun()
    with col_c:
        if st.button("🏁 Selesai Ujian", use_container_width=True):
            st.success(f"Ujian selesai! Total soal dijawab: {dijawab} / {total_soal}.")
