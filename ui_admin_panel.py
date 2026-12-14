# ==============================================================================
# PANEL OPERATOR & ADMIN UTAMA (BANK SOAL, MEMBER, PAKET, DATA INDUK, BERITA)
# ==============================================================================
import io
from datetime import datetime
import pandas as pd
import streamlit as st
from database import (
    get_connection,
    get_questions_df,
    get_users_df,
    get_packages_df,
    get_news_df,
    hash_password,
    log_activity,
)


def render_admin_operator_panel(current_user: dict):
    st.markdown(
        """
        <div class="hero-navy-card">
            <span class="badge-gold">PANEL KENDALI ADMINISTRATOR & OPERATOR</span>
            <h2 style="margin:0;color:#FFFFFF;">Manajemen Terpadu Sahabat Try Out CPNS 2026</h2>
            <p style="margin:6px 0 0 0;color:#CBD5E1;font-size:14px;">
                Kelola Bank Soal (Excel/CSV), Verifikasi Member, Pengaturan Paket Try Out, Data Induk Sistem, serta Berita & Pengumuman Resmi.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df_q = get_questions_df()
    df_u = get_users_df()
    df_p = get_packages_df()
    df_n = get_news_df()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Bank Soal", f"{len(df_q):,} Butir")
    c2.metric("Total Akun Terdaftar", f"{len(df_u):,} User")
    c3.metric("Paket Try Out Aktif", f"{len(df_p):,} Paket")
    c4.metric("Berita & Pengumuman", f"{len(df_n):,} Konten")

    tab_soal, tab_member, tab_paket, tab_induk, tab_berita = st.tabs([
        "📚 Bank Soal & Upload Excel/CSV",
        "👥 Manajemen & Verifikasi Member",
        "📦 Pengaturan Paket Try Out",
        "⚙️ Pengaturan Data Induk Terintegrasi",
        "📰 Berita & Pengumuman Resmi",
    ])

    # ==========================================================================
    # TAB 1: BANK SOAL (TEMPLATE, UPLOAD EXCEL/CSV, FILTER, PENCARIAN, EDIT, CEKLIS ALL, HAPUS)
    # ==========================================================================
    with tab_soal:
        st.subheader("📚 Manajemen Bank Soal CAT BKN (KepmenPANRB 674/2026)")

        col_tpl1, col_tpl2 = st.columns([1, 2])
        with col_tpl1:
            template_df = pd.DataFrame([
                {
                    "kode_soal": "SOAL-BARU-001",
                    "jenis_ujian": "SKD",
                    "kategori_subtes": "TWK",
                    "sub_materi": "Bahasa Indonesia",
                    "difficulty_level": "Intermediate (Menengah)",
                    "pertanyaan": "Tuliskan redaksi soal di sini...",
                    "opsi_a": "Pilihan A",
                    "opsi_b": "Pilihan B",
                    "opsi_c": "Pilihan C",
                    "opsi_d": "Pilihan D",
                    "opsi_e": "Pilihan E",
                    "kunci_jawaban": "B",
                    "bobot_a": 0,
                    "bobot_b": 5,
                    "bobot_c": 0,
                    "bobot_d": 0,
                    "bobot_e": 0,
                    "pembahasan": "Tuliskan pembahasan lengkap di sini...",
                }
            ])
            st.download_button(
                "📥 Unduh Template Soal (CSV)",
                data=template_df.to_csv(index=False).encode("utf-8"),
                file_name="Template_Bank_Soal_CPNS_2026.csv",
                mime="text/csv",
                use_container_width=True,
            )
            excel_buf = io.BytesIO()
            with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
                template_df.to_excel(writer, index=False, sheet_name="BankSoal")
            st.download_button(
                "📥 Unduh Template Soal (Excel .xlsx)",
                data=excel_buf.getvalue(),
                file_name="Template_Bank_Soal_CPNS_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

        with col_tpl2:
            uploaded_file = st.file_uploader(
                "📤 Upload Massal Bank Soal (Format .csv atau .xlsx)",
                type=["csv", "xlsx"],
                key="upload_soal_file",
            )
            if uploaded_file is not None:
                if st.button("🚀 Proses & Simpan Soal dari File ke Database", type="primary"):
                    try:
                        if uploaded_file.name.endswith(".csv"):
                            up_df = pd.read_csv(uploaded_file)
                        else:
                            up_df = pd.read_excel(uploaded_file)

                        conn = get_connection()
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        inserted = 0
                        for idx, r in up_df.iterrows():
                            kode = str(r.get("kode_soal", f"IMP-{int(datetime.now().timestamp())}-{idx}"))
                            conn.execute(
                                """
                                INSERT OR REPLACE INTO questions (
                                    kode_soal, jenis_ujian, kategori_subtes, sub_materi, difficulty_level,
                                    pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                                    bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, status_soal, created_at
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', ?)
                                """,
                                (
                                    kode,
                                    str(r.get("jenis_ujian", "SKD")),
                                    str(r.get("kategori_subtes", "TWK")),
                                    str(r.get("sub_materi", "Umum")),
                                    str(r.get("difficulty_level", "Basic / Standard (Dasar)")),
                                    str(r.get("pertanyaan", "")),
                                    str(r.get("opsi_a", "")),
                                    str(r.get("opsi_b", "")),
                                    str(r.get("opsi_c", "")),
                                    str(r.get("opsi_d", "")),
                                    str(r.get("opsi_e", "")),
                                    str(r.get("kunci_jawaban", "A")).upper(),
                                    int(r.get("bobot_a", 0) or 0),
                                    int(r.get("bobot_b", 0) or 0),
                                    int(r.get("bobot_c", 0) or 0),
                                    int(r.get("bobot_d", 0) or 0),
                                    int(r.get("bobot_e", 0) or 0),
                                    str(r.get("pembahasan", "")),
                                    now_str,
                                ),
                            )
                            inserted += 1
                        conn.commit()
                        conn.close()
                        log_activity(current_user["email"], "UPLOAD_SOAL", f"Import {inserted} soal")
                        st.success(f"✅ Berhasil menyimpan {inserted} butir soal ke database!")
                        st.rerun()
                    except Exception as err:
                        st.error(f"❌ Gagal memproses file soal: {err}")

        st.divider()
        # Filter & Pencarian Bank Soal
        f1, f2, f3 = st.columns([1, 1, 2])
        filter_subtes = f1.selectbox("Filter Kategori Subtes:", ["Semua", "TWK", "TIU", "TKP", "SKB_UMUM"], key="f_soal_subtes")
        filter_diff = f2.selectbox(
            "Filter Tingkat Kesulitan:",
            ["Semua", "Basic / Standard (Dasar)", "Intermediate (Menengah)", "HOTS & FR (Tinggi / Field Report)"],
            key="f_soal_diff",
        )
        search_soal = f3.text_input("🔍 Pencarian Kode / Teks Soal / Materi:", placeholder="Ketik kata kunci soal...", key="q_search")

        filtered_q = df_q.copy()
        if filter_subtes != "Semua":
            filtered_q = filtered_q[filtered_q["kategori_subtes"] == filter_subtes]
        if filter_diff != "Semua":
            filtered_q = filtered_q[filtered_q["difficulty_level"] == filter_diff]
        if search_soal.strip():
            kw = search_soal.strip().lower()
            filtered_q = filtered_q[
                filtered_q["kode_soal"].str.lower().str.contains(kw, na=False)
                | filtered_q["pertanyaan"].str.lower().str.contains(kw, na=False)
                | filtered_q["sub_materi"].str.lower().str.contains(kw, na=False)
            ]

        ceklis_all_soal = st.checkbox("☑️ Ceklis ALL Soal yang Ditampilkan", key="chk_all_soal")
        edit_view_q = filtered_q[["id", "kode_soal", "jenis_ujian", "kategori_subtes", "sub_materi", "difficulty_level", "pertanyaan", "kunci_jawaban"]].copy()
        edit_view_q.insert(0, "Pilih", ceklis_all_soal)

        edited_q_df = st.data_editor(
            edit_view_q,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "kode_soal"],
            key="editor_bank_soal",
        )

        col_btn_q1, col_btn_q2 = st.columns(2)
        if col_btn_q1.button("💾 Simpan Perubahan Edit Soal", use_container_width=True):
            conn = get_connection()
            for _, row in edited_q_df.iterrows():
                conn.execute(
                    """
                    UPDATE questions
                    SET jenis_ujian=?, kategori_subtes=?, sub_materi=?, difficulty_level=?, pertanyaan=?, kunci_jawaban=?
                    WHERE id=?
                    """,
                    (
                        row["jenis_ujian"],
                        row["kategori_subtes"],
                        row["sub_materi"],
                        row["difficulty_level"],
                        row["pertanyaan"],
                        str(row["kunci_jawaban"]).upper(),
                        int(row["id"]),
                    ),
                )
            conn.commit()
            conn.close()
            st.success("✅ Perubahan pada tabel Bank Soal berhasil disimpan!")
            st.rerun()

        selected_q_ids = edited_q_df[edited_q_df["Pilih"] == True]["id"].tolist()
        if col_btn_q2.button(f"🗑️ Hapus Soal Terceklis ({len(selected_q_ids)})", type="secondary", use_container_width=True):
            if selected_q_ids:
                conn = get_connection()
                placeholders = ",".join(["?"] * len(selected_q_ids))
                conn.execute(f"DELETE FROM questions WHERE id IN ({placeholders})", selected_q_ids)
                conn.commit()
                conn.close()
                st.success(f"✅ {len(selected_q_ids)} soal berhasil dihapus dari database.")
                st.rerun()
            else:
                st.warning("Centang minimal satu soal untuk dihapus.")

    # ==========================================================================
    # TAB 2: MANAJEMEN & VERIFIKASI MEMBER (FILTER, PENCARIAN, EDIT, CEKLIS ALL, HAPUS)
    # ==========================================================================
    with tab_member:
        st.subheader("👥 Manajemen & Verifikasi Akun Member")
        st.info(
            "💡 **Info Aktivasi Member:** Paket berbayar (**Member Premium SKD, Member Premium SKB, Member Gold**) "
            "berstatus **Menunggu Verifikasi Admin** (`idihermansyah677@gmail.com` / WA `085290324023`) "
            "setelah pembayaran ke **BRI 5733 0102 0163 535 An. Idi Hermansyah** / **BSI 1171168879 An. Idi Hermansyah**."
        )

        m1, m2, m3 = st.columns([1, 1, 2])
        f_role = m1.selectbox("Filter Role:", ["Semua", "member_gratis", "member_premium_skd", "member_premium_skb", "member_gold", "operator", "admin"])
        f_status = m2.selectbox("Filter Status:", ["Semua", "Aktif", "Menunggu Verifikasi Admin", "Nonaktif"])
        q_member = m3.text_input("🔍 Pencarian Nama / Email / Paket:", placeholder="Cari nama atau email peserta...")

        filtered_u = df_u.copy()
        if f_role != "Semua":
            filtered_u = filtered_u[filtered_u["role"] == f_role]
        if f_status != "Semua":
            filtered_u = filtered_u[filtered_u["status_akun"] == f_status]
        if q_member.strip():
            kw = q_member.strip().lower()
            filtered_u = filtered_u[
                filtered_u["nama_lengkap"].str.lower().str.contains(kw, na=False)
                | filtered_u["email"].str.lower().str.contains(kw, na=False)
                | filtered_u["paket_nama"].str.lower().str.contains(kw, na=False)
            ]

        ceklis_all_mem = st.checkbox("☑️ Ceklis ALL Member yang Ditampilkan", key="chk_all_mem")
        view_u = filtered_u[["id", "nama_lengkap", "email", "no_wa", "role", "paket_nama", "mode_waktu_cat", "jenis_formasi", "status_akun"]].copy()
        view_u.insert(0, "Pilih", ceklis_all_mem)

        edited_u_df = st.data_editor(
            view_u,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "email"],
            column_config={
                "status_akun": st.column_config.SelectboxColumn(
                    "Status Akun",
                    options=["Aktif", "Menunggu Verifikasi Admin", "Nonaktif"],
                ),
                "role": st.column_config.SelectboxColumn(
                    "Role Sistem",
                    options=["member_gratis", "member_premium_skd", "member_premium_skb", "member_gold", "operator", "admin"],
                ),
            },
            key="editor_member",
        )

        b_mem1, b_mem2 = st.columns(2)
        if b_mem1.button("💾 Simpan Perubahan & Aktivasi Member", type="primary", use_container_width=True):
            conn = get_connection()
            for _, row in edited_u_df.iterrows():
                conn.execute(
                    """
                    UPDATE users
                    SET nama_lengkap=?, no_wa=?, role=?, paket_nama=?, mode_waktu_cat=?, jenis_formasi=?, status_akun=?
                    WHERE id=?
                    """,
                    (
                        row["nama_lengkap"],
                        row["no_wa"],
                        row["role"],
                        row["paket_nama"],
                        row["mode_waktu_cat"],
                        row["jenis_formasi"],
                        row["status_akun"],
                        int(row["id"]),
                    ),
                )
            conn.commit()
            conn.close()
            st.success("✅ Data & status verifikasi member berhasil diperbarui!")
            st.rerun()

        sel_u_ids = [uid for uid in edited_u_df[edited_u_df["Pilih"] == True]["id"].tolist() if uid != 1]
        if b_mem2.button(f"🗑️ Hapus Member Terceklis ({len(sel_u_ids)})", use_container_width=True):
            if sel_u_ids:
                conn = get_connection()
                placeholders = ",".join(["?"] * len(sel_u_ids))
                conn.execute(f"DELETE FROM users WHERE id IN ({placeholders}) AND email != 'idihermansyah677@gmail.com'", sel_u_ids)
                conn.commit()
                conn.close()
                st.success(f"✅ {len(sel_u_ids)} akun member berhasil dihapus.")
                st.rerun()
            else:
                st.warning("Pilih minimal satu member (akun admin utama dilindungi dari penghapusan).")

    # ==========================================================================
    # TAB 3: PENGATURAN PAKET TRY OUT (INPUT, FILTER, PENCARIAN, EDIT, CEKLIS ALL, HAPUS)
    # ==========================================================================
    with tab_paket:
        st.subheader("📦 Pengaturan Paket Try Out & Simulasi")

        with st.expander("➕ Tambah Paket Try Out Baru", expanded=False):
            with st.form("form_tambah_paket"):
                p_c1, p_c2, p_c3 = st.columns(3)
                kode_p = p_c1.text_input("Kode Paket*", placeholder="PKG-SKD-EX1")
                nama_p = p_c2.text_input("Nama Paket*", placeholder="Try Out Akbar Nasional #1")
                role_p = p_c3.selectbox("Target Role*", ["member_gratis", "member_premium_skd", "member_premium_skb", "member_gold"])

                p_c4, p_c5, p_c6, p_c7 = st.columns(4)
                kat_p = p_c4.selectbox("Kategori Ujian*", ["SKD", "SKB"])
                jml_to = p_c5.number_input("Jumlah Paket Try Out", min_value=1, max_value=50, value=5)
                jml_soal = p_c6.number_input("Jumlah Soal / Paket", min_value=10, max_value=150, value=110)
                dur_p = p_c7.number_input("Durasi (Menit)", min_value=10, max_value=180, value=100)

                p_c8, p_c9 = st.columns(2)
                diff_p = p_c8.selectbox("Tingkat Kesulitan*", ["Basic / Standard (Dasar)", "Intermediate (Menengah)", "HOTS & FR (Tinggi / Field Report)"])
                harga_p = p_c9.number_input("Harga Paket (Rp)", min_value=0, step=5000, value=99000)
                desk_p = st.text_input("Deskripsi Singkat Paket:")

                if st.form_submit_button("💾 Simpan Paket Baru", type="primary"):
                    if kode_p.strip() and nama_p.strip():
                        conn = get_connection()
                        conn.execute(
                            """
                            INSERT OR REPLACE INTO packages (
                                kode_paket, nama_paket, role_target, kategori_ujian, jumlah_tryout,
                                jumlah_soal, durasi_menit, difficulty_level, harga_rp, status_paket, deskripsi
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                            """,
                            (kode_p.strip(), nama_p.strip(), role_p, kat_p, int(jml_to), int(jml_soal), int(dur_p), diff_p, int(harga_p), desk_p),
                        )
                        conn.commit()
                        conn.close()
                        st.success("✅ Paket Try Out baru berhasil disimpan!")
                        st.rerun()

        pk_f1, pk_f2 = st.columns([1, 2])
        f_kat_p = pk_f1.selectbox("Filter Kategori Paket:", ["Semua", "SKD", "SKB"])
        q_paket = pk_f2.text_input("🔍 Pencarian Nama / Kode Paket:", placeholder="Cari paket...")

        filtered_p = df_p.copy()
        if f_kat_p != "Semua":
            filtered_p = filtered_p[filtered_p["kategori_ujian"] == f_kat_p]
        if q_paket.strip():
            kw = q_paket.strip().lower()
            filtered_p = filtered_p[
                filtered_p["nama_paket"].str.lower().str.contains(kw, na=False)
                | filtered_p["kode_paket"].str.lower().str.contains(kw, na=False)
            ]

        chk_all_pkg = st.checkbox("☑️ Ceklis ALL Paket yang Ditampilkan", key="chk_all_pkg")
        view_p = filtered_p[["id", "kode_paket", "nama_paket", "role_target", "kategori_ujian", "jumlah_tryout", "jumlah_soal", "durasi_menit", "difficulty_level", "harga_rp", "status_paket"]].copy()
        view_p.insert(0, "Pilih", chk_all_pkg)

        edited_p_df = st.data_editor(view_p, use_container_width=True, hide_index=True, disabled=["id"], key="editor_paket")

        bp1, bp2 = st.columns(2)
        if bp1.button("💾 Simpan Perubahan Paket", use_container_width=True):
            conn = get_connection()
            for _, r in edited_p_df.iterrows():
                conn.execute(
                    """
                    UPDATE packages
                    SET kode_paket=?, nama_paket=?, role_target=?, kategori_ujian=?, jumlah_tryout=?,
                        jumlah_soal=?, durasi_menit=?, difficulty_level=?, harga_rp=?, status_paket=?
                    WHERE id=?
                    """,
                    (
                        r["kode_paket"], r["nama_paket"], r["role_target"], r["kategori_ujian"],
                        int(r["jumlah_tryout"]), int(r["jumlah_soal"]), int(r["durasi_menit"]),
                        r["difficulty_level"], int(r["harga_rp"]), r["status_paket"], int(r["id"])
                    ),
                )
            conn.commit()
            conn.close()
            st.success("✅ Perubahan paket berhasil disimpan!")
            st.rerun()

        sel_p_ids = edited_p_df[edited_p_df["Pilih"] == True]["id"].tolist()
        if bp2.button(f"🗑️ Hapus Paket Terceklis ({len(sel_p_ids)})", use_container_width=True):
            if sel_p_ids:
                conn = get_connection()
                placeholders = ",".join(["?"] * len(sel_p_ids))
                conn.execute(f"DELETE FROM packages WHERE id IN ({placeholders})", sel_p_ids)
                conn.commit()
                conn.close()
                st.success(f"✅ {len(sel_p_ids)} paket berhasil dihapus.")
                st.rerun()

    # ==========================================================================
    # TAB 4: PENGATURAN DATA INDUK TERINTEGRASI KE SEMUA SISTEM
    # ==========================================================================
    with tab_induk:
        st.subheader("⚙️ Pengaturan Data Induk Sistem (Terintegrasi ke Registrasi, Member & CAT BKN)")
        st.caption("Setiap perubahan pada Data Induk otomatis tersinkronisasi ke seluruh formulir registrasi, profil member, dan mesin CAT BKN.")

        grup_map = {
            "1. Pilih Paket Keanggotaan": "PAKET_KEANGGOTAAN",
            "2. Mode Waktu CAT (Diktum F.2 & G.3)": "MODE_WAKTU_CAT",
            "3. Jenis Penetapan Formasi": "JENIS_FORMASI",
        }
        pilih_grup_label = st.selectbox("Pilih Kelompok Data Induk:", list(grup_map.keys()))
        grup_kode = grup_map[pilih_grup_label]

        with st.form("form_tambah_data_induk"):
            di1, di2, di3, di4 = st.columns([1, 2, 1, 1])
            new_kode = di1.text_input("Kode Item*", placeholder="KODE_UNIK")
            new_label = di2.text_input("Label Tampilan di Sistem*", placeholder="Nama pilihan yang tampil ke user")
            new_val = di3.text_input("Parameter Sistem", placeholder="100|90 atau 65|80|166|0")
            new_urut = di4.number_input("Urutan", min_value=1, max_value=99, value=10)
            if st.form_submit_button("➕ Tambah Item Data Induk", type="primary"):
                if new_kode.strip() and new_label.strip():
                    conn = get_connection()
                    conn.execute(
                        """
                        INSERT OR REPLACE INTO master_settings (grup_induk, kode_item, label_item, nilai_konfigurasi, urutan, status_aktif)
                        VALUES (?, ?, ?, ?, ?, 'Aktif')
                        """,
                        (grup_kode, new_kode.strip().upper(), new_label.strip(), new_val.strip(), int(new_urut)),
                    )
                    conn.commit()
                    conn.close()
                    st.success("✅ Item Data Induk berhasil ditambahkan dan langsung terintegrasi!")
                    st.rerun()

        conn = get_connection()
        df_induk = pd.read_sql_query(
            "SELECT id, kode_item, label_item, nilai_konfigurasi, urutan, status_aktif FROM master_settings WHERE grup_induk = ? ORDER BY urutan ASC, id ASC",
            conn,
            params=(grup_kode,),
        )
        conn.close()

        chk_induk = st.checkbox("☑️ Ceklis ALL Item Data Induk", key="chk_all_induk")
        df_induk.insert(0, "Pilih", chk_induk)
        edited_induk = st.data_editor(df_induk, use_container_width=True, hide_index=True, disabled=["id"], key="editor_induk")

        bi1, bi2 = st.columns(2)
        if bi1.button("💾 Simpan Perubahan Data Induk", use_container_width=True):
            conn = get_connection()
            for _, r in edited_induk.iterrows():
                conn.execute(
                    """
                    UPDATE master_settings
                    SET kode_item=?, label_item=?, nilai_konfigurasi=?, urutan=?, status_aktif=?
                    WHERE id=?
                    """,
                    (r["kode_item"], r["label_item"], r["nilai_konfigurasi"], int(r["urutan"]), r["status_aktif"], int(r["id"])),
                )
            conn.commit()
            conn.close()
            st.success("✅ Data Induk berhasil diperbarui di seluruh sistem!")
            st.rerun()

        sel_induk_ids = edited_induk[edited_induk["Pilih"] == True]["id"].tolist()
        if bi2.button(f"🗑️ Hapus Item Terceklis ({len(sel_induk_ids)})", use_container_width=True):
            if sel_induk_ids:
                conn = get_connection()
                placeholders = ",".join(["?"] * len(sel_induk_ids))
                conn.execute(f"DELETE FROM master_settings WHERE id IN ({placeholders})", sel_induk_ids)
                conn.commit()
                conn.close()
                st.success("✅ Item Data Induk berhasil dihapus.")
                st.rerun()

    # ==========================================================================
    # TAB 5: BERITA & PENGUMUMAN RESMI
    # ==========================================================================
    with tab_berita:
        st.subheader("📰 Publikasi Berita & Pengumuman Resmi Portal")
        with st.form("form_berita_baru"):
            b1, b2 = st.columns([1, 3])
            tipe_b = b1.selectbox("Kategori:", ["Pengumuman", "Regulasi Resmi", "Jadwal Try Out", "Info Aktivasi"])
            judul_b = b2.text_input("Judul Berita / Pengumuman*")
            ringkas_b = st.text_input("Ringkasan Singkat*")
            konten_b = st.text_area("Isi Lengkap Pengumuman*", height=110)
            if st.form_submit_button("📢 Terbitkan ke Portal Utama", type="primary"):
                if judul_b.strip() and konten_b.strip():
                    conn = get_connection()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute(
                        """
                        INSERT INTO news_announcements (tipe, judul, ringkasan, konten, penulis, status_publish, created_at)
                        VALUES (?, ?, ?, ?, ?, 'Terbit', ?)
                        """,
                        (tipe_b, judul_b.strip(), ringkas_b.strip(), konten_b.strip(), current_user["nama_lengkap"], now_str),
                    )
                    conn.commit()
                    conn.close()
                    st.success("✅ Berita/Pengumuman berhasil diterbitkan!")
                    st.rerun()

        st.dataframe(df_n[["id", "tipe", "judul", "penulis", "status_publish", "created_at"]], use_container_width=True, hide_index=True)
