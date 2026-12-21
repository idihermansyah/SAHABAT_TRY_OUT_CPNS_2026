"""Mesin Antarmuka Ujian CAT BKN Interaktif dengan Penyimpanan Skor Otomatis."""

import streamlit as st
from database import save_exam_result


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
            benar = 0
            for i, item in enumerate(questions):
                ans = st.session_state[ans_key].get(i, "")
                if ans.startswith(f"{item['kunci']}."):
                    benar += 1
            skor_total = benar * 5
            user = st.session_state.get("user_info")
            uid = user.get("id") if isinstance(user, dict) else None
            save_exam_result(uid, session_prefix, skor_total)
            st.session_state[done_key] = True
            st.session_state[f"{session_prefix}_last_result"] = (benar, total, skor_total)
            st.rerun()

    if st.session_state.get(done_key):
        benar, total_q, skor_akhir = st.session_state.get(f"{session_prefix}_last_result", (0, total, 0))
        st.success(f"🎉 Ujian selesai! Jawaban benar: **{benar}/{total_q}** | Skor Total: **{skor_akhir}** (Tersimpan ke database!).")
        if st.button("🔄 Mulai Try Out Baru", type="primary", use_container_width=True, key=f"{session_prefix}_restart"):
            prev_ids_key = f"{session_prefix}_used_ids"
            existing_ids = set(st.session_state.get(prev_ids_key, []))
            current_ids = {q["id"] for q in questions if isinstance(q.get("id"), int) and q["id"] > 0}
            st.session_state[prev_ids_key] = list(existing_ids.union(current_ids))
            st.session_state.pop(f"{session_prefix}_active_questions", None)
            st.session_state[ans_key] = {}
            st.session_state[idx_key] = 0
            st.session_state[done_key] = False
            st.session_state.pop(f"{session_prefix}_last_result", None)
            st.rerun()
