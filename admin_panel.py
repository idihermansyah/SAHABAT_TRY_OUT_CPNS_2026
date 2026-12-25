# admin_panel.py — Panel Admin & Operator (6 Tab CRUD Seragam + Impor Case-Insensitive)

import pandas as pd
import streamlit as st

from config_regulasi import (
    TINGKAT_SOAL_OPTIONS,
    LABEL_RUANG_OPTIONS,
    TEMPLATE_SOAL_COLUMNS,
)
from database import (
    get_db_connection,
    commit_and_close,
    save_question_image,
)


def _crud_table_with_checkbox(df: pd.DataFrame, key_prefix: str, search_placeholder: str = "Cari data..."):
    """Menyediakan Pencarian, Ceklis per baris, dan Ceklis All yang seragam untuk semua tab."""
    c_search, c_all, c_clr = st.columns([4, 1.2, 1.2])
    q = c_search.text_input("🔍 Pencarian", placeholder=search_placeholder, key=f"{key_prefix}_q", label_visibility="collapsed")
    if c_all.button("☑️ Ceklis All", key=f"{key_prefix}_check_all", use_container_width=True):
        st.session_state[f"{key_prefix}_sel_all"] = True
    if c_clr.button("⬜ Reset", key=f"{key_prefix}_uncheck_all", use_container_width=True):
        st.session_state[f"{key_prefix}_sel_all"] = False

    view_df = df.copy()
    if q.strip():
        mask = view_df.astype(str).apply(lambda r: r.str.contains(q.strip(), case=False, na=False).any(), axis=1)
        view_df = view_df[mask]

    default_chk = bool(st.session_state.get(f"{key_prefix}_sel_all", False))
    view_df.insert(0, "Pilih", default_chk)
    edited = st.data_editor(
        view_df,
        use_container_width=True,
        hide_index=True,
        key=f"{key_prefix}_editor",
    )
    selected = edited[edited["Pilih"] == True]
    return edited, selected


def _row_val(row_lower: dict, col_name: str, default: str = "") -> str:
    return str(row_lower.get(col_name.strip().lower(), default) or default)


def render_admin_panel():
    st.markdown("## 🛡️ Panel Admin & Operator — Sahabat Try Out CPNS 2026")
    tabs = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "💳 Pembayaran & Verifikasi",
        "⚙️ Data Induk Sistem",
    ])

    # =========================================================================
    # TAB 1: VERIFIKASI & DATA MEMBER
    # =========================================================================
    with tabs[0]:
        st.subheader("👥 Verifikasi & Data Member")
        with st.expander("➕ Tambah Member Baru"):
            with st.form("adm_add_member"):
                c1, c2 = st.columns(2)
                m_nama = c1.text_input("Nama Lengkap")
                m_email = c2.text_input("Email")
                m_wa = c1.text_input("No. WhatsApp")
                m_pass = c2.text_input("Password", value="cpns2026")
                m_paket = c1.text_input("Paket Pilihan", value="Paket Gratis")
                m_status = c2.selectbox("Status Verifikasi", ["Terverifikasi", "Menunggu Verifikasi"])
                if st.form_submit_button("Simpan Member", type="primary"):
                    if m_nama.strip() and m_email.strip():
                        try:
                            conn = get_db_connection()
                            conn.execute(
                                "INSERT INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi) VALUES (?,?,?,?, 'Member', ?, ?)",
                                (m_nama.strip(), m_email.strip().lower(), m_wa.strip(), m_pass.strip(), m_paket.strip(), m_status),
                            )
                            commit_and_close(conn)
                            st.success("Member berhasil ditambahkan!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal menambah member: {e}")

        conn = get_db_connection()
        df_m = pd.read_sql_query("SELECT id, nama, email, no_wa, role, paket_pilihan, status_verifikasi, created_at FROM users ORDER BY id DESC", conn)
        conn.close()

        _, sel_m = _crud_table_with_checkbox(df_m, "adm_member", "Cari nama / email / paket...")
        b1, b2, b3, _ = st.columns(4)
        if b1.button("✅ Verifikasi Terpilih", use_container_width=True, key="btn_verif_m"):
            ids = sel_m["id"].tolist() if not sel_m.empty else []
            if ids:
                conn = get_db_connection()
                for uid in ids:
                    conn.execute("UPDATE users SET status_verifikasi='Terverifikasi' WHERE id=?", (int(uid),))
                    row_u = conn.execute("SELECT paket_pilihan FROM users WHERE id=?", (int(uid),)).fetchone()
                    if row_u:
                        pkt = conn.execute("SELECT * FROM paket_tryout WHERE nama_paket=?", (row_u["paket_pilihan"],)).fetchone()
                        if pkt:
                            conn.execute(
                                "INSERT INTO member_paket_aktif (user_id, nama_paket, tingkat_kesulitan, kuota_tryout, durasi_menit, jumlah_soal) VALUES (?, ?, ?, ?, ?, ?)",
                                (int(uid), pkt["nama_paket"], pkt["tingkat_kesulitan"], pkt["jumlah_tryout"], pkt["durasi_menit"], pkt["jumlah_soal"]),
                            )
                commit_and_close(conn)
                st.success(f"{len(ids)} member diverifikasi & paket diaktifkan!")
                st.rerun()
        if b2.button("🗑️ Hapus Terpilih", use_container_width=True, key="btn_del_m"):
            ids = [int(i) for i in sel_m["id"].tolist()] if not sel_m.empty else []
            if ids:
                conn = get_db_connection()
                conn.executemany("DELETE FROM users WHERE id=? AND role!='Admin'", [(i,) for i in ids])
                commit_and_close(conn)
                st.success("Member terpilih dihapus (akun Admin dilindungi).")
                st.rerun()
        if b3.button("🔥 Hapus Semua Member", use_container_width=True, key="btn_del_all_m"):
            conn = get_db_connection()
            conn.execute("DELETE FROM users WHERE role!='Admin'")
            commit_and_close(conn)
            st.warning("Semua akun Member dihapus.")
            st.rerun()

        if not sel_m.empty:
            edit_row = sel_m.iloc[0]
            with st.expander(f"✏️ Edit Member: {edit_row['nama']}", expanded=True):
                with st.form("adm_edit_member"):
                    en = st.text_input("Nama", value=str(edit_row["nama"]))
                    ew = st.text_input("No. WA", value=str(edit_row["no_wa"]))
                    ep = st.text_input("Paket Pilihan", value=str(edit_row["paket_pilihan"]))
                    es = st.selectbox("Status", ["Terverifikasi", "Menunggu Verifikasi"], index=0 if edit_row["status_verifikasi"] == "Terverifikasi" else 1)
                    if st.form_submit_button("Simpan Perubahan"):
                        conn = get_db_connection()
                        conn.execute(
                            "UPDATE users SET nama=?, no_wa=?, paket_pilihan=?, status_verifikasi=? WHERE id=?",
                            (en.strip(), ew.strip(), ep.strip(), es, int(edit_row["id"])),
                        )
                        commit_and_close(conn)
                        st.success("Data member diperbarui!")
                        st.rerun()

    # =========================================================================
    # TAB 2: PENGATURAN PAKET TRY OUT
    # =========================================================================
    with tabs[1]:
        st.subheader("📦 Pengaturan Paket Try Out")
        with st.expander("➕ Tambah Paket Baru"):
            with st.form("adm_add_paket"):
                c1, c2 = st.columns(2)
                pk_kode = c1.text_input("Kode Paket", placeholder="PKT-BARU")
                pk_nama = c2.text_input("Nama Paket", placeholder="Paket Super")
                pk_ruang = c1.selectbox("Label Ruang", LABEL_RUANG_OPTIONS)
                pk_tingkat = c2.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
                pk_to = c1.number_input("Jumlah Try Out", min_value=1, value=5)
                pk_soal = c2.number_input("Jumlah Soal", min_value=1, value=110)
                pk_dur = c1.number_input("Durasi (Menit)", min_value=5, value=100)
                pk_harga = c2.number_input("Harga (Rp)", min_value=0, value=50000, step=5000)
                pk_desk = st.text_area("Deskripsi Paket")
                if st.form_submit_button("Simpan Paket", type="primary"):
                    try:
                        conn = get_db_connection()
                        conn.execute(
                            "INSERT INTO paket_tryout (kode_paket, nama_paket, label_ruang, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi) VALUES (?,?,?,?,?,?,?,?,?)",
                            (pk_kode.strip(), pk_nama.strip(), pk_ruang, pk_tingkat, int(pk_to), int(pk_soal), int(pk_dur), int(pk_harga), pk_desk.strip()),
                        )
                        commit_and_close(conn)
                        st.success("Paket berhasil ditambahkan!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menambah paket: {e}")

        conn = get_db_connection()
        df_pk = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id DESC", conn)
        conn.close()
        _, sel_pk = _crud_table_with_checkbox(df_pk, "adm_paket", "Cari kode / nama paket...")
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Paket Terpilih", use_container_width=True, key="btn_del_pk"):
            ids = [int(i) for i in sel_pk["id"].tolist()] if not sel_pk.empty else []
            if ids:
                conn = get_db_connection()
                conn.executemany("DELETE FROM paket_tryout WHERE id=?", [(i,) for i in ids])
                commit_and_close(conn)
                st.success("Paket terpilih dihapus.")
                st.rerun()
        if c2.button("🔥 Hapus Semua Paket", use_container_width=True, key="btn_del_all_pk"):
            conn = get_db_connection()
            conn.execute("DELETE FROM paket_tryout")
            commit_and_close(conn)
            st.warning("Semua paket dihapus.")
            st.rerun()

        if not sel_pk.empty:
            er = sel_pk.iloc[0]
            with st.expander(f"✏️ Edit Paket: {er['nama_paket']}", expanded=True):
                with st.form("adm_edit_paket"):
                    pn = st.text_input("Nama Paket", value=str(er["nama_paket"]))
                    pt = st.selectbox("Tingkat", TINGKAT_SOAL_OPTIONS, index=TINGKAT_SOAL_OPTIONS.index(er["tingkat_kesulitan"]) if er["tingkat_kesulitan"] in TINGKAT_SOAL_OPTIONS else 0)
                    pj = st.number_input("Jumlah Try Out", min_value=1, value=int(er["jumlah_tryout"]))
                    ph = st.number_input("Harga (Rp)", min_value=0, value=int(er["harga"]))
                    if st.form_submit_button("Simpan Perubahan Paket"):
                        conn = get_db_connection()
                        conn.execute("UPDATE paket_tryout SET nama_paket=?, tingkat_kesulitan=?, jumlah_tryout=?, harga=? WHERE id=?", (pn.strip(), pt, int(pj), int(ph), int(er["id"])))
                        commit_and_close(conn)
                        st.success("Paket diperbarui!")
                        st.rerun()

    # =========================================================================
    # TAB 3: BANK SOAL & IMPOR EXCEL (+ UPLOAD GAMBAR LENGKAP)
    # =========================================================================
    with tabs[2]:
        st.subheader("📚 Bank Soal & Impor Excel")

        tmpl_df = pd.DataFrame(columns=TEMPLATE_SOAL_COLUMNS)
        csv_bytes = tmpl_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 Download Template Bank Soal (CSV/Excel)",
            data=csv_bytes,
            file_name="Template_Bank_Soal_Sahabat_CPNS_2026.csv",
            mime="text/csv",
        )

        with st.expander("➕ Tambah Soal Manual (Dukungan Upload Gambar Lengkap)"):
            with st.form("adm_add_soal"):
                c1, c2, c3 = st.columns(3)
                s_pkt = c1.text_input("Pilihan Paket", value="Semua Paket")
                s_kat = c2.selectbox("Kategori", ["TWK", "TIU", "TKP"])
                s_tkt = c3.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)

                s_tanya = st.text_area("Pertanyaan")
                f_q = st.file_uploader("Upload Gambar Pertanyaan", type=["png", "jpg", "jpeg", "webp"], key="up_q")

                s_oa = st.text_input("Opsi A")
                f_a = st.file_uploader("Gambar Opsi A", type=["png", "jpg", "jpeg", "webp"], key="up_a")
                s_ob = st.text_input("Opsi B")
                f_b = st.file_uploader("Gambar Opsi B", type=["png", "jpg", "jpeg", "webp"], key="up_b")
                s_oc = st.text_input("Opsi C")
                f_c = st.file_uploader("Gambar Opsi C", type=["png", "jpg", "jpeg", "webp"], key="up_c")
                s_od = st.text_input("Opsi D")
                f_d = st.file_uploader("Gambar Opsi D", type=["png", "jpg", "jpeg", "webp"], key="up_d")
                s_oe = st.text_input("Opsi E")
                f_e = st.file_uploader("Gambar Opsi E", type=["png", "jpg", "jpeg", "webp"], key="up_e")

                c4, c5 = st.columns(2)
                s_kunci = c4.selectbox("Kunci Jawaban", ["A", "B", "C", "D", "E"])
                s_bobot = c5.text_input("Bobot_nilai (contoh: 5 atau A:1,B:2,C:3,D:4,E:5)", value="5")

                s_jelas = st.text_area("Penjelasan Jawaban Benar")
                f_j = st.file_uploader("Gambar Penjelasan Jawaban Benar", type=["png", "jpg", "jpeg", "webp"], key="up_j")

                if st.form_submit_button("Simpan Soal ke Database", type="primary"):
                    conn = get_db_connection()
                    conn.execute(
                        """
                        INSERT INTO bank_soal (
                            pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                            opsi_a, gambar_opsi_a, opsi_b, gambar_opsi_b, opsi_c, gambar_opsi_c,
                            opsi_d, gambar_opsi_d, opsi_e, gambar_opsi_e, kunci, bobot_nilai, penjelasan, gambar_penjelasan
                        ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (
                            s_pkt.strip(), s_kat, s_tkt, s_tanya.strip(), save_question_image(f_q),
                            s_oa.strip(), save_question_image(f_a), s_ob.strip(), save_question_image(f_b),
                            s_oc.strip(), save_question_image(f_c), s_od.strip(), save_question_image(f_d),
                            s_oe.strip(), save_question_image(f_e), s_kunci, s_bobot.strip(),
                            s_jelas.strip(), save_question_image(f_j),
                        ),
                    )
                    commit_and_close(conn)
                    st.success("Soal dan seluruh gambar berhasil disimpan ke database!")
                    st.rerun()

        with st.expander("📤 Impor Soal dari Excel / CSV (Otomatis Case-Insensitive)"):
            up_file = st.file_uploader("Pilih file .xlsx atau .csv sesuai template", type=["xlsx", "csv"])
            if up_file and st.button("Proses Impor Soal"):
                try:
                    df_imp = pd.read_csv(up_file) if up_file.name.lower().endswith(".csv") else pd.read_excel(up_file)
                    df_imp = df_imp.fillna("")
                    df_imp.columns = [str(c).strip().lower() for c in df_imp.columns]
                    conn = get_db_connection()
                    count = 0
                    for _, row in df_imp.iterrows():
                        rl = row.to_dict()
                        conn.execute(
                            """
                            INSERT INTO bank_soal (
                                pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                                opsi_a, gambar_opsi_a, opsi_b, gambar_opsi_b, opsi_c, gambar_opsi_c,
                                opsi_d, gambar_opsi_d, opsi_e, gambar_opsi_e, kunci, bobot_nilai, penjelasan, gambar_penjelasan
                            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                            """,
                            (
                                _row_val(rl, "Pilihan Paket", "Semua Paket"),
                                _row_val(rl, "kategori", "TWK"),
                                _row_val(rl, "tingkat_kesulitan", "Basic / Standard"),
                                _row_val(rl, "pertanyaan", ""),
                                _row_val(rl, "Upload_Gambar_Pertanyaan", ""),
                                _row_val(rl, "opsi_a", ""),
                                _row_val(rl, "Gambar_opsi_a", ""),
                                _row_val(rl, "opsi_b", ""),
                                _row_val(rl, "Gambar_opsi_b", ""),
                                _row_val(rl, "opsi_c", ""),
                                _row_val(rl, "Gambar_opsi_c", ""),
                                _row_val(rl, "opsi_d", ""),
                                _row_val(rl, "Gambar_opsi_d", ""),
                                _row_val(rl, "opsi_e", ""),
                                _row_val(rl, "Gambar_opsi_e", ""),
                                _row_val(rl, "kunci", "A"),
                                _row_val(rl, "Bobot_nilai", "5"),
                                _row_val(rl, "penjelasan", ""),
                                _row_val(rl, "Gambar_opsi_penjelasan", ""),
                            ),
                        )
                        count += 1
                    commit_and_close(conn)
                    st.success(f"Berhasil mengimpor {count} soal ke database!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal impor: {e}")

        conn = get_db_connection()
        df_s = pd.read_sql_query("SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, kunci, bobot_nilai FROM bank_soal ORDER BY id DESC", conn)
        conn.close()
        _, sel_s = _crud_table_with_checkbox(df_s, "adm_soal", "Cari kategori / tingkat / pertanyaan...")
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Soal Terpilih", use_container_width=True, key="btn_del_s"):
            ids = [int(i) for i in sel_s["id"].tolist()] if not sel_s.empty else []
            if ids:
                conn = get_db_connection()
                conn.executemany("DELETE FROM bank_soal WHERE id=?", [(i,) for i in ids])
                commit_and_close(conn)
                st.success(f"{len(ids)} soal dihapus.")
                st.rerun()
        if c2.button("🔥 Hapus Semua Soal", use_container_width=True, key="btn_del_all_s"):
            conn = get_db_connection()
            conn.execute("DELETE FROM bank_soal")
            commit_and_close(conn)
            st.warning("Semua soal telah dihapus.")
            st.rerun()

    # =========================================================================
    # TAB 4: BERITA & PENGUMUMAN
    # =========================================================================
    with tabs[3]:
        st.subheader("📰 Berita & Pengumuman")
        with st.expander("➕ Tambah Berita / Pengumuman"):
            with st.form("adm_add_berita"):
                bk = st.selectbox("Kategori", ["Berita", "Pengumuman"])
                bj = st.text_input("Judul")
                bi = st.text_area("Isi Konten")
                if st.form_submit_button("Publikasikan", type="primary"):
                    conn = get_db_connection()
                    conn.execute("INSERT INTO berita_pengumuman (kategori, judul, isi) VALUES (?,?,?)", (bk, bj.strip(), bi.strip()))
                    commit_and_close(conn)
                    st.success("Konten dipublikasikan!")
                    st.rerun()

        conn = get_db_connection()
        df_b = pd.read_sql_query("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn)
        conn.close()
        _, sel_b = _crud_table_with_checkbox(df_b, "adm_berita", "Cari judul / isi berita...")
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Terpilih", use_container_width=True, key="btn_del_b"):
            ids = [int(i) for i in sel_b["id"].tolist()] if not sel_b.empty else []
            if ids:
                conn = get_db_connection()
                conn.executemany("DELETE FROM berita_pengumuman WHERE id=?", [(i,) for i in ids])
                commit_and_close(conn)
                st.success("Data terpilih dihapus.")
                st.rerun()
        if c2.button("🔥 Hapus Semua Berita", use_container_width=True, key="btn_del_all_b"):
            conn = get_db_connection()
            conn.execute("DELETE FROM berita_pengumuman")
            commit_and_close(conn)
            st.warning("Semua berita & pengumuman dihapus.")
            st.rerun()

    # =========================================================================
    # TAB 5: PEMBAYARAN & VERIFIKASI (MULTI-PAKET)
    # =========================================================================
    with tabs[4]:
        st.subheader("💳 Pembayaran & Verifikasi Pesanan Paket Member")
        conn = get_db_connection()
        df_pay = pd.read_sql_query("SELECT * FROM pesanan_paket ORDER BY id DESC", conn)
        conn.close()

        _, sel_pay = _crud_table_with_checkbox(df_pay, "adm_pay", "Cari nama / email / paket...")
        c1, c2, c3 = st.columns(3)
        if c1.button("✅ Verifikasi & Aktifkan Paket", type="primary", use_container_width=True, key="btn_acc_pay"):
            if not sel_pay.empty:
                conn = get_db_connection()
                for _, r in sel_pay.iterrows():
                    conn.execute("UPDATE pesanan_paket SET status='Terverifikasi' WHERE id=?", (int(r["id"]),))
                    pkt = conn.execute("SELECT * FROM paket_tryout WHERE nama_paket=?", (r["nama_paket"],)).fetchone()
                    if pkt:
                        conn.execute(
                            "INSERT INTO member_paket_aktif (user_id, nama_paket, tingkat_kesulitan, kuota_tryout, durasi_menit, jumlah_soal) VALUES (?, ?, ?, ?, ?, ?)",
                            (int(r["user_id"]), pkt["nama_paket"], pkt["tingkat_kesulitan"], pkt["jumlah_tryout"], pkt["durasi_menit"], pkt["jumlah_soal"]),
                        )
                commit_and_close(conn)
                st.success("Pesanan diverifikasi & paket baru diaktifkan tanpa menghapus paket lama!")
                st.rerun()
        if c2.button("🗑️ Hapus Pesanan Terpilih", use_container_width=True, key="btn_del_pay"):
            ids = [int(i) for i in sel_pay["id"].tolist()] if not sel_pay.empty else []
            if ids:
                conn = get_db_connection()
                conn.executemany("DELETE FROM pesanan_paket WHERE id=?", [(i,) for i in ids])
                commit_and_close(conn)
                st.success("Pesanan terpilih dihapus.")
                st.rerun()
        if c3.button("🔥 Hapus Semua Pesanan", use_container_width=True, key="btn_del_all_pay"):
            conn = get_db_connection()
            conn.execute("DELETE FROM pesanan_paket")
            commit_and_close(conn)
            st.warning("Semua pesanan dihapus.")
            st.rerun()

    # =========================================================================
    # TAB 6: DATA INDUK SISTEM
    # =========================================================================
    with tabs[5]:
        st.subheader("⚙️ Data Induk Sistem")
        with st.expander("➕ Tambah / Update Setting Sistem"):
            with st.form("adm_add_set"):
                sk = st.text_input("Key (contoh: PAYMENT_BANK_1)")
                sv = st.text_input("Value")
                sd = st.text_input("Keterangan")
                if st.form_submit_button("Simpan Setting", type="primary"):
                    conn = get_db_connection()
                    conn.execute("INSERT OR REPLACE INTO master_settings (setting_key, setting_value, keterangan) VALUES (?,?,?)", (sk.strip(), sv.strip(), sd.strip()))
                    commit_and_close(conn)
                    st.success("Setting sistem disimpan!")
                    st.rerun()

        conn = get_db_connection()
        df_set = pd.read_sql_query("SELECT * FROM master_settings ORDER BY setting_key", conn)
        conn.close()
        _, sel_set = _crud_table_with_checkbox(df_set, "adm_set", "Cari key / value...")
        if st.button("🗑️ Hapus Setting Terpilih", key="btn_del_set"):
            keys = sel_set["setting_key"].tolist() if not sel_set.empty else []
            if keys:
                conn = get_db_connection()
                conn.executemany("DELETE FROM master_settings WHERE setting_key=?", [(k,) for k in keys])
                commit_and_close(conn)
                st.success("Setting terpilih dihapus.")
                st.rerun()
