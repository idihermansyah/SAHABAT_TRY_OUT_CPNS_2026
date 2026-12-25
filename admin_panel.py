# admin_panel.py
import pandas as pd
import streamlit as st
from config_regulasi import TINGKAT_SOAL_OPTIONS, PILIHAN_PAKET_OPTIONS, LABEL_RUANG_OPTIONS
from database import get_connection, commit_and_close, save_question_image, activate_package_for_user


def render_admin_panel():
    st.title("🛡️ Panel Admin & Operator — Sahabat Try Out CPNS 2026")
    tabs = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "💳 Pembayaran & Verifikasi",
        "⚙️ Data Induk Sistem",
    ])

    with tabs[0]:
        st.subheader("Data & Verifikasi Member (Wajib Verifikasi Admin)")
        conn = get_connection()
        df_users = pd.read_sql_query(
            "SELECT id, nama_lengkap, email, no_wa, role, status_akun, kode_paket_terpilih, created_at FROM users ORDER BY id DESC",
            conn,
        )
        conn.close()
        st.dataframe(df_users, use_container_width=True)
        uid_verif = st.number_input("ID Member", min_value=1, step=1, key="verif_uid")
        c1, c2, c3 = st.columns(3)
        if c1.button("✅ Set Terverifikasi", type="primary"):
            c = get_connection()
            c.execute("UPDATE users SET status_akun='Terverifikasi' WHERE id=?", (int(uid_verif),))
            commit_and_close(c)
            st.success("Member berhasil diverifikasi dan sekarang dapat login!")
            st.rerun()
        if c2.button("⏳ Set Menunggu Verifikasi"):
            c = get_connection()
            c.execute("UPDATE users SET status_akun='Menunggu Verifikasi' WHERE id=?", (int(uid_verif),))
            commit_and_close(c)
            st.rerun()
        if c3.button("🗑️ Hapus Member"):
            c = get_connection()
            c.execute("DELETE FROM users WHERE id=? AND role!='Admin'", (int(uid_verif),))
            commit_and_close(c)
            st.rerun()

    with tabs[1]:
        st.subheader("Pengaturan Paket Try Out")
        with st.expander("➕ Tambah / Update Paket"):
            with st.form("form_add_paket"):
                kp = st.text_input("Kode Paket (misal: SKD-VIP)")
                np_ = st.text_input("Nama Paket")
                tk = st.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
                lr = st.selectbox("Label Ruang", LABEL_RUANG_OPTIONS)
                jt = st.number_input("Jumlah Sesi Try Out", min_value=1, value=5)
                js = st.number_input("Jumlah Soal", min_value=10, value=110)
                dm = st.number_input("Durasi (Menit)", min_value=10, value=100)
                hg = st.number_input("Harga (Rp)", min_value=0, value=99000)
                desk = st.text_area("Deskripsi Paket")
                if st.form_submit_button("Simpan Paket", type="primary") and kp and np_:
                    c = get_connection()
                    c.execute(
                        """
                        INSERT OR REPLACE INTO paket_tryout (kode_paket, nama_paket, tingkat_kesulitan, label_ruang, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (kp.strip(), np_.strip(), tk, lr, int(jt), int(js), int(dm), int(hg), desk),
                    )
                    commit_and_close(c)
                    st.success("Paket berhasil disimpan!")
                    st.rerun()
        conn = get_connection()
        st.dataframe(pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id DESC", conn), use_container_width=True)
        conn.close()

    with tabs[2]:
        st.subheader("Bank Soal & Impor Excel / CSV (Gambar Tersimpan di Database BLOB)")
        with st.expander("📤 Impor Soal dari Excel (.xlsx) / CSV"):
            df_template = pd.DataFrame([
                {
                    "Pilihan Paket": "SKD", "kategori": "TWK", "tingkat_kesulitan": "Basic / Standard",
                    "pertanyaan": "Dasar negara Indonesia adalah...", "Upload_Gambar_Pertanyaan": "",
                    "opsi_a": "Pancasila", "Gambar_opsi_a": "", "opsi_b": "UUD 1945", "Gambar_opsi_b": "",
                    "opsi_c": "Bhinneka Tunggal Ika", "Gambar_opsi_c": "", "opsi_d": "NKRI", "Gambar_opsi_d": "",
                    "opsi_e": "Sumpah Pemuda", "Gambar_opsi_e": "", "kunci": "A", "Bobot_nilai": "5",
                    "penjelasan": "Pancasila merupakan dasar negara Indonesia.", "Gambar_opsi_penjelasan": "",
                }
            ])
            st.download_button(
                "⬇️ Download Template CSV",
                data=df_template.to_csv(index=False).encode("utf-8"),
                file_name="template_bank_soal_sahabat_cpns_2026.csv",
                mime="text/csv",
            )
            up_file = st.file_uploader("Upload Excel (.xlsx) atau CSV", type=["xlsx", "csv"], key="imp_soal_file")
            if up_file is not None and st.button("🚀 Proses Impor Soal", type="primary"):
                df_imp = pd.read_csv(up_file) if up_file.name.endswith(".csv") else pd.read_excel(up_file)
                c = get_connection()
                for _, r in df_imp.iterrows():
                    def _v(k1, k2):
                        val = r.get(k1, r.get(k2, ""))
                        return "" if pd.isna(val) else str(val).strip()
                    c.execute(
                        """
                        INSERT INTO bank_soal (
                            pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                            opsi_a, gambar_opsi_a, opsi_b, gambar_opsi_b, opsi_c, gambar_opsi_c,
                            opsi_d, gambar_opsi_d, opsi_e, gambar_opsi_e, kunci, bobot_nilai, penjelasan, gambar_penjelasan
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            str(r.get("Pilihan Paket", "SKD")), str(r.get("kategori", "TWK")),
                            str(r.get("tingkat_kesulitan", "Basic / Standard")), str(r.get("pertanyaan", "")),
                            _v("Upload_Gambar_Pertanyaan", "gambar_pertanyaan"),
                            str(r.get("opsi_a", "")), _v("Gambar_opsi_a", "gambar_opsi_a"),
                            str(r.get("opsi_b", "")), _v("Gambar_opsi_b", "gambar_opsi_b"),
                            str(r.get("opsi_c", "")), _v("Gambar_opsi_c", "gambar_opsi_c"),
                            str(r.get("opsi_d", "")), _v("Gambar_opsi_d", "gambar_opsi_d"),
                            str(r.get("opsi_e", "")), _v("Gambar_opsi_e", "gambar_opsi_e"),
                            str(r.get("kunci", "A")), str(r.get("Bobot_nilai", "5")),
                            str(r.get("penjelasan", "")), _v("Gambar_opsi_penjelasan", "gambar_penjelasan"),
                        ),
                    )
                commit_and_close(c)
                st.success(f"Berhasil mengimpor {len(df_imp)} soal!")
                st.rerun()

        with st.expander("➕ Tambah Soal Manual (Upload Gambar ke Database BLOB)"):
            with st.form("form_add_soal"):
                c1, c2, c3 = st.columns(3)
                s_pkt = c1.selectbox("Pilihan Paket", PILIHAN_PAKET_OPTIONS)
                s_kat = c2.selectbox("Kategori", ["TWK", "TIU", "TKP", "SKB"])
                s_tkt = c3.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
                s_tanya = st.text_area("Pertanyaan")
                s_gambar = st.file_uploader("Upload Gambar Pertanyaan", type=["png", "jpg", "jpeg"], key="add_gq")
                ca, cb = st.columns(2)
                with ca:
                    oa = st.text_input("Opsi A")
                    ga = st.file_uploader("Gambar Opsi A", type=["png", "jpg", "jpeg"], key="add_ga")
                    ob = st.text_input("Opsi B")
                    gb = st.file_uploader("Gambar Opsi B", type=["png", "jpg", "jpeg"], key="add_gb")
                    oc = st.text_input("Opsi C")
                    gc = st.file_uploader("Gambar Opsi C", type=["png", "jpg", "jpeg"], key="add_gc")
                with cb:
                    od = st.text_input("Opsi D")
                    gd = st.file_uploader("Gambar Opsi D", type=["png", "jpg", "jpeg"], key="add_gd")
                    oe = st.text_input("Opsi E")
                    ge = st.file_uploader("Gambar Opsi E", type=["png", "jpg", "jpeg"], key="add_ge")
                    kunci = st.selectbox("Kunci", ["A", "B", "C", "D", "E"])
                s_bobot = st.text_input("Bobot_nilai", value="5")
                s_penj = st.text_area("Penjelasan Jawaban Benar")
                s_g_penj = st.file_uploader("Gambar Penjelasan Jawaban Benar", type=["png", "jpg", "jpeg"], key="add_gp")
                if st.form_submit_button("Simpan Soal & Gambar ke Database", type="primary") and s_tanya:
                    c = get_connection()
                    c.execute(
                        """
                        INSERT INTO bank_soal (
                            pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan,
                            opsi_a, gambar_opsi_a, opsi_b, gambar_opsi_b, opsi_c, gambar_opsi_c,
                            opsi_d, gambar_opsi_d, opsi_e, gambar_opsi_e, kunci, bobot_nilai, penjelasan, gambar_penjelasan
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            s_pkt, s_kat, s_tkt, s_tanya,
                            save_question_image(s_gambar) if s_gambar else "",
                            oa, save_question_image(ga) if ga else "",
                            ob, save_question_image(gb) if gb else "",
                            oc, save_question_image(gc) if gc else "",
                            od, save_question_image(gd) if gd else "",
                            oe, save_question_image(ge) if ge else "",
                            kunci, s_bobot.strip() or "5", s_penj,
                            save_question_image(s_g_penj) if s_g_penj else "",
                        ),
                    )
                    commit_and_close(c)
                    st.success("Soal & seluruh gambar tersimpan permanen di database SQLite!")
                    st.rerun()
        conn = get_connection()
        st.dataframe(pd.read_sql_query("SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, kunci, bobot_nilai FROM bank_soal ORDER BY id DESC", conn), use_container_width=True)
        conn.close()

    with tabs[3]:
        st.subheader("Berita & Pengumuman")
        with st.form("form_add_berita"):
            jb = st.text_input("Judul")
            kb = st.selectbox("Kategori", ["Pengumuman Resmi", "Berita Terbaru"])
            ib = st.text_area("Isi Konten")
            if st.form_submit_button("Publikasikan", type="primary") and jb and ib:
                c = get_connection()
                c.execute("INSERT INTO berita_pengumuman (judul, kategori, isi, aktif) VALUES (?, ?, ?, 1)", (jb, kb, ib))
                commit_and_close(c)
                st.success("Berita dipublikasikan!")
                st.rerun()
        conn = get_connection()
        st.dataframe(pd.read_sql_query("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn), use_container_width=True)
        conn.close()

    with tabs[4]:
        st.subheader("Verifikasi Pembelian / Upgrade Paket Member")
        conn = get_connection()
        st.dataframe(pd.read_sql_query("SELECT * FROM pesanan_paket ORDER BY id DESC", conn), use_container_width=True)
        conn.close()
        oid = st.number_input("ID Pesanan", min_value=1, step=1, key="verif_oid")
        if st.button("✅ Verifikasi & Aktifkan Paket Baru", type="primary"):
            c = get_connection()
            row_o = c.execute("SELECT * FROM pesanan_paket WHERE id=?", (int(oid),)).fetchone()
            if row_o:
                c.execute("UPDATE pesanan_paket SET status='Aktif' WHERE id=?", (int(oid),))
                commit_and_close(c)
                activate_package_for_user(row_o["user_id"], row_o["kode_paket"])
                st.success(f"Paket {row_o['kode_paket']} aktif tanpa menghapus paket lama!")
                st.rerun()
            else:
                c.close()
                st.warning("ID pesanan tidak ditemukan.")

    with tabs[5]:
        st.subheader("Data Induk Sistem & Media BLOB")
        conn = get_connection()
        jml_blob = conn.execute("SELECT COUNT(*) FROM bank_soal_media").fetchone()[0]
        st.metric("Total Gambar Tersimpan di Database (BLOB)", jml_blob)
        st.dataframe(pd.read_sql_query("SELECT * FROM master_settings", conn), use_container_width=True)
        conn.close()
