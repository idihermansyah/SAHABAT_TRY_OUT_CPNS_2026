# -*- coding: utf-8 -*-
"""Panel Admin & Operator: 6 Tab CRUD Seragam (Tambah, Edit, Hapus, Cari, Ceklis, Ceklis All, Hapus Semua)."""

import pandas as pd
import streamlit as st

from config_regulasi import KATEGORI_SOAL_LIST, TINGKAT_KESULITAN_LIST
from database import commit_and_close, get_db_connection, safe_read_sql, save_question_image


def _render_crud_table(key_prefix: str, df: pd.DataFrame, id_col: str = "id"):
    """Helper seragam: Pencarian, Ceklis per baris, Ceklis All, dan pengembalian ID terpilih."""
    q = st.text_input("🔍 Pencarian", key=f"{key_prefix}_search", placeholder="Ketik kata kunci...")
    filtered = df.copy()
    if q and not filtered.empty:
        mask = filtered.astype(str).apply(lambda r: r.str.contains(q, case=False, na=False).any(), axis=1)
        filtered = filtered[mask]

    c1, _ = st.columns([1, 5])
    if c1.button("☑️ Ceklis All", key=f"{key_prefix}_check_all"):
        st.session_state[f"{key_prefix}_all"] = not st.session_state.get(f"{key_prefix}_all", False)

    if filtered.empty:
        st.info("Tidak ada data ditemukan.")
        return []

    filtered.insert(0, "Pilih", st.session_state.get(f"{key_prefix}_all", False))
    edited = st.data_editor(filtered, key=f"{key_prefix}_editor", use_container_width=True, hide_index=True)
    return edited[edited["Pilih"] == True][id_col].tolist()


def render_admin_panel() -> None:
    """Merender seluruh 6 Tab Manajemen Panel Admin & Operator."""
    st.markdown("## 🛡️ Panel Admin & Operator")
    tabs = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "💳 Pembayaran & Verifikasi",
        "⚙️ Data Induk Sistem",
    ])

    # 1. VERIFIKASI & DATA MEMBER
    with tabs[0]:
        conn = get_db_connection()
        df_m = pd.read_sql_query("SELECT id, nama, email, no_wa, role, paket_pilihan, status_verifikasi FROM users ORDER BY id DESC", conn)
        conn.close()
        selected_ids = _render_crud_table("adm_mem", df_m)
        b1, b2, b3 = st.columns(3)
        if b1.button("✅ Verifikasi Terpilih", key="adm_mem_ver") and selected_ids:
            conn = get_db_connection()
            conn.executemany("UPDATE users SET status_verifikasi='Aktif' WHERE id=?", [(i,) for i in selected_ids])
            commit_and_close(conn)
            st.rerun()
        if b2.button("🗑️ Hapus Terpilih", key="adm_mem_del") and selected_ids:
            conn = get_db_connection()
            conn.executemany("DELETE FROM users WHERE id=? AND role!='Admin'", [(i,) for i in selected_ids])
            commit_and_close(conn)
            st.rerun()
        if b3.button("🔥 Hapus Semua Member", key="adm_mem_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM users WHERE role!='Admin'")
            commit_and_close(conn)
            st.rerun()

        edit_mem = df_m[df_m["id"] == selected_ids[0]].iloc[0] if len(selected_ids) == 1 else None
        mem_form_key = f"form_adm_mem_{int(edit_mem['id'])}" if edit_mem is not None else "form_adm_mem_new"
        with st.expander("➕ Tambah / ✏️ Edit Member", expanded=(edit_mem is not None)):
            if edit_mem is not None:
                st.info(f"Mode Edit Member ID #{int(edit_mem['id'])} — {edit_mem['nama']}")
            with st.form(mem_form_key):
                m_nama = st.text_input("Nama Lengkap", value=str(edit_mem["nama"]) if edit_mem is not None else "")
                m_email = st.text_input("Email", value=str(edit_mem["email"]) if edit_mem is not None else "")
                m_wa = st.text_input("No. WhatsApp", value=str(edit_mem["no_wa"]) if edit_mem is not None else "")
                m_pass = st.text_input("Password", value="cpns2026", help="Isi password baru atau biarkan saat edit")
                idx_pkt = TINGKAT_KESULITAN_LIST.index(edit_mem["paket_pilihan"]) if edit_mem is not None and edit_mem["paket_pilihan"] in TINGKAT_KESULITAN_LIST else 0
                m_paket = st.selectbox("Paket Pilihan", TINGKAT_KESULITAN_LIST, index=idx_pkt)
                st_opts = ["Aktif", "Menunggu Verifikasi"]
                idx_st = st_opts.index(edit_mem["status_verifikasi"]) if edit_mem is not None and edit_mem["status_verifikasi"] in st_opts else 0
                m_status = st.selectbox("Status", st_opts, index=idx_st)
                if st.form_submit_button("💾 Simpan Perubahan Member" if edit_mem is not None else "💾 Tambah Member"):
                    conn = get_db_connection()
                    if edit_mem is not None:
                        conn.execute(
                            "UPDATE users SET nama=?, email=?, no_wa=?, password=?, paket_pilihan=?, status_verifikasi=? WHERE id=?",
                            (m_nama.strip(), m_email.strip().lower(), m_wa.strip(), m_pass.strip(), m_paket, m_status, int(edit_mem["id"])),
                        )
                    else:
                        conn.execute(
                            "INSERT OR REPLACE INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi) VALUES (?,?,?,?, 'Member', ?, ?)",
                            (m_nama.strip(), m_email.strip().lower(), m_wa.strip(), m_pass.strip(), m_paket, m_status),
                        )
                    commit_and_close(conn)
                    st.success("Data member berhasil disimpan.")
                    st.rerun()

    # 2. PENGATURAN PAKET TRY OUT
    with tabs[1]:
        conn = get_db_connection()
        df_p = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id DESC", conn)
        conn.close()
        sel_p = _render_crud_table("adm_pkt", df_p)
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Terpilih", key="adm_pkt_del") and sel_p:
            conn = get_db_connection()
            conn.executemany("DELETE FROM paket_tryout WHERE id=?", [(i,) for i in sel_p])
            commit_and_close(conn)
            st.rerun()
        if c2.button("🔥 Hapus Semua Paket", key="adm_pkt_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM paket_tryout")
            commit_and_close(conn)
            st.rerun()

        edit_pkt = df_p[df_p["id"] == sel_p[0]].iloc[0] if len(sel_p) == 1 else None
        pkt_form_key = f"form_adm_pkt_{int(edit_pkt['id'])}" if edit_pkt is not None else "form_adm_pkt_new"
        with st.expander("➕ Tambah / ✏️ Edit Paket Try Out", expanded=(edit_pkt is not None)):
            if edit_pkt is not None:
                st.info(f"Mode Edit Paket ID #{int(edit_pkt['id'])} — {edit_pkt['nama_paket']}")
            with st.form(pkt_form_key):
                kode = st.text_input("Kode Paket", value=str(edit_pkt["kode_paket"]) if edit_pkt is not None else "PKT-BARU")
                nama = st.text_input("Nama Paket", value=str(edit_pkt["nama_paket"]) if edit_pkt is not None else "")
                idx_tkt = TINGKAT_KESULITAN_LIST.index(edit_pkt["tingkat_kesulitan"]) if edit_pkt is not None and edit_pkt["tingkat_kesulitan"] in TINGKAT_KESULITAN_LIST else 0
                tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_KESULITAN_LIST, index=idx_tkt)
                jml_to = st.number_input("Jumlah Try Out", min_value=1, value=int(edit_pkt["jumlah_tryout"]) if edit_pkt is not None else 3)
                jml_soal = st.number_input("Jumlah Soal", min_value=10, value=int(edit_pkt["jumlah_soal"]) if edit_pkt is not None else 110)
                dur = st.number_input("Durasi (Menit)", min_value=10, value=int(edit_pkt["durasi_menit"]) if edit_pkt is not None else 100)
                harga = st.number_input("Harga (Rp)", min_value=0, value=int(edit_pkt["harga"]) if edit_pkt is not None else 49000)
                desk = st.text_area("Deskripsi", value=str(edit_pkt["deskripsi"]) if edit_pkt is not None else "")
                if st.form_submit_button("💾 Simpan Perubahan Paket" if edit_pkt is not None else "💾 Tambah Paket"):
                    conn = get_db_connection()
                    if edit_pkt is not None:
                        conn.execute(
                            "UPDATE paket_tryout SET kode_paket=?, nama_paket=?, tingkat_kesulitan=?, jumlah_tryout=?, jumlah_soal=?, durasi_menit=?, harga=?, deskripsi=? WHERE id=?",
                            (kode.strip(), nama.strip(), tkt, int(jml_to), int(jml_soal), int(dur), int(harga), desk.strip(), int(edit_pkt["id"])),
                        )
                    else:
                        conn.execute(
                            "INSERT OR REPLACE INTO paket_tryout (kode_paket, nama_paket, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi, aktif) VALUES (?,?,?,?,?,?,?,?,1)",
                            (kode.strip(), nama.strip(), tkt, int(jml_to), int(jml_soal), int(dur), int(harga), desk.strip()),
                        )
                    commit_and_close(conn)
                    st.rerun()

    # 3. BANK SOAL & IMPOR EXCEL (DENGAN TEMPLATE CSV & UPLOAD GAMBAR BLOB)
    with tabs[2]:
        tpl_df = pd.DataFrame([{
            "Pilihan Paket": "Paket Premium",
            "kategori": "TWK",
            "tingkat_kesulitan": "Basic / Standard",
            "pertanyaan": "Contoh pertanyaan?",
            "Upload_Gambar_Pertanyaan": "",
            "opsi_a": "Opsi A",
            "Gambar_opsi_a": "",
            "opsi_b": "Opsi B",
            "Gambar_opsi_b": "",
            "opsi_c": "Opsi C",
            "Gambar_opsi_c": "",
            "opsi_d": "Opsi D",
            "Gambar_opsi_d": "",
            "opsi_e": "Opsi E",
            "Gambar_opsi_e": "",
            "kunci": "A",
            "Bobot_nilai": "5",
            "penjelasan": "Pembahasan contoh.",
            "Gambar_opsi_penjelasan": "",
        }])
        st.download_button(
            "📥 Download Template Bank Soal (CSV/Excel)",
            data=tpl_df.to_csv(index=False).encode("utf-8"),
            file_name="template_bank_soal_cpns_2026.csv",
            mime="text/csv",
        )

        uploaded_xls = st.file_uploader("Impor Bank Soal (.csv / .xlsx)", type=["csv", "xlsx"])
        if uploaded_xls and st.button("⬆️ Proses Impor Soal"):
            import os
            import re
            from pathlib import Path

            df_imp = pd.read_csv(uploaded_xls) if uploaded_xls.name.endswith(".csv") else pd.read_excel(uploaded_xls)
            # Normalisasi kolom case-insensitive
            df_imp.columns = [str(c).strip().lower() for c in df_imp.columns]

            # Lokasi folder gambar default di Google Drive
            IMG_DIR = Path("/content/drive/MyDrive/Try Out CPNS PGA/Bank Soal/Bank Gambar")

            def _resolve_img_ref(val) -> str:
                if val is None or str(val).strip() in ("", "nan", "None"):
                    return ""
                s = str(val).strip()
                if s.startswith("dbmedia://"):
                    return s
                p = IMG_DIR / s
                if p.exists() and p.is_file():
                    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
                    return save_question_image(p.read_bytes(), p.name, mime)
                return s

            def _parse_bobot_tkp(bobot_str: str, kunci_v: str, row_obj):
                s_a = int(row_obj.get("skor_a", 0) or 0)
                s_b = int(row_obj.get("skor_b", 0) or 0)
                s_c = int(row_obj.get("skor_c", 0) or 0)
                s_d = int(row_obj.get("skor_d", 0) or 0)
                s_e = int(row_obj.get("skor_e", 0) or 0)
                raw = str(bobot_str or "").strip()
                if ":" in raw:
                    # Format TKP: A:2,B:5,C:3,D:1,E:2
                    for part in raw.split(","):
                        m = re.match(r"([A-Ea-e])\s*:\s*(\d+)", part.strip())
                        if m:
                            huruf, nilai = m.group(1).upper(), int(m.group(2))
                            if huruf == "A": s_a = nilai
                            elif huruf == "B": s_b = nilai
                            elif huruf == "C": s_c = nilai
                            elif huruf == "D": s_d = nilai
                            elif huruf == "E": s_e = nilai
                elif raw.isdigit():
                    b_int = int(raw)
                    if kunci_v == "A": s_a = b_int
                    elif kunci_v == "B": s_b = b_int
                    elif kunci_v == "C": s_c = b_int
                    elif kunci_v == "D": s_d = b_int
                    elif kunci_v == "E": s_e = b_int
                return s_a, s_b, s_c, s_d, s_e

            conn = get_db_connection()
            for _, row in df_imp.iterrows():
                kunci_val = str(row.get("kunci", row.get("kunci_jawaban", "A"))).upper().strip()
                bobot_raw = str(row.get("bobot_nilai", "")).strip()
                skor_a, skor_b, skor_c, skor_d, skor_e = _parse_bobot_tkp(bobot_raw, kunci_val, row)

                conn.execute(
                    """
                    INSERT INTO bank_soal (
                        kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                        opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                        gambar_a, gambar_b, gambar_c, gambar_d, gambar_e,
                        kunci_jawaban, skor_a, skor_b, skor_c, skor_d, skor_e,
                        pembahasan, gambar_pembahasan
                    )
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        str(row.get("kategori", "TWK")).upper(),
                        str(row.get("tingkat_kesulitan", "Basic / Standard")),
                        str(row.get("pertanyaan", "")),
                        _resolve_img_ref(row.get("upload_gambar_pertanyaan", row.get("gambar_pertanyaan", ""))),
                        str(row.get("opsi_a", "")), str(row.get("opsi_b", "")), str(row.get("opsi_c", "")),
                        str(row.get("opsi_d", "")), str(row.get("opsi_e", "")),
                        _resolve_img_ref(row.get("gambar_opsi_a", row.get("gambar_a", ""))),
                        _resolve_img_ref(row.get("gambar_opsi_b", row.get("gambar_b", ""))),
                        _resolve_img_ref(row.get("gambar_opsi_c", row.get("gambar_c", ""))),
                        _resolve_img_ref(row.get("gambar_opsi_d", row.get("gambar_d", ""))),
                        _resolve_img_ref(row.get("gambar_opsi_e", row.get("gambar_e", ""))),
                        kunci_val,
                        skor_a, skor_b, skor_c, skor_d, skor_e,
                        str(row.get("penjelasan", row.get("pembahasan", "")) or ""),
                        _resolve_img_ref(row.get("gambar_opsi_penjelasan", row.get("gambar_pembahasan", ""))),
                    ),
                )
            commit_and_close(conn)
            st.success(f"Berhasil mengimpor {len(df_imp)} soal beserta gambar BLOB!")
            st.rerun()

        conn = get_db_connection()
        df_s = safe_read_sql("SELECT id, kategori, tingkat_kesulitan, pertanyaan, kunci_jawaban FROM bank_soal ORDER BY id DESC", conn)
        conn.close()
        sel_s = _render_crud_table("adm_soal", df_s)
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Terpilih", key="adm_soal_del") and sel_s:
            conn = get_db_connection()
            conn.executemany("DELETE FROM bank_soal WHERE id=?", [(i,) for i in sel_s])
            commit_and_close(conn)
            st.rerun()
        if c2.button("🔥 Hapus Semua Soal", key="adm_soal_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM bank_soal")
            commit_and_close(conn)
            st.rerun()

        edit_soal = None
        if len(sel_s) == 1:
            conn = get_db_connection()
            row_es = conn.execute("SELECT * FROM bank_soal WHERE id=?", (int(sel_s[0]),)).fetchone()
            conn.close()
            if row_es:
                edit_soal = dict(row_es)

        soal_form_key = f"form_adm_soal_{edit_soal['id']}" if edit_soal is not None else "form_adm_soal_new"
        with st.expander("➕ Tambah / ✏️ Edit Soal Manual (Support Upload Gambar Pertanyaan, Opsi A–E & Penjelasan BLOB)", expanded=(edit_soal is not None)):
            if edit_soal is not None:
                st.info(f"Mode Edit Soal ID #{edit_soal['id']} — Ubah data di bawah lalu klik **Simpan Perubahan Soal**.")
            with st.form(soal_form_key):
                idx_kat = KATEGORI_SOAL_LIST.index(edit_soal["kategori"]) if edit_soal and edit_soal.get("kategori") in KATEGORI_SOAL_LIST else 0
                kat = st.selectbox("Kategori", KATEGORI_SOAL_LIST, index=idx_kat)
                idx_tkt = TINGKAT_KESULITAN_LIST.index(edit_soal["tingkat_kesulitan"]) if edit_soal and edit_soal.get("tingkat_kesulitan") in TINGKAT_KESULITAN_LIST else 0
                tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_KESULITAN_LIST, index=idx_tkt)
                pert = st.text_area("Pertanyaan", value=str(edit_soal.get("pertanyaan", "")) if edit_soal else "")
                f_q = st.file_uploader("Upload Gambar Pertanyaan (kosongkan jika tidak mengubah gambar)", type=["png", "jpg", "jpeg"])

                oa = st.text_input("Opsi A", value=str(edit_soal.get("opsi_a", "")) if edit_soal else "")
                f_a = st.file_uploader("Gambar Opsi A", type=["png", "jpg", "jpeg"])
                ob = st.text_input("Opsi B", value=str(edit_soal.get("opsi_b", "")) if edit_soal else "")
                f_b = st.file_uploader("Gambar Opsi B", type=["png", "jpg", "jpeg"])
                oc = st.text_input("Opsi C", value=str(edit_soal.get("opsi_c", "")) if edit_soal else "")
                f_c = st.file_uploader("Gambar Opsi C", type=["png", "jpg", "jpeg"])
                od = st.text_input("Opsi D", value=str(edit_soal.get("opsi_d", "")) if edit_soal else "")
                f_d = st.file_uploader("Gambar Opsi D", type=["png", "jpg", "jpeg"])
                oe = st.text_input("Opsi E", value=str(edit_soal.get("opsi_e", "")) if edit_soal else "")
                f_e = st.file_uploader("Gambar Opsi E", type=["png", "jpg", "jpeg"])

                opsi_kunci = ["A", "B", "C", "D", "E"]
                idx_kunci = opsi_kunci.index(str(edit_soal.get("kunci_jawaban", "A")).upper()) if edit_soal and str(edit_soal.get("kunci_jawaban", "A")).upper() in opsi_kunci else 0
                kunci = st.selectbox("Kunci", opsi_kunci, index=idx_kunci)
                bobot_default = int(edit_soal.get(f"skor_{opsi_kunci[idx_kunci].lower()}", 5) or 5) if edit_soal else 5
                bobot_nilai = st.number_input("Bobot_nilai", min_value=0, max_value=5, value=bobot_default)
                pemb = st.text_area("Penjelasan Jawaban Benar", value=str(edit_soal.get("pembahasan", "")) if edit_soal else "")
                f_p = st.file_uploader("Gambar Penjelasan Jawaban Benar", type=["png", "jpg", "jpeg"])

                if st.form_submit_button("💾 Simpan Perubahan Soal" if edit_soal is not None else "💾 Simpan Soal"):
                    g_q = save_question_image(f_q.read(), f_q.name, f_q.type) if f_q else (edit_soal.get("gambar_pertanyaan", "") if edit_soal else "")
                    g_a = save_question_image(f_a.read(), f_a.name, f_a.type) if f_a else (edit_soal.get("gambar_a", "") if edit_soal else "")
                    g_b = save_question_image(f_b.read(), f_b.name, f_b.type) if f_b else (edit_soal.get("gambar_b", "") if edit_soal else "")
                    g_c = save_question_image(f_c.read(), f_c.name, f_c.type) if f_c else (edit_soal.get("gambar_c", "") if edit_soal else "")
                    g_d = save_question_image(f_d.read(), f_d.name, f_d.type) if f_d else (edit_soal.get("gambar_d", "") if edit_soal else "")
                    g_e = save_question_image(f_e.read(), f_e.name, f_e.type) if f_e else (edit_soal.get("gambar_e", "") if edit_soal else "")
                    g_p = save_question_image(f_p.read(), f_p.name, f_p.type) if f_p else (edit_soal.get("gambar_pembahasan", "") if edit_soal else "")

                    sa = bobot_nilai if kunci == "A" else (int(edit_soal.get("skor_a", 0) or 0) if edit_soal and kat == "TKP" else 0)
                    sb = bobot_nilai if kunci == "B" else (int(edit_soal.get("skor_b", 0) or 0) if edit_soal and kat == "TKP" else 0)
                    sc = bobot_nilai if kunci == "C" else (int(edit_soal.get("skor_c", 0) or 0) if edit_soal and kat == "TKP" else 0)
                    sd = bobot_nilai if kunci == "D" else (int(edit_soal.get("skor_d", 0) or 0) if edit_soal and kat == "TKP" else 0)
                    se = bobot_nilai if kunci == "E" else (int(edit_soal.get("skor_e", 0) or 0) if edit_soal and kat == "TKP" else 0)

                    conn = get_db_connection()
                    if edit_soal is not None:
                        conn.execute(
                            """
                            UPDATE bank_soal SET
                                kategori=?, tingkat_kesulitan=?, pertanyaan=?, gambar_pertanyaan=?,
                                opsi_a=?, opsi_b=?, opsi_c=?, opsi_d=?, opsi_e=?,
                                gambar_a=?, gambar_b=?, gambar_c=?, gambar_d=?, gambar_e=?,
                                kunci_jawaban=?, skor_a=?, skor_b=?, skor_c=?, skor_d=?, skor_e=?,
                                pembahasan=?, gambar_pembahasan=?
                            WHERE id=?
                            """,
                            (kat, tkt, pert, g_q, oa, ob, oc, od, oe, g_a, g_b, g_c, g_d, g_e, kunci, sa, sb, sc, sd, se, pemb, g_p, int(edit_soal["id"])),
                        )
                        st.success(f"Soal ID #{edit_soal['id']} berhasil diperbarui!")
                    else:
                        conn.execute(
                            """
                            INSERT INTO bank_soal (
                                kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                                gambar_a, gambar_b, gambar_c, gambar_d, gambar_e,
                                kunci_jawaban, skor_a, skor_b, skor_c, skor_d, skor_e,
                                pembahasan, gambar_pembahasan
                            )
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                            """,
                            (kat, tkt, pert, g_q, oa, ob, oc, od, oe, g_a, g_b, g_c, g_d, g_e, kunci, sa, sb, sc, sd, se, pemb, g_p),
                        )
                        st.success("Soal dan seluruh gambar berhasil disimpan ke database!")
                    commit_and_close(conn)
                    st.rerun()

    # 4. BERITA & PENGUMUMAN
    with tabs[3]:
        conn = get_db_connection()
        df_b = safe_read_sql("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn)
        conn.close()
        sel_b = _render_crud_table("adm_news", df_b)
        b1, b2 = st.columns(2)
        if b1.button("🗑️ Hapus Terpilih", key="adm_news_del") and sel_b:
            conn = get_db_connection()
            conn.executemany("DELETE FROM berita_pengumuman WHERE id=?", [(i,) for i in sel_b])
            commit_and_close(conn)
            st.rerun()
        if b2.button("🔥 Hapus Semua Berita", key="adm_news_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM berita_pengumuman")
            commit_and_close(conn)
            st.rerun()

        edit_b = df_b[df_b["id"] == sel_b[0]].iloc[0] if len(sel_b) == 1 else None
        news_form_key = f"form_adm_news_{int(edit_b['id'])}" if edit_b is not None else "form_adm_news_new"
        with st.expander("➕ Tambah / ✏️ Edit Berita & Pengumuman", expanded=(edit_b is not None)):
            if edit_b is not None:
                st.info(f"Mode Edit Berita ID #{int(edit_b['id'])} — {edit_b['judul']}")
            with st.form(news_form_key):
                tipe_opts = ["Berita", "Pengumuman"]
                idx_tp = tipe_opts.index(edit_b["tipe"]) if edit_b is not None and edit_b["tipe"] in tipe_opts else 0
                b_tipe = st.selectbox("Tipe", tipe_opts, index=idx_tp)
                b_judul = st.text_input("Judul", value=str(edit_b["judul"]) if edit_b is not None else "")
                b_isi = st.text_area("Isi Konten", value=str(edit_b["isi"]) if edit_b is not None else "")
                st_opts = ["Publik", "Draft"]
                idx_st = st_opts.index(edit_b["status"]) if edit_b is not None and edit_b["status"] in st_opts else 0
                b_status = st.selectbox("Status", st_opts, index=idx_st)
                if st.form_submit_button("💾 Simpan Perubahan Berita" if edit_b is not None else "💾 Tambah Berita"):
                    conn = get_db_connection()
                    if edit_b is not None:
                        conn.execute(
                            "UPDATE berita_pengumuman SET tipe=?, judul=?, isi=?, status=? WHERE id=?",
                            (b_tipe, b_judul.strip(), b_isi.strip(), b_status, int(edit_b["id"])),
                        )
                    else:
                        conn.execute(
                            "INSERT INTO berita_pengumuman (tipe, judul, isi, status) VALUES (?,?,?,?)",
                            (b_tipe, b_judul.strip(), b_isi.strip(), b_status),
                        )
                    commit_and_close(conn)
                    st.success("Berita/pengumuman berhasil disimpan.")
                    st.rerun()

    # 5. PEMBAYARAN & VERIFIKASI
    with tabs[4]:
        conn = get_db_connection()
        df_pay = safe_read_sql(
            """
            SELECT p.id, u.nama, u.email, pk.nama_paket, p.nominal, p.status, p.user_id, p.paket_id, pk.jumlah_tryout
            FROM pesanan_paket p
            JOIN users u ON u.id = p.user_id
            JOIN paket_tryout pk ON pk.id = p.paket_id
            ORDER BY p.id DESC
            """,
            conn,
        )
        conn.close()
        sel_pay = _render_crud_table("adm_pay", df_pay)
        b1, b2, b3 = st.columns(3)
        if b1.button("✅ Verifikasi & Aktifkan Paket", key="adm_pay_ver") and sel_pay:
            conn = get_db_connection()
            for pid in sel_pay:
                row = conn.execute("SELECT user_id, paket_id FROM pesanan_paket WHERE id=?", (pid,)).fetchone()
                if row:
                    pkt = conn.execute("SELECT jumlah_tryout FROM paket_tryout WHERE id=?", (row["paket_id"],)).fetchone()
                    kuota = pkt["jumlah_tryout"] if pkt else 1
                    conn.execute("UPDATE pesanan_paket SET status='Terverifikasi' WHERE id=?", (pid,))
                    conn.execute(
                        "INSERT INTO member_paket_aktif (user_id, paket_id, kuota_total, kuota_terpakai, status) VALUES (?,?,?,0,'Aktif')",
                        (row["user_id"], row["paket_id"], kuota),
                    )
            commit_and_close(conn)
            st.rerun()
        if b2.button("🗑️ Hapus Terpilih", key="adm_pay_del") and sel_pay:
            conn = get_db_connection()
            conn.executemany("DELETE FROM pesanan_paket WHERE id=?", [(i,) for i in sel_pay])
            commit_and_close(conn)
            st.rerun()
        if b3.button("🔥 Hapus Semua Pesanan", key="adm_pay_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM pesanan_paket")
            commit_and_close(conn)
            st.rerun()

        edit_pay = df_pay[df_pay["id"] == sel_pay[0]].iloc[0] if len(sel_pay) == 1 else None
        pay_form_key = f"form_adm_pay_{int(edit_pay['id'])}" if edit_pay is not None else "form_adm_pay_new"
        if edit_pay is not None:
            with st.expander("✏️ Edit Pesanan / Status Pembayaran", expanded=True):
                st.info(f"Mode Edit Pesanan ID #{int(edit_pay['id'])} — {edit_pay['nama']} ({edit_pay['nama_paket']})")
                with st.form(pay_form_key):
                    p_nom = st.number_input("Nominal (Rp)", min_value=0, value=int(edit_pay["nominal"] or 0))
                    p_opts = ["Menunggu Verifikasi", "Terverifikasi", "Ditolak"]
                    idx_p = p_opts.index(edit_pay["status"]) if edit_pay["status"] in p_opts else 0
                    p_st = st.selectbox("Status Pembayaran", p_opts, index=idx_p)
                    if st.form_submit_button("💾 Simpan Perubahan Pesanan"):
                        conn = get_db_connection()
                        conn.execute(
                            "UPDATE pesanan_paket SET nominal=?, status=? WHERE id=?",
                            (int(p_nom), p_st, int(edit_pay["id"])),
                        )
                        commit_and_close(conn)
                        st.success("Data pesanan berhasil diperbarui.")
                        st.rerun()

    # 6. DATA INDUK SISTEM
    with tabs[5]:
        conn = get_db_connection()
        df_sys = pd.read_sql_query("SELECT * FROM master_settings ORDER BY id DESC", conn)
        conn.close()
        sel_sys = _render_crud_table("adm_sys", df_sys)
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Terpilih", key="adm_sys_del") and sel_sys:
            conn = get_db_connection()
            conn.executemany("DELETE FROM master_settings WHERE id=?", [(i,) for i in sel_sys])
            commit_and_close(conn)
            st.rerun()
        if c2.button("🔥 Hapus Semua Pengaturan", key="adm_sys_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM master_settings")
            commit_and_close(conn)
            st.rerun()

        with st.expander("➕ Tambah / ✏️ Edit Data Induk"):
            edit_sys = df_sys[df_sys["id"] == sel_sys[0]].iloc[0] if len(sel_sys) == 1 else None
            if edit_sys is not None:
                st.info(f"Mode Edit Kunci: {edit_sys['kunci']}")
            with st.form("form_adm_sys"):
                k = st.text_input("Kunci", value=str(edit_sys["kunci"]) if edit_sys is not None else "")
                v = st.text_input("Nilai", value=str(edit_sys["nilai"]) if edit_sys is not None else "")
                ket = st.text_input("Keterangan", value=str(edit_sys["keterangan"]) if edit_sys is not None else "")
                if st.form_submit_button("💾 Simpan Perubahan Pengaturan" if edit_sys is not None else "💾 Tambah Pengaturan"):
                    conn = get_db_connection()
                    if edit_sys is not None:
                        conn.execute("UPDATE master_settings SET kunci=?, nilai=?, keterangan=? WHERE id=?", (k.strip(), v.strip(), ket.strip(), int(edit_sys["id"])))
                    else:
                        conn.execute("INSERT OR REPLACE INTO master_settings (kunci, nilai, keterangan) VALUES (?,?,?)", (k.strip(), v.strip(), ket.strip()))
                    commit_and_close(conn)
                    st.rerun()
