"""Mesin Antarmuka Ujian CAT BKN Interaktif dengan Timer Real-Time JS, Analisis, Visualisasi & Rekomendasi Materi."""

import time
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from config_regulasi import PASSING_GRADE_SKD, SKOR_MAKSIMAL_SKD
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


def parse_bobot_tkp(bobot_raw: str, huruf_jawab: str, kunci: str) -> int:
    """Membaca bobot TKP (5,4,3,2,1) dari kolom Bobot_nilai (format 'A:5,B:4,...' atau '5,4,3,2,1')."""
    opsi_order = ["A", "B", "C", "D", "E"]
    raw = str(bobot_raw or "").strip().upper()
    if ":" in raw:
        mapping = {}
        for pair in raw.split(","):
            if ":" in pair:
                k, v = pair.split(":", 1)
                try:
                    mapping[k.strip()] = max(1, min(5, int(v.strip())))
                except ValueError:
                    pass
        if huruf_jawab in mapping:
            return mapping[huruf_jawab]
    elif "," in raw:
        parts = [p.strip() for p in raw.split(",")]
        if len(parts) == 5 and huruf_jawab in opsi_order:
            try:
                return max(1, min(5, int(parts[opsi_order.index(huruf_jawab)])))
            except ValueError:
                pass
    if huruf_jawab == kunci:
        return 5
    if huruf_jawab in opsi_order and kunci in opsi_order:
        dist = (opsi_order.index(huruf_jawab) - opsi_order.index(kunci)) % 5
        return max(1, 5 - dist)
    return 1


def analyze_exam_results(questions: list, answers: dict) -> dict:
    """Menghitung metrik presisi per kategori dengan pembobotan resmi SKD BKN (TWK/TIU/SKB: 5/0, TKP: 1-5/0)."""
    total_q = len(questions)
    benar_total = 0
    salah_total = 0
    kosong_total = 0
    skor_total = 0

    stats = {}
    for i, item in enumerate(questions):
        kat = str(item.get("kategori", "SKD")).upper()
        if kat not in stats:
            stats[kat] = {"total": 0, "benar": 0, "salah": 0, "kosong": 0, "skor": 0}
        stats[kat]["total"] += 1

        ans = answers.get(i, "")
        kunci = str(item.get("kunci", "A")).strip().upper()
        bobot_raw = str(item.get("bobot_nilai", "5")).strip()
        if not ans:
            kosong_total += 1
            stats[kat]["kosong"] += 1
        elif kat == "TKP":
            huruf_jawab = ans[0].upper() if ans else ""
            poin = parse_bobot_tkp(bobot_raw, huruf_jawab, kunci)
            if poin == 5:
                benar_total += 1
                stats[kat]["benar"] += 1
            else:
                salah_total += 1
                stats[kat]["salah"] += 1
            stats[kat]["skor"] += poin
            skor_total += poin
        else:
            try:
                bobot_benar = int(bobot_raw) if bobot_raw.isdigit() else 5
            except ValueError:
                bobot_benar = 5
            if ans.startswith(f"{kunci}."):
                benar_total += 1
                stats[kat]["benar"] += 1
                stats[kat]["skor"] += bobot_benar
                skor_total += bobot_benar
            else:
                salah_total += 1
                stats[kat]["salah"] += 1

    rows = []
    rekomendasi = []
    for kat, d in stats.items():
        akurasi = (d["benar"] / d["total"] * 100.0) if d["total"] > 0 else 0.0
        pg = PASSING_GRADE_SKD.get(kat, 0)
        skor_maks = SKOR_MAKSIMAL_SKD.get(kat, d["total"] * 5)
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
            "Skor Maks": skor_maks,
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
    """Menampilkan antarmuka ujian bergaya CAT BKN Resmi (Header Status, Timer JS Real-Time, Panel Soal Kiri, Grid Navigasi Nomor Kanan)."""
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

    started_key = f"{session_prefix}_started"
    if started_key not in st.session_state:
        st.session_state[started_key] = False

    start_key = f"{session_prefix}_start_ts"

    # --- LAYAR TUNGGU SEBELUM UJIAN DIMULAI (WAKTU BELUM BERJALAN) ---
    if not st.session_state[started_key] and not st.session_state[done_key]:
        st.markdown(
            f"""
            <div style="background:linear-gradient(135deg, #0A192F 0%, #1E3A8A 100%); color:#FFFFFF; padding:1.6rem 1.8rem; border-radius:14px; border-left:6px solid #F59E0B; margin-bottom:1rem;">
                <div style="font-size:0.78rem; color:#FCD34D; font-weight:700; letter-spacing:0.06em;">COMPUTER ASSISTED TEST (CAT) BKN</div>
                <div style="font-size:1.35rem; font-weight:800; margin:0.25rem 0;">{title}</div>
                <div style="color:#E2E8F0; font-size:0.95rem;">
                    📋 Jumlah Soal: <b>{len(questions)} Butir</b> &nbsp;•&nbsp; ⏱️ Durasi: <b>{duration_minutes} Menit</b>
                </div>
                <div style="color:#CBD5E1; font-size:0.86rem; margin-top:0.5rem;">
                    ⏳ Waktu ujian <b>belum berjalan</b>. Klik tombol <b>Mulai Ujian</b> di bawah ini untuk membuka soal dan memulai hitung mundur.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("🚀 Mulai Ujian", type="primary", use_container_width=True, key=f"{session_prefix}_btn_start"):
            st.session_state[started_key] = True
            st.session_state[start_key] = time.time()
            st.rerun()
        return

    if start_key not in st.session_state:
        st.session_state[start_key] = time.time()

    total_seconds = max(60, int(duration_minutes) * 60)
    elapsed_seconds = int(time.time() - st.session_state[start_key])
    remaining_seconds = max(0, total_seconds - elapsed_seconds)

    # --- AUTO-LOCK & AUTO-SAVE SAAT WAKTU HABIS ---
    if remaining_seconds <= 0 and not st.session_state.get(done_key):
        analysis_auto = analyze_exam_results(questions, st.session_state[ans_key])
        user = st.session_state.get("user_info")
        uid = user.get("id") if isinstance(user, dict) else None
        save_exam_result(uid, session_prefix, analysis_auto["skor_total"])
        current_ids = [q["id"] for q in questions if isinstance(q.get("id"), int) and q["id"] > 0]
        try:
            from database import record_used_questions
            record_used_questions(uid, session_prefix, current_ids)
        except Exception:
            pass
        st.session_state[done_key] = True
        st.session_state[f"{session_prefix}_analysis"] = analysis_auto
        st.session_state[f"{session_prefix}_auto_locked"] = True

    is_locked = bool(st.session_state.get(done_key))
    total = len(questions)
    idx = max(0, min(st.session_state[idx_key], total - 1))
    q = questions[idx]
    dijawab = len(st.session_state[ans_key])
    belum = total - dijawab

    # --- HEADER STATUS BERGAYA CAT BKN RESMI ---
    st.markdown(
        f"""
        <div style="background:linear-gradient(90deg, #0A192F 0%, #1E3A8A 100%); color:#FFFFFF; padding:0.9rem 1.25rem; border-radius:10px 10px 0 0; border-bottom:2px solid #F59E0B;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <div style="font-size:0.75rem; color:#FCD34D; font-weight:700; letter-spacing:0.05em;">COMPUTER ASSISTED TEST (CAT) BKN</div>
                    <div style="font-size:1.15rem; font-weight:800;">{title}</div>
                </div>
                <div style="display:flex; gap:1rem; font-size:0.88rem;">
                    <span>📋 Total: <b>{total}</b></span>
                    <span style="color:#6EE7B7;">✅ Dijawab: <b>{dijawab}</b></span>
                    <span style="color:#FCA5A5;">⏳ Belum: <b>{belum}</b></span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- TIMER HITUNG MUNDUR WAKTU NYATA (JAVASCRIPT) ---
    is_done = "true" if st.session_state.get(done_key) else "false"
    components.html(
        f"""
        <div style="background:#0F172A; color:#F8FAFC; padding:0.55rem 1.2rem; border-radius:0 0 10px 10px; font-family:'Inter', system-ui, sans-serif; display:flex; justify-content:space-between; align-items:center; border-top:1px solid #334155;">
            <span style="font-size:0.85rem; color:#CBD5E1; font-weight:600;">⏱️ SISA WAKTU UJIAN (REAL-TIME):</span>
            <span id="cat-timer-{session_prefix}" style="font-size:1.2rem; font-weight:800; color:#FDE68A; letter-spacing:0.08em;">--:--:--</span>
        </div>
        <script>
        (function() {{
            let remaining = {remaining_seconds};
            const isDone = {is_done};
            const el = document.getElementById("cat-timer-{session_prefix}");
            function renderTime(sec) {{
                const h = Math.floor(sec / 3600);
                const m = Math.floor((sec % 3600) / 60);
                const s = sec % 60;
                const fmt = (n) => String(n).padStart(2, '0');
                el.textContent = fmt(h) + ":" + fmt(m) + ":" + fmt(s);
                if (sec <= 300) {{
                    el.style.color = "#F87171";
                }}
            }}
            if (isDone) {{
                el.textContent = "SELESAI";
                el.style.color = "#34D399";
                return;
            }}
            renderTime(remaining);
            const interval = setInterval(function() {{
                if (remaining <= 0) {{
                    clearInterval(interval);
                    el.textContent = "00:00:00 (WAKTU HABIS)";
                    el.style.color = "#F87171";
                    return;
                }}
                remaining -= 1;
                renderTime(remaining);
            }}, 1000);
        }})();
        </script>
        """,
        height=52,
    )

    # --- TATA LETAK 2 KOLOM: KIRI (SOAL) | KANAN (NAVIGASI NOMOR SOAL) ---
    col_soal, col_nav = st.columns([3.1, 1.3], gap="large")

    with col_soal:
        st.markdown(
            f"""
            <div style="background:#F8FAFC; border:1px solid #CBD5E1; border-left:5px solid #4F46E5; padding:0.7rem 1rem; border-radius:8px; margin-bottom:0.8rem;">
                <b>SOAL NO. {idx + 1}</b> &nbsp;|&nbsp; Kategori: <b>{q.get('kategori', 'SKD')}</b> &nbsp;|&nbsp; Tingkat: <b>{q.get('tingkat_kesulitan', 'Basic / Standard')}</b> &nbsp;|&nbsp; Bobot: <b>{q.get('bobot_nilai', '5')}</b>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(f"#### {q['pertanyaan']}")
        img_path = str(q.get("gambar_pertanyaan") or "").strip()
        if img_path:
            import os as _os_img
            full_img = img_path if (img_path.startswith("http") or _os_img.path.isabs(img_path)) else _os_img.path.join(_os_img.path.dirname(_os_img.path.abspath(__file__)), img_path)
            if img_path.startswith("http") or _os_img.path.exists(full_img):
                st.image(full_img if not img_path.startswith("http") else img_path, caption=f"Gambar Soal No. {idx + 1}", use_container_width=True)

        prev_ans = st.session_state[ans_key].get(idx)
        opsi_list = q["opsi"]
        default_index = opsi_list.index(prev_ans) if prev_ans in opsi_list else None

        pilihan = st.radio(
            "Pilih salah satu jawaban yang paling tepat:",
            opsi_list,
            index=default_index,
            key=f"{session_prefix}_radio_{idx}",
            disabled=is_locked,
        )
        if not is_locked and pilihan is not None:
            st.session_state[ans_key][idx] = pilihan

        if is_locked:
            st.warning("🔒 Soal sudah terkunci karena ujian telah selesai / waktu habis. Klik **🔄 Mulai Try Out Baru** untuk memulai sesi baru dengan soal yang berbeda.")

        st.markdown("---")
        b_prev, b_save, b_skip = st.columns([1.1, 1.6, 1.3])
        with b_prev:
            if st.button("⬅️ Sebelumnya", disabled=(idx == 0 or is_locked), use_container_width=True, key=f"{session_prefix}_prev"):
                st.session_state[idx_key] = max(0, idx - 1)
                st.rerun()
        with b_save:
            if st.button("💾 Simpan & Lanjutkan", type="primary", disabled=is_locked, use_container_width=True, key=f"{session_prefix}_next"):
                if idx < total - 1:
                    st.session_state[idx_key] = idx + 1
                st.rerun()
        with b_skip:
            if st.button("⏭️ Lewati Soal Ini", disabled=(idx == total - 1 or is_locked), use_container_width=True, key=f"{session_prefix}_skip"):
                st.session_state[idx_key] = min(total - 1, idx + 1)
                st.rerun()

    with col_nav:
        st.markdown("##### 🗂️ Navigasi Nomor Soal")
        st.caption("🟩 Dijawab  •  ⬜ Belum  •  🟦 Aktif")
        cols_per_row = 5
        for start in range(0, total, cols_per_row):
            grid_cols = st.columns(cols_per_row)
            for offset in range(cols_per_row):
                q_num = start + offset
                if q_num < total:
                    with grid_cols[offset]:
                        if q_num == idx:
                            label = f"🟦 {q_num + 1}"
                        elif q_num in st.session_state[ans_key]:
                            label = f"🟩 {q_num + 1}"
                        else:
                            label = f"{q_num + 1}"
                        if st.button(label, key=f"{session_prefix}_nav_{q_num}", disabled=is_locked, use_container_width=True):
                            st.session_state[idx_key] = q_num
                            st.rerun()

        st.markdown("---")
        if st.button("✅ Selesai Ujian & Simpan Skor", type="primary", disabled=is_locked, use_container_width=True, key=f"{session_prefix}_finish"):
            analysis = analyze_exam_results(questions, st.session_state[ans_key])
            user = st.session_state.get("user_info")
            uid = user.get("id") if isinstance(user, dict) else None
            save_exam_result(uid, session_prefix, analysis["skor_total"])
            current_ids = [q["id"] for q in questions if isinstance(q.get("id"), int) and q["id"] > 0]
            try:
                from database import record_used_questions
                record_used_questions(uid, session_prefix, current_ids)
            except Exception:
                pass
            st.session_state[done_key] = True
            st.session_state[f"{session_prefix}_analysis"] = analysis
            st.rerun()

    if st.session_state.get(done_key):
        analysis = st.session_state.get(f"{session_prefix}_analysis")
        if analysis is None:
            analysis = analyze_exam_results(questions, st.session_state[ans_key])
            st.session_state[f"{session_prefix}_analysis"] = analysis
        if st.session_state.get(f"{session_prefix}_auto_locked"):
            st.error("⏰ **Waktu ujian telah habis!** Soal otomatis dikunci dan skor Anda telah tersimpan ke database.")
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

        # --- PEMBAHASAN / PENJELASAN JAWABAN BENAR ---
        with st.expander("📖 Pembahasan & Penjelasan Jawaban Benar", expanded=False):
            for i, item in enumerate(questions):
                user_ans = st.session_state[ans_key].get(i, "Belum dijawab")
                is_right = user_ans.startswith(f"{item['kunci']}.")
                status_icon = "✅" if is_right else "❌"
                st.markdown(f"**{status_icon} Soal {i + 1} ({item.get('kategori', 'SKD')})** — {item['pertanyaan']}")
                st.caption(f"Jawaban Anda: **{user_ans}** | Kunci Benar: **{item['kunci']}** | Bobot Nilai: **{item.get('bobot_nilai', '5')}**")
                st.info(f"💡 **Penjelasan:** {item.get('penjelasan') or 'Pembahasan belum ditambahkan.'}")

        st.markdown("---")
        quota_exhausted = False
        user_ctx = st.session_state.get("user_info")
        if isinstance(user_ctx, dict) and session_prefix not in ("kilat_publik", "kilat_member"):
            try:
                from database import count_user_completed_tryouts, get_paket_detail
                pkt_info = get_paket_detail(session_prefix)
                kuota_max = int(pkt_info.get("jumlah_tryout", 1))
                sudah_dipakai = count_user_completed_tryouts(user_ctx.get("id"), session_prefix)
                if sudah_dipakai >= kuota_max:
                    quota_exhausted = True
            except Exception:
                pass

        if quota_exhausted:
            st.error("🔒 **Kuota Try Out Anda telah habis.** Anda tidak dapat memulai Try Out baru pada paket ini. Silakan hubungi Admin untuk perpanjangan atau upgrade paket.")
        elif st.button("🔄 Mulai Try Out Baru", type="primary", use_container_width=True, key=f"{session_prefix}_restart"):
            prev_ids_key = f"{session_prefix}_used_ids"
            existing_ids = set(st.session_state.get(prev_ids_key, []))
            current_ids = {q["id"] for q in questions if isinstance(q.get("id"), int) and q["id"] > 0}
            st.session_state[prev_ids_key] = list(existing_ids.union(current_ids))
            st.session_state.pop(f"{session_prefix}_active_questions", None)
            st.session_state[ans_key] = {}
            st.session_state[idx_key] = 0
            st.session_state[done_key] = False
            st.session_state[started_key] = True
            st.session_state.pop(f"{session_prefix}_auto_locked", None)
            st.session_state[start_key] = time.time()
            st.session_state.pop(f"{session_prefix}_analysis", None)
            st.rerun()
