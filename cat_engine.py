# -*- coding: utf-8 -*-
"""Mesin Ujian CAT BKN Resmi: Timer JS, Auto-Lock, Anti-Cheat, & Analisis Akademik Mendalam."""

import json
import time
from typing import Dict, List, Optional

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from config_regulasi import MAX_TIU, MAX_TKP, MAX_TWK, PG_TIU, PG_TKP, PG_TWK
from database import (
    commit_and_close,
    fetch_exam_questions,
    get_db_connection,
    load_question_image,
    mark_questions_used,
)


def _render_js_countdown(remaining_sec: int) -> None:
    """Menampilkan timer hitung mundur JavaScript real-time."""
    remaining_sec = max(0, int(remaining_sec))
    components.html(
        f"""
        <div style="background:#0A192F;color:#F59E0B;font-family:'Plus Jakarta Sans',sans-serif;
                    font-size:22px;font-weight:800;text-align:center;padding:10px 16px;
                    border-radius:10px;border:2px solid #F59E0B;letter-spacing:2px;">
            ⏳ <span id="cat-timer">--:--:--</span>
        </div>
        <script>
            let sec = {remaining_sec};
            function tick() {{
                const h = String(Math.floor(sec / 3600)).padStart(2, '0');
                const m = String(Math.floor((sec % 3600) / 60)).padStart(2, '0');
                const s = String(sec % 60).padStart(2, '0');
                const el = document.getElementById('cat-timer');
                if (el) el.innerText = h + ':' + m + ':' + s;
                if (sec > 0) {{ sec--; setTimeout(tick, 1000); }}
            }}
            tick();
        </script>
        """,
        height=68,
    )


def _hitung_skor_dan_simpan(
    questions: List[Dict],
    answers: Dict[int, str],
    user_id: Optional[int],
    paket_nama: str,
    tingkat_kesulitan: str,
    durasi_detik: int,
    save_to_db: bool = True,
) -> Dict:
    """Menghitung skor TWK, TIU, TKP dan analisis akademik mendalam."""
    twk = tiu = tkp = 0
    stat = {
        "TWK": {"benar": 0, "salah": 0, "kosong": 0, "total": 0},
        "TIU": {"benar": 0, "salah": 0, "kosong": 0, "total": 0},
        "TKP": {"benar": 0, "salah": 0, "kosong": 0, "total": 0},
    }

    for q in questions:
        kat = str(q.get("kategori", "TWK")).upper().strip()
        if kat not in stat:
            kat = "TWK"
        stat[kat]["total"] += 1
        ans = answers.get(q["id"])
        if not ans:
            stat[kat]["kosong"] += 1
            continue

        if kat == "TKP":
            poin = int(q.get(f"skor_{ans.lower()}", 0) or 0)
            tkp += poin
            if poin == 5:
                stat[kat]["benar"] += 1
            else:
                stat[kat]["salah"] += 1
        else:
            kunci = str(q.get("kunci_jawaban", "A")).upper().strip()
            if ans.upper().strip() == kunci:
                stat[kat]["benar"] += 1
                if kat == "TWK":
                    twk += 5
                else:
                    tiu += 5
            else:
                stat[kat]["salah"] += 1

    total = twk + tiu + tkp
    lulus_pg = (twk >= PG_TWK) and (tiu >= PG_TIU) and (tkp >= PG_TKP)
    status_lulus = "Lulus Passing Grade" if lulus_pg else "Belum Lulus PG"

    hasil = {
        "twk": twk,
        "tiu": tiu,
        "tkp": tkp,
        "total": total,
        "status_lulus": status_lulus,
        "stat": stat,
    }

    if save_to_db and user_id:
        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO riwayat_ujian
            (user_id, paket_nama, tingkat_kesulitan, skor_twk, skor_tiu, skor_tkp, skor_total, status_lulus, durasi_detik, detail_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                paket_nama,
                tingkat_kesulitan,
                twk,
                tiu,
                tkp,
                total,
                status_lulus,
                durasi_detik,
                json.dumps(hasil),
            ),
        )
        commit_and_close(conn)

    return hasil


def _render_analisis_akademik(hasil: Dict, questions: List[Dict], answers: Dict[int, str]) -> None:
    """Menampilkan Analisis Akademik Mendalam, Presisi, Akurat, & Terstruktur."""
    st.success(f"### 📊 Hasil Ujian Tersimpan — Status: **{hasil['status_lulus']}**")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TWK", f"{hasil['twk']} / {MAX_TWK}", f"PG {PG_TWK} ({hasil['twk']-PG_TWK:+d})")
    c2.metric("TIU", f"{hasil['tiu']} / {MAX_TIU}", f"PG {PG_TIU} ({hasil['tiu']-PG_TIU:+d})")
    c3.metric("TKP", f"{hasil['tkp']} / {MAX_TKP}", f"PG {PG_TKP} ({hasil['tkp']-PG_TKP:+d})")
    c4.metric("SKOR TOTAL", f"{hasil['total']} / 550")

    chart_df = pd.DataFrame(
        {
            "Subtes": ["TWK", "TIU", "TKP"],
            "Skor Anda": [hasil["twk"], hasil["tiu"], hasil["tkp"]],
            "Passing Grade": [PG_TWK, PG_TIU, PG_TKP],
        }
    ).set_index("Subtes")
    st.bar_chart(chart_df)

    rows = []
    for kat, pg, mx in [("TWK", PG_TWK, MAX_TWK), ("TIU", PG_TIU, MAX_TIU), ("TKP", PG_TKP, MAX_TKP)]:
        s = hasil["stat"][kat]
        skor = hasil[kat.lower()]
        dijawab = s["benar"] + s["salah"]
        akurasi = (s["benar"] / dijawab * 100) if dijawab > 0 else 0.0
        ketercapaian = (skor / mx * 100) if mx > 0 else 0.0
        gap = skor - pg
        rekomendasi = (
            "Pertahankan konsistensi & tingkatkan kecepatan."
            if gap >= 15
            else "Fokus latihan soal HOTS/FR & manajemen waktu."
            if gap >= 0
            else "Prioritas utama: perkuat konsep dasar & drill 20 soal/hari."
        )
        rows.append(
            {
                "Subtes": kat,
                "Skor": skor,
                "PG BKN": pg,
                "Gap vs PG": f"{gap:+d}",
                "Ketercapaian (%)": f"{ketercapaian:.1f}%",
                "Benar": s["benar"],
                "Salah": s["salah"],
                "Kosong": s["kosong"],
                "Akurasi (%)": f"{akurasi:.1f}%",
                "Rekomendasi Target Pembelajaran": rekomendasi,
            }
        )
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with st.expander("📖 Buka Pembahasan Lengkap & Kunci Jawaban"):
        for idx, q in enumerate(questions, start=1):
            user_ans = answers.get(q["id"], "-")
            st.markdown(f"**Soal {idx} [{q.get('kategori','TWK')}]** — {q.get('pertanyaan','')}")
            st.caption(f"Jawaban Anda: **{user_ans}** | Kunci: **{q.get('kunci_jawaban','-')}**")
            if q.get("pembahasan"):
                st.info(q["pembahasan"])
            img_p = load_question_image(q.get("gambar_pembahasan", ""))
            if img_p:
                st.image(img_p, caption="Gambar Pembahasan", use_container_width=True)
            st.divider()


def render_cat_interface(
    prefix: str,
    title: str,
    jumlah_soal: int,
    durasi_menit: int,
    tingkat_kesulitan: Optional[str] = None,
    user_id: Optional[int] = None,
    paket_nama: str = "Simulasi SKD",
    quota_exceeded: bool = False,
    save_to_db: bool = True,
) -> None:
    """Merender antarmuka CAT BKN Resmi dengan penguncian otomatis & anti-duplikasi."""
    k_started = f"{prefix}_started"
    k_locked = f"{prefix}_locked"
    k_qs = f"{prefix}_questions"
    k_ans = f"{prefix}_answers"
    k_idx = f"{prefix}_idx"
    k_end = f"{prefix}_end_time"
    k_res = f"{prefix}_result"

    if quota_exceeded:
        st.error("🔒 Kuota Try Out pada paket aktif Anda sudah terpenuhi. Silakan beli paket baru untuk melanjutkan.")
        return

    st.markdown(f"### 🖥️ {title}")

    if not st.session_state.get(k_started, False):
        st.info(f"Jumlah Soal: **{jumlah_soal} Butir** | Durasi: **{durasi_menit} Menit** | Tingkat: **{tingkat_kesulitan or 'Campuran'}**")
        if st.button("🚀 Mulai Ujian", key=f"{prefix}_btn_start", type="primary"):
            qs = fetch_exam_questions(jumlah_soal=jumlah_soal, tingkat_kesulitan=tingkat_kesulitan, user_id=user_id)
            if not qs:
                st.warning("Bank soal belum tersedia untuk tingkat kesulitan ini. Hubungi Admin.")
                return
            if user_id and save_to_db:
                mark_questions_used(user_id, [q["id"] for q in qs])
            st.session_state[k_qs] = qs
            st.session_state[k_ans] = {}
            st.session_state[k_idx] = 0
            st.session_state[k_end] = time.time() + (durasi_menit * 60)
            st.session_state[k_locked] = False
            st.session_state[k_res] = None
            st.session_state[k_started] = True
            st.rerun()
        return

    questions = st.session_state.get(k_qs, [])
    answers = st.session_state.get(k_ans, {})
    is_locked = st.session_state.get(k_locked, False)
    remaining = int(st.session_state.get(k_end, time.time()) - time.time())

    # Auto-lock & Auto-save jika waktu habis
    if remaining <= 0 and not is_locked:
        st.session_state[k_locked] = True
        is_locked = True
        durasi_pakai = durasi_menit * 60
        st.session_state[k_res] = _hitung_skor_dan_simpan(
            questions, answers, user_id, paket_nama, tingkat_kesulitan or "Campuran", durasi_pakai, save_to_db
        )
        st.warning("⏰ Waktu habis! Soal otomatis terkunci dan skor Anda telah disimpan.")

    # Header Timer CAT BKN
    h1, h2 = st.columns([3, 1])
    with h1:
        st.markdown(
            f"<div class='cat-header'><div><b>{title}</b><br><small>Terjawab: {len(answers)} / {len(questions)}</small></div>"
            f"<div>{'🔒 TERKUNCI' if is_locked else '🟢 BERLANGSUNG'}</div></div>",
            unsafe_allow_html=True,
        )
    with h2:
        _render_js_countdown(0 if is_locked else remaining)

    if is_locked:
        if st.session_state.get(k_res):
            _render_analisis_akademik(st.session_state[k_res], questions, answers)
        if st.button("🔄 Mulai Try Out Baru", key=f"{prefix}_btn_new", type="primary"):
            st.session_state[k_started] = False
            st.session_state[k_locked] = False
            st.rerun()
        return

    # Area Soal & Navigasi 5 Kolom
    col_q, col_nav = st.columns([3, 1])
    curr = st.session_state.get(k_idx, 0)
    q = questions[curr]

    with col_q:
        st.markdown(f"#### Soal No. {curr + 1} — Kategori: **{q.get('kategori','TWK')}**")
        st.write(q.get("pertanyaan", ""))
        img_q = load_question_image(q.get("gambar_pertanyaan", ""))
        if img_q:
            st.image(img_q, use_container_width=True)

        opsi_keys = ["A", "B", "C", "D", "E"]
        opsi_labels = [f"{k}. {q.get(f'opsi_{k.lower()}', '')}" for k in opsi_keys]
        existing = answers.get(q["id"])
        default_i = opsi_keys.index(existing) if existing in opsi_keys else None

        choice = st.radio(
            "Pilih Jawaban:",
            options=opsi_keys,
            format_func=lambda k: opsi_labels[opsi_keys.index(k)],
            index=default_i,
            key=f"{prefix}_radio_{q['id']}",
        )
        if choice:
            answers[q["id"]] = choice
            st.session_state[k_ans] = answers

        for k in opsi_keys:
            img_opt = load_question_image(q.get(f"gambar_{k.lower()}", ""))
            if img_opt:
                st.image(img_opt, caption=f"Gambar Opsi {k}", width=240)

        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("⬅️ Sebelumnya", disabled=(curr == 0), key=f"{prefix}_prev"):
                st.session_state[k_idx] = max(0, curr - 1)
                st.rerun()
        with b2:
            if st.button("➡️ Selanjutnya", disabled=(curr >= len(questions) - 1), key=f"{prefix}_next"):
                st.session_state[k_idx] = min(len(questions) - 1, curr + 1)
                st.rerun()
        with b3:
            if st.button("✅ Selesai & Simpan Skor", type="primary", key=f"{prefix}_finish"):
                st.session_state[k_locked] = True
                durasi_pakai = max(1, (durasi_menit * 60) - max(0, remaining))
                st.session_state[k_res] = _hitung_skor_dan_simpan(
                    questions, answers, user_id, paket_nama, tingkat_kesulitan or "Campuran", durasi_pakai, save_to_db
                )
                st.rerun()

    with col_nav:
        st.markdown("**Navigasi Nomor**")
        for start in range(0, len(questions), 5):
            cols = st.columns(5)
            for j in range(5):
                idx = start + j
                if idx < len(questions):
                    qid = questions[idx]["id"]
                    mark = "✅" if qid in answers else ""
                    if cols[j].button(f"{idx+1}{mark}", key=f"{prefix}_nav_{idx}", use_container_width=True):
                        st.session_state[k_idx] = idx
                        st.rerun()
