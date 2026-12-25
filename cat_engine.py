# cat_engine.py
import time
import streamlit as st
import streamlit.components.v1 as components
from config_regulasi import SKD_CONFIG
from database import (
    fetch_exam_questions,
    get_used_question_ids,
    record_used_questions,
    save_exam_result,
    load_question_image,
)


def _parse_bobot(bobot_str: str, selected_letter: str, kunci: str) -> int:
    bobot_str = str(bobot_str or "5").strip()
    if ":" in bobot_str:
        mapping = {}
        for part in bobot_str.split(","):
            if ":" in part:
                k, v = part.split(":", 1)
                try:
                    mapping[k.strip().upper()] = int(v.strip())
                except Exception:
                    pass
        return mapping.get(selected_letter.upper(), 0)
    try:
        val = int(bobot_str)
    except Exception:
        val = 5
    return val if selected_letter.upper() == str(kunci).strip().upper() else 0


def render_cat_exam(
    session_prefix: str,
    title: str,
    target_count: int = 110,
    duration_minutes: int = 100,
    tingkat: str = "Basic / Standard",
    user_id: int = None,
    kode_paket: str = "SKD",
    quota_exceeded: bool = False,
):
    q_key = f"{session_prefix}_questions"
    ans_key = f"{session_prefix}_answers"
    idx_key = f"{session_prefix}_idx"
    started_key = f"{session_prefix}_started"
    start_time_key = f"{session_prefix}_start_time"
    locked_key = f"{session_prefix}_locked"
    analysis_key = f"{session_prefix}_analysis"

    st.subheader(f"🖥️ {title}")

    if not st.session_state.get(started_key, False):
        st.info(
            f"**Informasi Ujian:** Jumlah Soal **{target_count} Butir** • "
            f"Durasi **{duration_minutes} Menit** • Tingkat **{tingkat}**.\n\n"
            "Soal diacak random sesuai tingkat paket dan tidak mengulang soal dari sesi sebelumnya. "
            "Waktu berjalan **setelah Anda mengklik tombol Mulai Ujian**."
        )
        if quota_exceeded:
            st.error("🚫 Kuota Try Out pada paket ini telah habis. Silakan tambah/upgrade paket baru.")
            return
        if st.button("🚀 Mulai Ujian", key=f"{session_prefix}_btn_start", type="primary"):
            used_ids = get_used_question_ids(user_id) if user_id else []
            questions = fetch_exam_questions(target_count=target_count, exclude_ids=used_ids, tingkat=tingkat)
            if not questions:
                st.warning(f"Belum ada bank soal untuk tingkat **{tingkat}**. Silakan hubungi Admin.")
                return
            st.session_state[q_key] = questions
            st.session_state[ans_key] = {}
            st.session_state[idx_key] = 0
            st.session_state[started_key] = True
            st.session_state[start_time_key] = time.time()
            st.session_state[locked_key] = False
            st.session_state[analysis_key] = None
            if user_id:
                record_used_questions(user_id, [q["id"] for q in questions])
            st.rerun()
        return

    questions = st.session_state.get(q_key, [])
    if not questions:
        st.session_state[started_key] = False
        st.rerun()
        return

    is_locked = st.session_state.get(locked_key, False)
    elapsed = int(time.time() - st.session_state.get(start_time_key, time.time()))
    remaining = max(0, duration_minutes * 60 - elapsed)

    if remaining <= 0 and not is_locked:
        is_locked = True
        st.session_state[locked_key] = True

    if not is_locked:
        components.html(
            f"""
            <div style="font-family:Inter,sans-serif;background:#0A192F;color:#F59E0B;padding:10px 18px;border-radius:10px;display:flex;justify-content:space-between;align-items:center;font-weight:700;border-left:5px solid #4F46E5;">
                <span>⏱️ Sisa Waktu Ujian CAT BKN</span>
                <span id="cat_timer" style="font-size:1.25rem;">--:--:--</span>
            </div>
            <script>
                var sec = {remaining};
                function tick() {{
                    var h = Math.floor(sec / 3600);
                    var m = Math.floor((sec % 3600) / 60);
                    var s = sec % 60;
                    document.getElementById("cat_timer").innerText =
                        String(h).padStart(2,'0') + ":" + String(m).padStart(2,'0') + ":" + String(s).padStart(2,'0');
                    if (sec > 0) sec--;
                }}
                tick();
                setInterval(tick, 1000);
            </script>
            """,
            height=62,
        )

    idx = max(0, min(st.session_state.get(idx_key, 0), len(questions) - 1))
    q = questions[idx]

    col_soal, col_nav = st.columns([3, 1])
    with col_soal:
        st.markdown(f"**Kategori: `{q['kategori']}` | Tingkat: `{q['tingkat_kesulitan']}`**")
        st.markdown(f"### {q['pertanyaan']}")

        img_q = load_question_image(q.get("gambar_pertanyaan", ""))
        if img_q is not None:
            st.image(img_q, caption="Gambar Pertanyaan", use_container_width=True)

        opsi_list = q["opsi"]
        current_ans = st.session_state[ans_key].get(idx)
        default_index = opsi_list.index(current_ans) if current_ans in opsi_list else None

        pilihan = st.radio(
            "Pilih jawaban yang paling tepat:",
            opsi_list,
            index=default_index,
            key=f"{session_prefix}_radio_{idx}",
            disabled=is_locked,
        )

        gambar_opsi_map = q.get("gambar_opsi") or {}
        if any(str(v).strip() for v in gambar_opsi_map.values()):
            opt_cols = st.columns(5)
            for _i_opt, _lbl_opt in enumerate(["A", "B", "C", "D", "E"]):
                _g_opt = load_question_image(str(gambar_opsi_map.get(_lbl_opt) or "").strip())
                if _g_opt is not None:
                    with opt_cols[_i_opt]:
                        st.image(_g_opt, caption=f"Opsi {_lbl_opt}", use_container_width=True)

        if not is_locked and pilihan is not None:
            st.session_state[ans_key][idx] = pilihan

        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("⬅️ Sebelumnya", disabled=(idx == 0 or is_locked), key=f"{session_prefix}_prev"):
                st.session_state[idx_key] = idx - 1
                st.rerun()
        with b2:
            if st.button("Berikutnya ➡️", disabled=(idx == len(questions) - 1 or is_locked), key=f"{session_prefix}_next"):
                st.session_state[idx_key] = idx + 1
                st.rerun()
        with b3:
            if st.button("✅ Selesai & Simpan Skor", type="primary", disabled=is_locked, key=f"{session_prefix}_finish"):
                st.session_state[locked_key] = True
                is_locked = True
                st.rerun()

    with col_nav:
        st.markdown("**Navigasi Nomor**")
        st.caption(f"Terjawab: **{len(st.session_state.get(ans_key, {}))}/{len(questions)}**")
        for start in range(0, len(questions), 5):
            row_cols = st.columns(5)
            for j, c in enumerate(row_cols):
                num = start + j
                if num < len(questions):
                    label = f"{num+1}✓" if num in st.session_state[ans_key] else f"{num+1}"
                    if c.button(label, key=f"{session_prefix}_nav_{num}", disabled=is_locked):
                        st.session_state[idx_key] = num
                        st.rerun()

    if is_locked:
        analysis = st.session_state.get(analysis_key)
        if analysis is None:
            skor = {"TWK": 0, "TIU": 0, "TKP": 0}
            detail_kat = {
                "TWK": {"total": 0, "terjawab": 0, "benar": 0, "salah": 0, "kosong": 0},
                "TIU": {"total": 0, "terjawab": 0, "benar": 0, "salah": 0, "kosong": 0},
                "TKP": {"total": 0, "terjawab": 0, "benar": 0, "salah": 0, "kosong": 0},
            }
            for i_q, item in enumerate(questions):
                kat = item.get("kategori", "TWK").upper()
                if kat not in skor:
                    kat = "TWK"
                detail_kat[kat]["total"] += 1
                ans_text = st.session_state[ans_key].get(i_q, "")
                letter = ans_text.split(".", 1)[0].strip() if ans_text else ""
                if letter:
                    detail_kat[kat]["terjawab"] += 1
                    pts = _parse_bobot(item.get("bobot_nilai", "5"), letter, item.get("kunci", "A"))
                    skor[kat] += pts
                    if kat == "TKP":
                        if pts == 5:
                            detail_kat[kat]["benar"] += 1
                        else:
                            detail_kat[kat]["salah"] += 1
                    else:
                        if letter.upper() == str(item.get("kunci", "A")).strip().upper():
                            detail_kat[kat]["benar"] += 1
                        else:
                            detail_kat[kat]["salah"] += 1
                else:
                    detail_kat[kat]["kosong"] += 1

            total = sum(skor.values())
            lulus = (
                skor["TWK"] >= SKD_CONFIG["TWK"]["passing_grade"]
                and skor["TIU"] >= SKD_CONFIG["TIU"]["passing_grade"]
                and skor["TKP"] >= SKD_CONFIG["TKP"]["passing_grade"]
            )
            status_str = "LULUS PG" if lulus else "BELUM LULUS PG"
            analysis = {"skor": skor, "total": total, "status": status_str, "detail_kat": detail_kat}
            st.session_state[analysis_key] = analysis
            if user_id:
                save_exam_result(user_id, kode_paket, skor["TWK"], skor["TIU"], skor["TKP"], total, status_str)

        st.success(f"🏁 Ujian Selesai & Seluruh Soal Terkunci! Total Skor: **{analysis['total']}** — Status: **{analysis['status']}**")
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric("TWK", analysis["skor"]["TWK"], f"PG {SKD_CONFIG['TWK']['passing_grade']} ({analysis['skor']['TWK'] - SKD_CONFIG['TWK']['passing_grade']:+d})")
        mc2.metric("TIU", analysis["skor"]["TIU"], f"PG {SKD_CONFIG['TIU']['passing_grade']} ({analysis['skor']['TIU'] - SKD_CONFIG['TIU']['passing_grade']:+d})")
        mc3.metric("TKP", analysis["skor"]["TKP"], f"PG {SKD_CONFIG['TKP']['passing_grade']} ({analysis['skor']['TKP'] - SKD_CONFIG['TKP']['passing_grade']:+d})")
        mc4.metric("Total Skor", analysis["total"], analysis["status"])

        st.bar_chart({"Skor Anda": analysis["skor"], "Passing Grade": {"TWK": 65, "TIU": 80, "TKP": 166}})

        # ================= ANALISIS AKADEMIK MENDALAM & TERSTRUKTUR =================
        st.markdown("### 📊 Analisis Akademik Mendalam & Target Pembelajaran Selanjutnya")
        detail_kat = analysis.get("detail_kat", {})
        rekomendasi = []
        rows_analis = []
        for kat in ["TWK", "TIU", "TKP"]:
            pg = SKD_CONFIG[kat]["passing_grade"]
            maks = SKD_CONFIG[kat]["skor_maks"]
            s_val = analysis["skor"][kat]
            gap = s_val - pg
            pct_maks = round((s_val / maks) * 100, 1) if maks else 0.0
            d = detail_kat.get(kat, {"total": 0, "terjawab": 0, "benar": 0, "salah": 0, "kosong": 0})
            akurasi = round((d["benar"] / d["total"]) * 100, 1) if d["total"] else 0.0
            status_kat = "Memenuhi PG ✅" if gap >= 0 else "Belum Memenuhi PG ⚠️"
            rows_analis.append({
                "Subtes": kat,
                "Skor": s_val,
                "PG": pg,
                "Gap vs PG": f"{gap:+d}",
                "Ketercapaian Maks (%)": f"{pct_maks}%",
                "Benar / Poin 5": d["benar"],
                "Salah / Poin <5": d["salah"],
                "Kosong": d["kosong"],
                "Akurasi (%)": f"{akurasi}%",
                "Status": status_kat,
            })
            if gap < 0:
                rekomendasi.append(f"**Prioritas Tinggi ({kat}):** Defisit **{abs(gap)} poin** dari Passing Grade ({pg}). Fokuskan latihan pada konsep inti & soal FR {kat} minimal 30 menit/hari.")
            elif gap < 15:
                rekomendasi.append(f"**Penguatan ({kat}):** Sudah melampaui PG (+{gap} poin), namun perlu ditingkatkan minimal +15 s.d. +25 poin agar aman di perankingan 3x formasi.")
            else:
                rekomendasi.append(f"**Pertahankan ({kat}):** Performa sangat baik (+{gap} poin di atas PG). Lanjutkan simulasi rutin untuk menjaga konsistensi waktu & ketelitian.")

        st.dataframe(rows_analis, use_container_width=True)
        st.markdown("#### 🎯 Rekomendasi Target Pembelajaran Selanjutnya")
        for r_txt in rekomendasi:
            st.info(r_txt)

        with st.expander("📖 Pembahasan & Penjelasan Jawaban Benar"):
            for i_p, item in enumerate(questions):
                user_ans = st.session_state[ans_key].get(i_p, "Tidak Dijawab")
                st.markdown(f"**Soal {i_p + 1} [{item['kategori']}]:** {item['pertanyaan']}")
                st.caption(f"Jawaban Anda: **{user_ans}** | Kunci Benar: **{item['kunci']}** | Bobot: **{item.get('bobot_nilai', '5')}**")
                st.info(f"💡 **Penjelasan:** {item.get('penjelasan') or 'Pembahasan belum ditambahkan.'}")
                _g_penj = load_question_image(str(item.get("gambar_penjelasan") or "").strip())
                if _g_penj is not None:
                    st.image(_g_penj, caption=f"Gambar Penjelasan Soal {i_p + 1}", use_container_width=True)
                st.divider()

        if not quota_exceeded:
            if st.button("🔄 Mulai Try Out Baru", key=f"{session_prefix}_restart", type="primary"):
                used_ids = get_used_question_ids(user_id) if user_id else []
                questions_new = fetch_exam_questions(target_count=target_count, exclude_ids=used_ids, tingkat=tingkat)
                st.session_state[q_key] = questions_new
                st.session_state[ans_key] = {}
                st.session_state[idx_key] = 0
                st.session_state[started_key] = True
                st.session_state[start_time_key] = time.time()
                st.session_state[locked_key] = False
                st.session_state[analysis_key] = None
                if user_id:
                    record_used_questions(user_id, [qn["id"] for qn in questions_new])
                st.rerun()
        else:
            st.warning("Kuota Try Out pada paket ini telah terpenuhi.")
