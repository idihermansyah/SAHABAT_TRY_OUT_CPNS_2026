# -*- coding: utf-8 -*-
"""Panel Admin & Operator: 6 Tab CRUD Seragam (Tambah, Edit, Hapus, Cari, Ceklis, Ceklis All, Hapus Semua)."""

import io
import pandas as pd
import streamlit as st

from config_regulasi import KATEGORI_SOAL_LIST, TINGKAT_KESULITAN_LIST
from database import commit_and_close, get_db_connection, save_question_image


def _render_crud_table(key_prefix: str, df: pd.DataFrame, id_col: str = "id"):
    """Helper seragam: Pencarian, Ceklis per baris, Ceklis All, dan pengembalian ID terpilih."""
    q = st.text_input("🔍 Pencarian", key=f"{key_prefix}_search", placeholder="Ketik kata kunci...")
    filtered = df.copy()
    if q and not filtered.empty:
        mask = filtered.astype(str).apply(lambda r: r.str.contains(q, case=False, na=False).any(), axis=1)
        filtered = filtered[mask]

    c1, c2 = st.columns([1, 5])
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

        with st.expander("➕ Tambah / ✏️ Edit Member"):
            with st.form("form_adm_mem"):
                m_nama = st.text_input("Nama Lengkap")
                m_email = st.text_input("Email")
                m_wa = st.text_input("No. WhatsApp")
                m_pass = st.text_input("Password", value="cpns2026")
                m_paket = st.selectbox("Paket Pilihan", TINGKAT_KESULITAN_LIST)
                m_status = st.selectbox("Status", ["Aktif", "Menunggu Verifikasi"])
                if st.form_submit_button("💾 Simpan Member"):
                    conn = get_db_connection()
                    conn.execute(
                        "INSERT OR REPLACE INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi) VALUES (?,?,?,?, 'Member', ?, ?)",
                        (m_nama.strip(), m_email.strip().lower(), m_wa.strip(), m_pass.strip(), m_paket, m_status),
                    )
                    commit_and_close(conn)
                    st.success("Member tersimpan.")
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

        with st.expander("➕ Tambah / ✏️ Edit Paket Try Out"):
            with st.form("form_adm_pkt"):
                kode = st.text_input("Kode Paket", value="PKT-BARU")
                nama = st.text_input("Nama Paket")
                tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_KESULITAN_LIST)
                jml_to = st.number_input("Jumlah Try Out", min_value=1, value=3)
                jml_soal = st.number_input("Jumlah Soal", min_value=10, value=110)
                dur = st.number_input("Durasi (Menit)", min_value=10, value=100)
                harga = st.number_input("Harga (Rp)", min_value=0, value=49000)
                desk = st.text_area("Deskripsi")
                if st.form_submit_button("💾 Simpan Paket"):
                    conn = get_db_connection()
                    conn.execute(
                        "INSERT OR REPLACE INTO paket_tryout (kode_paket, nama_paket, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi, aktif) VALUES (?,?,?,?,?,?,?,?,1)",
                        (kode.strip(), nama.strip(), tkt, int(jml_to), int(jml_soal), int(dur), int(harga), desk.strip()),
                    )
                    commit_and_close(conn)
                    st.rerun()

    # 3. BANK SOAL & IMPOR EXCEL (DENGAN TEMPLATE CSV & UPLOAD GAMBAR BLOB)
    with tabs[2]:
        tpl_df = pd.DataFrame([{
            "kategori": "TWK",
            "tingkat_kesulitan": "Basic / Standard",
            "pertanyaan": "Contoh pertanyaan?",
            "opsi_a": "Opsi A", "opsi_b": "Opsi B", "opsi_c": "Opsi C", "opsi_d": "Opsi D", "opsi_e": "Opsi E",
            "kunci_jawaban": "A",
            "skor_a": 5, "skor_b": 0, "skor_c": 0, "skor_d": 0, "skor_e": 0,
            "pembahasan": "Pembahasan contoh.",
        }])
        st.download_button(
            "📥 Download Template Bank Soal (CSV/Excel)",
            data=tpl_df.to_csv(index=False).encode("utf-8"),
            file_name="template_bank_soal_cpns_2026.csv",
            mime="text/csv",
        )

        uploaded_xls = st.file_uploader("Impor Bank Soal (.csv / .xlsx)", type=["csv", "xlsx"])
        if uploaded_xls and st.button("⬆️ Proses Impor Soal"):
            df_imp = pd.read_csv(uploaded_xls) if uploaded_xls.name.endswith(".csv") else pd.read_excel(uploaded_xls)
            # Normalisasi kolom case-insensitive
            df_imp.columns = [str(c).strip().lower() for c in df_imp.columns]
            conn = get_db_connection()
            for _, row in df_imp.iterrows():
                conn.execute(
                    """
                    INSERT INTO bank_soal (kategori, tingkat_kesulitan, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban, skor_a, skor_b, skor_c, skor_d, skor_e, pembahasan)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    """,
                    (
                        str(row.get("kategori", "TWK")).upper(),
                        str(row.get("tingkat_kesulitan", "Basic / Standard")),
                        str(row.get("pertanyaan", "")),
                        str(row.get("opsi_a", "")), str(row.get("opsi_b", "")), str(row.get("opsi_c", "")),
                        str(row.get("opsi_d", "")), str(row.get("opsi_e", "")),
                        str(row.get("kunci_jawaban", "A")).upper(),
                        int(row.get("skor_a", 0) or 0), int(row.get("skor_b", 0) or 0), int(row.get("skor_c", 0) or 0),
                        int(row.get("skor_d", 0) or 0), int(row.get("skor_e", 0) or 0),
                        str(row.get("pembahasan", "")),
                    ),
                )
            commit_and_close(conn)
            st.success(f"Berhasil mengimpor {len(df_imp)} soal!")
            st.rerun()

        conn = get_db_connection()
        df_s = pd.read_sql_query("SELECT id, kategori, tingkat_kesulitan, pertanyaan, kunci_jawaban FROM bank_soal ORDER BY id DESC", conn)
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

        with st.expander("➕ Tambah Soal Manual (Support Gambar BLOB)"):
            with st.form("form_adm_soal"):
                kat = st.selectbox("Kategori", KATEGORI_SOAL_LIST)
                tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_KESULITAN_LIST)
                pert = st.text_area("Pertanyaan")
                f_q = st.file_uploader("Gambar Pertanyaan (Opsional)", type=["png", "jpg", "jpeg"])
                oa = st.text_input("Opsi A")
                ob = st.text_input("Opsi B")
                oc = st.text_input("Opsi C")
                od = st.text_input("Opsi D")
                oe = st.text_input("Opsi E")
                kunci = st.selectbox("Kunci Jawaban", ["A", "B", "C", "D", "E"])
                pemb = st.text_area("Pembahasan")
                f_p = st.file_uploader("Gambar Pembahasan (Opsional)", type=["png", "jpg", "jpeg"])
                if st.form_submit_button("💾 Simpan Soal"):
                    g_q = save_question_image(f_q.read(), f_q.name, f_q.type) if f_q else ""
                    g_p = save_question_image(f_p.read(), f_p.name, f_p.type) if f_p else ""
                    conn = get_db_connection()
                    conn.execute(
                        """
                        INSERT INTO bank_soal (kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban, pembahasan, gambar_pembahasan)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                        """,
                        (kat, tkt, pert, g_q, oa, ob, oc, od, oe, kunci, pemb, g_p),
                    )
                    commit_and_close(conn)
                    st.rerun()

    # 4. BERITA & PENGUMUMAN
    with tabs[3]:
        conn = get_db_connection()
        df_b = pd.read_sql_query("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn)
        conn.close()
        sel_b = _render_crud_table("adm_ber", df_b)
        c1, c2 = st.columns(2)
        if c1.button("🗑️ Hapus Terpilih", key="adm_ber_del") and sel_b:
            conn = get_db_connection()
            conn.executemany("DELETE FROM berita_pengumuman WHERE id=?", [(i,) for i in sel_b])
            commit_and_close(conn)
            st.rerun()
        if c2.button("🔥 Hapus Semua Berita", key="adm_ber_delall"):
            conn = get_db_connection()
            conn.execute("DELETE FROM berita_pengumuman")
            commit_and_close(conn)
            st.rerun()

        with st.expander("➕ Tambah Berita / Pengumuman"):
            with st.form("form_adm_ber"):
                tipe = st.selectbox("Tipe", ["Berita", "Pengumuman"])
                judul = st.text_input("Judul")
                isi = st.text_area("Isi Konten")
                if st.form_submit_button("💾 Publikasikan"):
                    conn = get_db_connection()
                    conn.execute("INSERT INTO berita_pengumuman (tipe, judul, isi, status) VALUES (?,?,?, 'Publik')", (tipe, judul, isi))
                    commit_and_close(conn)
                    st.rerun()

    # 5. PEMBAYARAN & VERIFIKASI
    with tabs[4]:
        conn = get_db_connection()
        df_pay = pd.read_sql_query(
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
            with st.form("form_adm_sys"):
                k = st.text_input("Kunci")
                v = st.text_input("Nilai")
                ket = st.text_input("Keterangan")
                if st.form_submit_button("💾 Simpan Pengaturan"):
                    conn = get_db_connection()
                    conn.execute("INSERT OR REPLACE INTO master_settings (kunci, nilai, keterangan) VALUES (?,?,?)", (k.strip(), v.strip(), ket.strip()))
                    commit_and_close(conn)
                    st.rerun()
