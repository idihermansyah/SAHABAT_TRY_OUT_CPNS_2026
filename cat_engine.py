# cat_engine.py — Antarmuka CAT BKN Resmi, Timer JS, Auto-Lock, & Analisis Akademik

import time
import uuid
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from config_regulasi import SKD_CONFIG
from database import (
    get_db_connection,
    commit_and_close,
    fetch_exam_questions,
    save_used_question_ids,
    load_question_image,
    increment_package_usage,
)


def _parse_bobot(kunci: str, bobot_str: str, opsi: str) -> float:
    bobot_str = str(bobot_str or "").strip()
    if ":" in bobot_str:
        mapping = {}
        for pair in bobot_str.split(","):
            if ":" in pair:
                k, v = pair.split(":", 1)
                try:
                    mapping[k.strip().upper()] = float(v.strip())
                except ValueError:
                    pass
        return mapping.get(opsi.upper(), 0.0)
    try:
        nilai_benar = float(bobot_str) if bobot_str else 5.0
    except ValueError:
        nilai_benar = 5.0
    return nilai_benar if opsi.upper() == str(kunci or "").strip().upper() else 0.0


def _calculate_and_save(prefix: str, user_id: int, nama_peserta: str, paket_label: str, tingkat: str, is_demo: bool, paket_aktif_id: int = 0):
    questions = st.session_state.get(f"{prefix}_questions", [])
    answers = st.session_state.get(f"{prefix}_answers", {})

    stats = {
        "TWK": {"skor": 0.0, "benar": 0, "salah": 0, "kosong": 0},
        "TIU": {"skor": 0.0, "benar": 0, "salah": 0, "kosong": 0},
        "TKP": {"skor": 0.0, "benar": 0, "salah": 0, "kosong": 0},
    }

    for i, q in enumerate(questions):
        kat = str(q.get("kategori", "TWK")).upper()
        if kat not in stats:
            kat = "TWK"
        ans = answers.get(i, "")
        if not ans:
            stats[kat]["kosong"] += 1
            continue
        nilai = _parse_bobot(q.get("kunci", "A"), q.get("bobot_nilai", "5"), ans)
        stats[kat]["skor"] += nilai
        if kat == "TKP":
            stats[kat]["benar"] += 1
        elif nilai > 0:
            stats[kat]["benar"] += 1
        else:
            stats[kat]["salah"] += 1

    total = stats["TWK"]["skor"] + stats["TIU"]["skor"] + stats["TKP"]["skor"]
    lulus = (
        stats["TWK"]["skor"] >= SKD_CONFIG["TWK"]["pg"]
        and stats["TIU"]["skor"] >= SKD_CONFIG["TIU"]["pg"]
        and stats["TKP"]["skor"] >= SKD_CONFIG["TKP"]["pg"]
    )
    status_lulus = "LULUS AMBANG BATAS" if lulus else "BELUM LULUS"

    st.session_state[f"{prefix}_result"] = {
        "stats": stats,
        "total": total,
        "status_lulus": status_lulus,
    }
    st.session_state[f"{prefix}_locked"] = True

    if not is_demo and user_id > 0:
        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO riwayat_ujian (
                user_id, nama_peserta, paket_label, tingkat_kesulitan,
                skor_twk, skor_tiu, skor_tkp, skor_total, status_lulus,
                benar_twk, salah_twk, kosong_twk,
                benar_tiu, salah_tiu, kosong_tiu,
                benar_tkp, kosong_tkp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id, nama_peserta, paket_label, tingkat,
                stats["TWK"]["skor"], stats["TIU"]["skor"], stats["TKP"]["skor"], total, status_lulus,
                stats["TWK"]["benar"], stats["TWK"]["salah"], stats["TWK"]["kosong"],
                stats["TIU"]["benar"], stats["TIU"]["salah"], stats["TIU"]["kosong"],
                stats["TKP"]["benar"], stats["TKP"]["kosong"],
            ),
        )
        commit_and_close(conn)
        save_used_question_ids(user_id, [q["id"] for q in questions], st.session_state.get(f"{prefix}_sesi_id", uuid.uuid4().hex))
        if paket_aktif_id > 0:
            increment_package_usage(paket_aktif_id)


def _render_academic_analysis(prefix: str, result: dict, quota_exceeded: bool):
    stats = result["stats"]
    total = result["total"]
    status = result["status_lulus"]

    if "LULUS AMBANG" in status:
        st.success(f"### 🎉 Selamat! Status: **{status}** (Skor Total: **{total:.0f} / 550**)")
    else:
        st.error(f"### 📊 Hasil Evaluasi: **{status}** (Skor Total: **{total:.0f} / 550**)")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TWK (PG 65)", f"{stats['TWK']['skor']:.0f}", f"{stats['TWK']['skor'] - 65:+.0f} dari PG")
    c2.metric("TIU (PG 80)", f"{stats['TIU']['skor']:.0f}", f"{stats['TIU']['skor'] - 80:+.0f} dari PG")
    c3.metric("TKP (PG 166)", f"{stats['TKP']['skor']:.0f}", f"{stats['TKP']['skor'] - 166:+.0f} dari PG")
    c4.metric("Skor Total", f"{total:.0f} / 550", status)

    rows = []
    rekomendasi = []
    for kat in ["TWK", "TIU", "TKP"]:
        pg = SKD_CONFIG[kat]["pg"]
        maks = SKD_CONFIG[kat]["maks"]
        sk = stats[kat]["skor"]
        bn, sl, ks = stats[kat]["benar"], stats[kat]["salah"], stats[kat]["kosong"]
        terjawab = bn + sl
        akurasi = (bn / terjawab * 100.0) if terjawab > 0 else 0.0
        pct_maks = (sk / maks * 100.0) if maks > 0 else 0.0
        gap = sk - pg
        rows.append({
            "Subtes": kat,
            "Skor": f"{sk:.0f}",
            "PG Resmi": pg,
            "Gap PG": f"{gap:+.0f}",
            "Ketercapaian Maks": f"{pct_maks:.1f}%",
            "Benar": bn,
            "Salah": sl,
            "Kosong": ks,
            "Akurasi": f"{akurasi:.1f}%",
        })
        if gap < 0:
            rekomendasi.append(f"**{kat}**: Defisit **{abs(gap):.0f} poin** dari PG ({pg}). Fokuskan latihan pada soal {kat} dan manajemen waktu.")
        else:
            rekomendasi.append(f"**{kat}**: Sudah melampaui PG (+{gap:.0f} poin). Pertahankan akurasi & tingkatkan kecepatan.")

    st.markdown("#### 🎓 Analisis Akademik Mendalam & Presisi")
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    df_chart = pd.DataFrame({
        "Skor Anda": [stats["TWK"]["skor"], stats["TIU"]["skor"], stats["TKP"]["skor"]],
        "Passing Grade": [65, 80, 166],
    }, index=["TWK", "TIU", "TKP"])
    st.bar_chart(df_chart, use_container_width=True)

    st.markdown("#### 🎯 Rekomendasi Target Pembelajaran Selanjutnya")
    for r in rekomendasi:
        st.markdown(f"- {r}")

    with st.expander("📖 Buka Pembahasan & Kunci Jawaban Lengkap"):
        questions = st.session_state.get(f"{prefix}_questions", [])
        answers = st.session_state.get(f"{prefix}_answers", {})
        for idx, q in enumerate(questions):
            ans = answers.get(idx, "-")
            st.markdown(f"**No. {idx+1} [{q.get('kategori')}]** — Jawaban Anda: **{ans}** | Kunci: **{q.get('kunci')}**")
            st.write(q.get("pertanyaan", ""))
            st.info(q.get("penjelasan", "Tidak ada penjelasan."))
            img_p = load_question_image(q.get("gambar_penjelasan", ""))
            if img_p:
                st.image(img_p, caption="Gambar Pembahasan", use_container_width=True)
            st.divider()

    if quota_exceeded:
        st.warning("🔒 Kuota Try Out pada paket aktif ini sudah terpenuhi. Silakan beli/upgrade paket baru.")
    else:
        if st.button("🔄 Mulai Try Out Baru (Soal Berbeda)", type="primary", key=f"{prefix}_restart"):
            for k in [f"{prefix}_started", f"{prefix}_locked", f"{prefix}_questions", f"{prefix}_answers", f"{prefix}_result", f"{prefix}_end_time", f"{prefix}_idx", f"{prefix}_sesi_id"]:
                st.session_state.pop(k, None)
            st.rerun()


def run_cat_exam(
    user_id: int,
    nama_peserta: str,
    paket_label: str,
    tingkat: str,
    jumlah_soal: int = 110,
    duration_minutes: int = 100,
    is_demo: bool = False,
    quota_exceeded: bool = False,
    paket_aktif_id: int = 0,
):
    prefix = f"cat_{'demo' if is_demo else f'u{user_id}_p{paket_aktif_id}'}"

    if quota_exceeded and not st.session_state.get(f"{prefix}_locked", False):
        st.error("🔒 **Try Out Terkunci**: Kuota Try Out pada paket ini sudah habis. Silakan ajukan pembelian/upgrade paket baru di menu **🛒 Beli / Upgrade Paket Baru**.")
        return

    # Layar tunggu sebelum klik Mulai Ujian
    if not st.session_state.get(f"{prefix}_started", False):
        st.info(
            f"📋 **{paket_label}** — Durasi **{duration_minutes} Menit** • Tingkat **{tingkat}** • Target **{jumlah_soal} Soal**.\n\n"
            "Timer hitung mundur baru berjalan setelah Anda menekan tombol **🚀 Mulai Ujian**."
        )
        if st.button("🚀 Mulai Ujian", type="primary", key=f"{prefix}_start_btn"):
            questions = fetch_exam_questions(user_id, tingkat, jumlah_soal, is_demo=is_demo)
            if not questions:
                st.warning(f"Belum ada soal di Bank Soal untuk tingkat **{tingkat}**.")
                return
            st.session_state[f"{prefix}_questions"] = questions
            st.session_state[f"{prefix}_answers"] = {}
            st.session_state[f"{prefix}_idx"] = 0
            st.session_state[f"{prefix}_started"] = True
            st.session_state[f"{prefix}_locked"] = False
            st.session_state[f"{prefix}_sesi_id"] = uuid.uuid4().hex
            st.session_state[f"{prefix}_end_time"] = time.time() + (duration_minutes * 60)
            st.rerun()
        return

    # Jika sudah selesai / terkunci
    if st.session_state.get(f"{prefix}_locked", False):
        result = st.session_state.get(f"{prefix}_result")
        if result:
            _render_academic_analysis(prefix, result, quota_exceeded)
        return

    # Cek auto-lock bila waktu habis
    remaining = int(st.session_state.get(f"{prefix}_end_time", 0) - time.time())
    if remaining <= 0:
        _calculate_and_save(prefix, user_id, nama_peserta, paket_label, tingkat, is_demo, paket_aktif_id)
        st.warning("⏰ Waktu ujian telah habis! Soal otomatis dikunci dan skor tersimpan.")
        st.rerun()

    questions = st.session_state[f"{prefix}_questions"]
    answers = st.session_state[f"{prefix}_answers"]
    cur_idx = st.session_state.get(f"{prefix}_idx", 0)
    q = questions[cur_idx]

    # Header Timer JavaScript Real-Time
    components.html(
        f"""
        <div style="background:#0A192F;color:#fff;padding:12px 18px;border-radius:10px;
                    display:flex;justify-content:space-between;align-items:center;
                    font-family:'Plus Jakarta Sans',sans-serif;border-bottom:4px solid #F59E0B;">
            <div>
                <div style="font-size:13px;color:#94A3B8;">Peserta: <b style="color:#fff;">{nama_peserta}</b></div>
                <div style="font-size:15px;font-weight:700;">{paket_label} ({tingkat})</div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:11px;color:#F59E0B;">SISA WAKTU</div>
                <div id="timer" style="font-size:22px;font-weight:800;letter-spacing:1px;">--:--:--</div>
            </div>
        </div>
        <script>
        var sec = {remaining};
        function tick() {{
            if (sec <= 0) {{ document.getElementById('timer').innerText = '00:00:00'; return; }}
            var h = Math.floor(sec / 3600);
            var m = Math.floor((sec % 3600) / 60);
            var s = sec % 60;
            document.getElementById('timer').innerText =
                String(h).padStart(2,'0') + ':' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0');
            sec--;
        }}
        tick(); setInterval(tick, 1000);
        </script>
        """,
        height=85,
    )

    col_soal, col_nav = st.columns([3, 1])

    with col_soal:
        st.markdown(f"#### Soal No. {cur_idx + 1} / {len(questions)}  •  `{q.get('kategori', 'TWK')}`")
        st.write(q.get("pertanyaan", ""))

        img_q = load_question_image(q.get("gambar_pertanyaan", ""))
        if img_q:
            st.image(img_q, caption=f"Gambar Soal No. {cur_idx + 1}", use_container_width=True)

        opsi_list = ["A", "B", "C", "D", "E"]
        prev_ans = answers.get(cur_idx, None)
        idx_radio = opsi_list.index(prev_ans) if prev_ans in opsi_list else None

        labels = [f"{op}. {q.get('opsi_' + op.lower(), '')}" for op in opsi_list]
        chosen = st.radio(
            "Pilih jawaban Anda:",
            options=list(range(5)),
            format_func=lambda i: labels[i],
            index=idx_radio,
            key=f"{prefix}_radio_{cur_idx}",
        )
        if chosen is not None:
            answers[cur_idx] = opsi_list[chosen]

        # Tampilkan Gambar Opsi A-E jika tersedia
        for op in opsi_list:
            img_op = load_question_image(q.get(f"gambar_opsi_{op.lower()}", ""))
            if img_op:
                st.image(img_op, caption=f"Gambar Opsi {op}", width=240)

        c_prev, c_next, c_fin = st.columns([1, 1, 2])
        with c_prev:
            if st.button("⬅️ Sebelumnya", disabled=(cur_idx == 0), key=f"{prefix}_prev"):
                st.session_state[f"{prefix}_idx"] = max(0, cur_idx - 1)
                st.rerun()
        with c_next:
            if st.button("Berikutnya ➡️", disabled=(cur_idx >= len(questions) - 1), key=f"{prefix}_next"):
                st.session_state[f"{prefix}_idx"] = min(len(questions) - 1, cur_idx + 1)
                st.rerun()
        with c_fin:
            if st.button("✅ Selesai & Simpan Skor", type="primary", use_container_width=True, key=f"{prefix}_finish"):
                _calculate_and_save(prefix, user_id, nama_peserta, paket_label, tingkat, is_demo, paket_aktif_id)
                st.rerun()

    with col_nav:
        st.markdown("**Navigasi Nomor Soal**")
        cols_nav = st.columns(5)
        for i in range(len(questions)):
            mark = "✅" if i in answers else ""
            if cols_nav[i % 5].button(f"{i+1}{mark}", key=f"{prefix}_nav_{i}", use_container_width=True):
                st.session_state[f"{prefix}_idx"] = i
                st.rerun()
        st.caption(f"Terjawab: **{len(answers)} / {len(questions)}**")
