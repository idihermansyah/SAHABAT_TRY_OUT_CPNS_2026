"""
MODUL PANEL KENDALI ADMIN & MEMBER OPERATOR (ui_admin_panel.py)
Mencakup: Bank Soal (Excel/CSV & CRUD), Manajemen Member, Pengaturan Paket,
Pengaturan Data Induk Terintegrasi, dan Berita & Pengumuman.
"""
import os
from datetime import datetime
import pandas as pd
import streamlit as st
from database import get_connection, get_master_options, log_activity


def render_admin_operator_panel(active_user: dict, app_root: str):
    st.title("🛡️ Panel Kendali Admin & Member Operator")
    st.caption(
        f"Operator Aktif: **{active_user['nama_lengkap']}** ({active_user['email']}) • "
        "Seluruh perubahan tersimpan permanen ke database."
    )

    tab_soal, tab_member, tab_paket, tab_induk, tab_berita = st.tabs([
        "📚 Bank Soal (Excel/CSV & CRUD)",
        "👥 Manajemen Member & Admin",
        "📦 Pengaturan Paket Try Out",
        "🗂️ Pengaturan Data Induk Sistem",
        "📢 Berita & Pengumuman",
    ])

    # --------------------------------------------------------------------------
    # TAB 1: BANK SOAL (TEMPLATE EXCEL/CSV, UPLOAD, FILTER, CARI, EDIT, CEKLIS ALL, HAPUS)
    # --------------------------------------------------------------------------
    with tab_soal:
        st.subheader("Template & Unggah Massal Bank Soal (Excel / CSV)")
        dl1, dl2, up_col = st.columns([1, 1, 2])
        p_xlsx = os.path.join(app_root, "Template_Soal_CPNS_2026.xlsx")
        p_csv = os.path.join(app_root, "Template_Soal_CPNS_2026.csv")
        if os.path.exists(p_xlsx):
            with open(p_xlsx, "rb") as fx:
                dl1.download_button(
                    "📥 Unduh Template Excel (.xlsx)",
                    fx,
                    file_name="Template_Soal_CPNS_2026.xlsx",
                    use_container_width=True,
                )
        if os.path.exists(p_csv):
            with open(p_csv, "rb") as fc:
                dl2.download_button(
                    "📥 Unduh Template CSV (.csv)",
                    fc,
                    file_name="Template_Soal_CPNS_2026.csv",
                    use_container_width=True,
                )

        uploaded_file = up_col.file_uploader("Unggah File Soal (.xlsx atau .csv):", type=["xlsx", "csv"])
        if uploaded_file is not None:
            if st.button("🚀 Proses & Simpan Soal ke Database", type="primary"):
                try:
                    df_up = (
                        pd.read_excel(uploaded_file)
                        if uploaded_file.name.endswith(".xlsx")
                        else pd.read_csv(uploaded_file)
                    )
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    inserted = 0
                    for _, r in df_up.iterrows():
                        j_tes_up = str(r["jenis_tes"]).strip().upper()
                        b_list = [
                            int(r["bobot_a"]),
                            int(r["bobot_b"]),
                            int(r["bobot_c"]),
                            int(r["bobot_d"]),
                            int(r["bobot_e"]),
                        ]
                        if j_tes_up == "TKP" and sorted(b_list) != [1, 2, 3, 4, 5]:
                            raise ValueError(
                                f"Soal TKP '{r['kode_soal']}' wajib memiliki bobot berjenjang tepat 1, 2, 3, 4, dan 5 (ditemukan: {b_list})."
                            )
                        conn.execute("""
                            INSERT OR REPLACE INTO questions (
                                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                                pembahasan, status_soal, created_by, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', ?, ?)
                        """, (
                            str(r["kode_soal"]), str(r["jenis_tes"]), str(r["sub_materi"]), str(r["difficulty_level"]),
                            str(r["pertanyaan"]), str(r["opsi_a"]), str(r["opsi_b"]), str(r["opsi_c"]),
                            str(r["opsi_d"]), str(r["opsi_e"]), int(r["bobot_a"]), int(r["bobot_b"]),
                            int(r["bobot_c"]), int(r["bobot_d"]), int(r["bobot_e"]), str(r["pembahasan"]),
                            active_user["email"], now
                        ))
                        inserted += 1
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "IMPORT_SOAL", f"Mengunggah {inserted} soal dari {uploaded_file.name}")
                    st.success(f"✅ Berhasil menyimpan {inserted} butir soal ke database!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses file: {e}")

        st.divider()
        conn = get_connection()
        df_q = pd.read_sql_query(
            "SELECT id, kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan, status_soal FROM questions ORDER BY id DESC",
            conn,
        )
        conn.close()

        qf1, qf2, qf3 = st.columns([1, 1.2, 1.8])
        flt_tes = qf1.selectbox("Filter Jenis Tes:", ["Semua", "TWK", "TIU", "TKP", "SKB"])
        flt_lvl = qf2.selectbox("Filter Tingkat Kesulitan:", ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"])
        src_q = qf3.text_input("🔎 Cari Kode / Sub-Materi / Teks Soal:", placeholder="Ketik kata kunci soal...")

        if flt_tes != "Semua":
            df_q = df_q[df_q["jenis_tes"] == flt_tes]
        if flt_lvl != "Semua":
            df_q = df_q[df_q["difficulty_level"] == flt_lvl]
        if src_q.strip():
            s_low = src_q.lower()
            df_q = df_q[
                df_q["kode_soal"].str.lower().str.contains(s_low)
                | df_q["sub_materi"].str.lower().str.contains(s_low)
                | df_q["pertanyaan"].str.lower().str.contains(s_low)
            ]

        ceklis_all_q = st.checkbox("☑️ Ceklis ALL Bank Soal", key="check_all_q")
        df_q.insert(0, "Pilih", ceklis_all_q)
        ed_q = st.data_editor(
            df_q,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "difficulty_level": st.column_config.SelectboxColumn(
                    "Level", options=["Basic / Standard", "Intermediate", "HOTS & FR"]
                ),
                "status_soal": st.column_config.SelectboxColumn("Status", options=["Terbit", "Draft"]),
            },
            key="editor_bank_soal",
        )
        qb1, qb2, _ = st.columns([1.2, 1.2, 2])
        if qb1.button("✏️ Simpan Edit Bank Soal", use_container_width=True):
            conn = get_connection()
            for _, r in ed_q.iterrows():
                conn.execute(
                    "UPDATE questions SET sub_materi=?, difficulty_level=?, pertanyaan=?, status_soal=? WHERE id=?",
                    (r["sub_materi"], r["difficulty_level"], r["pertanyaan"], r["status_soal"], int(r["id"])),
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_SOAL", "Memperbarui data bank soal via tabel")
            st.success("✅ Perubahan bank soal tersimpan ke database!")
            st.rerun()
        sel_q_ids = ed_q[ed_q["Pilih"] == True]["id"].tolist()
        if qb2.button(
            f"🗑️ Hapus Soal Terpilih ({len(sel_q_ids)})",
            type="primary",
            use_container_width=True,
            disabled=len(sel_q_ids) == 0,
        ):
            conn = get_connection()
            conn.executemany("DELETE FROM questions WHERE id=?", [(int(i),) for i in sel_q_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_SOAL", f"Menghapus {len(sel_q_ids)} butir soal")
            st.warning(f"🗑️ {len(sel_q_ids)} soal berhasil dihapus.")
            st.rerun()

    # --------------------------------------------------------------------------
    # TAB 2: MANAJEMEN MEMBER (FILTER, CARI, EDIT, CEKLIS ALL, HAPUS)
    # --------------------------------------------------------------------------
    with tab_member:
        st.subheader("Manajemen Data Member, Operator & Admin Utama")
        st.info(
            "💳 Info Konfirmasi Pembayaran Resmi: **BRI `5733 0102 0163 535` An. Idi Hermansyah** / "
            "**BSI `1171168879` An. Idi Hermansyah** (Verifikasi Admin: `idihermansyah677@gmail.com` / WA `085290324023`)."
        )
        conn = get_connection()
        df_m = pd.read_sql_query(
            "SELECT id, nik, nama_lengkap, email, no_hp, role_tier, jenis_formasi, status_akun, created_at FROM users ORDER BY id DESC",
            conn,
        )
        conn.close()

        opsi_paket_all = get_master_options(
            "PAKET_KEANGGOTAAN",
            ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"],
        )
        opsi_role_all = opsi_paket_all + ["Member Operator", "Admin Utama"]

        mf1, mf2, mf3 = st.columns([1.2, 1.1, 1.7])
        flt_m_role = mf1.selectbox("Filter Role Member:", ["Semua"] + opsi_role_all)
        flt_m_stat = mf2.selectbox("Filter Status Akun:", ["Semua", "Menunggu Verifikasi", "Aktif", "Nonaktif"])
        src_m = mf3.text_input("🔎 Cari Nama / Email / ID Peserta:", placeholder="Ketik nama atau email member...")

        if flt_m_role != "Semua":
            df_m = df_m[df_m["role_tier"] == flt_m_role]
        if flt_m_stat != "Semua":
            df_m = df_m[df_m["status_akun"] == flt_m_stat]
        if src_m.strip():
            m_low = src_m.lower()
            df_m = df_m[
                df_m["nama_lengkap"].str.lower().str.contains(m_low)
                | df_m["email"].str.lower().str.contains(m_low)
                | df_m["nik"].str.lower().str.contains(m_low)
            ]

        ceklis_all_m = st.checkbox("☑️ Ceklis ALL Member", key="check_all_m")
        df_m.insert(0, "Pilih", ceklis_all_m)
        ed_m = st.data_editor(
            df_m,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "nik": st.column_config.TextColumn("ID Peserta", disabled=True),
                "role_tier": st.column_config.SelectboxColumn("Role Tier", options=opsi_role_all),
                "status_akun": st.column_config.SelectboxColumn(
                    "Status", options=["Menunggu Verifikasi", "Aktif", "Nonaktif"]
                ),
            },
            key="editor_member_op",
        )
        mb1, mb2, _ = st.columns([1.2, 1.2, 2])
        if mb1.button("✏️ Simpan Edit Member", use_container_width=True):
            conn = get_connection()
            for _, r in ed_m.iterrows():
                conn.execute(
                    "UPDATE users SET nama_lengkap=?, role_tier=?, status_akun=? WHERE id=?",
                    (r["nama_lengkap"], r["role_tier"], r["status_akun"], int(r["id"])),
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_MEMBER", "Memperbarui data role/status member")
            st.success("✅ Perubahan data member tersimpan permanen!")
            st.rerun()
        sel_m_ids = ed_m[ed_m["Pilih"] == True]["id"].tolist()
        if mb2.button(
            f"🗑️ Hapus Member Terpilih ({len(sel_m_ids)})",
            type="primary",
            use_container_width=True,
            disabled=len(sel_m_ids) == 0,
        ):
            conn = get_connection()
            conn.executemany(
                "DELETE FROM users WHERE id=? AND email != 'idihermansyah677@gmail.com'",
                [(int(i),) for i in sel_m_ids],
            )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_MEMBER", f"Menghapus {len(sel_m_ids)} akun member")
            st.warning(f"🗑️ {len(sel_m_ids)} member terpilih berhasil dihapus (Akun Admin Utama dilindungi).")
            st.rerun()

    # --------------------------------------------------------------------------
    # TAB 3: PENGATURAN PAKET (INPUT, FILTER, CARI, EDIT, CEKLIS ALL, HAPUS)
    # --------------------------------------------------------------------------
    with tab_paket:
        st.subheader("Input & Pengaturan Paket Try Out (Tersimpan Permanen ke DB)")
        opsi_tier_paket = get_master_options(
            "PAKET_KEANGGOTAAN",
            ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"],
        )
        with st.form("form_tambah_paket"):
            p1, p2, p3 = st.columns(3)
            p_kode = p1.text_input("Kode Paket*:", placeholder="Contoh: PKT-GOLD-2026B")
            p_nama = p2.text_input("Nama Paket*:", placeholder="Contoh: Paket Intensif SKD & SKB Batch 2")
            p_tier = p3.selectbox("Role Tier Akses*:", opsi_tier_paket)
            p4, p5, p6, p7 = st.columns(4)
            p_kat = p4.selectbox("Kategori Ujian:", ["SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"])
            p_jml_to = p5.number_input("Jumlah Try Out (Paket):", min_value=1, max_value=100, value=5)
            p_soal = p6.number_input("Jumlah Soal / Sesi:", min_value=10, max_value=110, value=110)
            p_dur = p7.number_input("Durasi (Menit):", min_value=10, max_value=130, value=100)
            p_harga = st.number_input("Harga Paket (Rp):", min_value=0, value=149000, step=5000)
            p_desk = st.text_input("Deskripsi Singkat Paket*:", placeholder="Keterangan fasilitas & kuota try out...")
            if st.form_submit_button("➕ Simpan Paket Baru ke Database", type="primary"):
                if p_kode.strip() and p_nama.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT OR REPLACE INTO packages (
                            kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout, jumlah_soal,
                            durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                    """, (
                        p_kode.strip(),
                        p_nama.strip(),
                        p_kat,
                        p_tier,
                        int(p_jml_to),
                        int(p_soal),
                        int(p_dur),
                        int(p_harga),
                        p_desk.strip() or p_nama.strip(),
                        now,
                    ))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TAMBAH_PAKET", f"Menambah paket {p_kode} ({p_nama})")
                    st.success("✅ Paket baru berhasil disimpan dan tampil di Portal Umum!")
                    st.rerun()
                else:
                    st.error("Kode Paket dan Nama Paket wajib diisi.")

        st.divider()
        conn = get_connection()
        df_pkg_op = pd.read_sql_query(
            "SELECT id, kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout, jumlah_soal, durasi_menit, harga_rp, status_paket FROM packages ORDER BY id DESC",
            conn,
        )
        conn.close()

        pf1, pf2, pf3, pf4 = st.columns([1.2, 1.1, 1.0, 1.7])
        flt_p_tier = pf1.selectbox("Filter Role Tier:", ["Semua"] + opsi_tier_paket, key="flt_p_tier")
        flt_p_kat = pf2.selectbox("Filter Kategori:", ["Semua", "SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"], key="flt_p_kat")
        flt_p_stat = pf3.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"], key="flt_p_stat")
        src_p = pf4.text_input("🔎 Cari Kode / Nama Paket:", placeholder="Ketik kode atau nama paket...", key="src_p")

        if flt_p_tier != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["akses_tier"] == flt_p_tier]
        if flt_p_kat != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["kategori_ujian"] == flt_p_kat]
        if flt_p_stat != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["status_paket"] == flt_p_stat]
        if src_p.strip():
            p_low = src_p.lower()
            df_pkg_op = df_pkg_op[
                df_pkg_op["kode_paket"].str.lower().str.contains(p_low)
                | df_pkg_op["nama_paket"].str.lower().str.contains(p_low)
            ]

        ceklis_all_pkg = st.checkbox("☑️ Ceklis ALL Paket Try Out", key="check_all_pkg")
        df_pkg_op.insert(0, "Pilih", ceklis_all_pkg)
        ed_pkg = st.data_editor(
            df_pkg_op,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kode_paket": st.column_config.TextColumn("Kode Paket", disabled=True),
                "kategori_ujian": st.column_config.SelectboxColumn(
                    "Kategori", options=["SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"]
                ),
                "akses_tier": st.column_config.SelectboxColumn("Role Tier", options=opsi_tier_paket),
                "jumlah_tryout": st.column_config.NumberColumn("Jml Try Out", min_value=1, max_value=100),
                "jumlah_soal": st.column_config.NumberColumn("Soal", min_value=10, max_value=110),
                "durasi_menit": st.column_config.NumberColumn("Menit", min_value=10, max_value=130),
                "harga_rp": st.column_config.NumberColumn("Harga (Rp)", min_value=0),
                "status_paket": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_paket_op",
        )
        pk_b1, pk_b2, _ = st.columns([1.2, 1.2, 2])
        if pk_b1.button("✏️ Simpan Edit Paket", use_container_width=True):
            conn = get_connection()
            for _, r in ed_pkg.iterrows():
                conn.execute(
                    "UPDATE packages SET nama_paket=?, kategori_ujian=?, akses_tier=?, jumlah_tryout=?, jumlah_soal=?, durasi_menit=?, harga_rp=?, status_paket=? WHERE id=?",
                    (
                        r["nama_paket"],
                        r["kategori_ujian"],
                        r["akses_tier"],
                        int(r["jumlah_tryout"]),
                        int(r["jumlah_soal"]),
                        int(r["durasi_menit"]),
                        int(r["harga_rp"]),
                        r["status_paket"],
                        int(r["id"]),
                    ),
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_PAKET", "Memperbarui pengaturan paket Try Out via tabel")
            st.success("✅ Perubahan pengaturan paket tersimpan permanen!")
            st.rerun()
        sel_pkg_ids = ed_pkg[ed_pkg["Pilih"] == True]["id"].tolist()
        if pk_b2.button(
            f"🗑️ Hapus Paket Terpilih ({len(sel_pkg_ids)})",
            type="primary",
            use_container_width=True,
            disabled=len(sel_pkg_ids) == 0,
        ):
            conn = get_connection()
            conn.executemany("DELETE FROM packages WHERE id=?", [(int(i),) for i in sel_pkg_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_PAKET", f"Menghapus {len(sel_pkg_ids)} paket Try Out")
            st.warning(f"🗑️ {len(sel_pkg_ids)} paket Try Out berhasil dihapus.")
            st.rerun()

    # --------------------------------------------------------------------------
    # TAB 4: PENGATURAN DATA INDUK TERINTEGRASI KE SELURUH SISTEM
    # --------------------------------------------------------------------------
    with tab_induk:
        st.subheader("🗂️ Pengaturan Data Induk Terintegrasi (Paket Keanggotaan, Mode Waktu CAT & Jenis Formasi)")
        st.caption(
            "Perubahan pada Data Induk otomatis tersinkronisasi ke Formulir Registrasi, Manajemen Member, "
            "Pengaturan Paket, dan Simulasi CAT BKN."
        )

        KATEGORI_INDUK_MAP = {
            "PAKET_KEANGGOTAAN": "Pilih Paket Keanggotaan (Role Tier)",
            "MODE_WAKTU_CAT": "Mode Waktu CAT (Diktum F.2 & G.3)",
            "JENIS_FORMASI": "Jenis Penetapan Formasi",
        }

        with st.form("form_tambah_data_induk"):
            di1, di2, di3, di4 = st.columns([1.3, 1.0, 1.5, 0.9])
            di_kat = di1.selectbox(
                "Kategori Data Induk*:",
                list(KATEGORI_INDUK_MAP.keys()),
                format_func=lambda k: KATEGORI_INDUK_MAP[k],
            )
            di_kode = di2.text_input("Kode Item*:", placeholder="Contoh: FORMASI-KHUSUS")
            di_nama = di3.text_input("Nama Pilihan Tampil*:", placeholder="Contoh: Putra/Putri Kalimantan")
            di_val = di4.number_input("Parameter Angka:", min_value=0, max_value=500, value=0)
            di_ket = st.text_input("Keterangan / Dasar Regulasi:", placeholder="Catatan regulasi atau deskripsi singkat...")
            if st.form_submit_button("➕ Simpan ke Data Induk Sistem", type="primary"):
                if di_kode.strip() and di_nama.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT OR REPLACE INTO master_settings (
                            kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif, created_at
                        ) VALUES (?, ?, ?, ?, ?, 'Aktif', ?)
                    """, (di_kat, di_kode.strip().upper(), di_nama.strip(), int(di_val), di_ket.strip(), now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TAMBAH_DATA_INDUK", f"Menambah {di_kat}: {di_nama}")
                    st.success(f"✅ Data induk '{di_nama}' berhasil disimpan dan langsung aktif di seluruh sistem!")
                    st.rerun()
                else:
                    st.error("Kode Item dan Nama Pilihan wajib diisi.")

        st.divider()
        conn = get_connection()
        df_induk = pd.read_sql_query(
            "SELECT id, kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif FROM master_settings ORDER BY kategori_induk ASC, id ASC",
            conn,
        )
        conn.close()

        inf1, inf2, inf3 = st.columns([1.4, 1.0, 1.6])
        flt_in_kat = inf1.selectbox(
            "Filter Kategori Induk:",
            ["Semua"] + list(KATEGORI_INDUK_MAP.keys()),
            format_func=lambda k: "Semua Kategori Induk" if k == "Semua" else KATEGORI_INDUK_MAP[k],
            key="flt_in_kat",
        )
        flt_in_stat = inf2.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"], key="flt_in_stat")
        src_in = inf3.text_input("🔎 Cari Kode / Nama Data Induk:", placeholder="Ketik kata kunci data induk...", key="src_in")

        if flt_in_kat != "Semua":
            df_induk = df_induk[df_induk["kategori_induk"] == flt_in_kat]
        if flt_in_stat != "Semua":
            df_induk = df_induk[df_induk["status_aktif"] == flt_in_stat]
        if src_in.strip():
            in_low = src_in.lower()
            df_induk = df_induk[
                df_induk["kode_item"].str.lower().str.contains(in_low)
                | df_induk["nama_item"].str.lower().str.contains(in_low)
                | df_induk["keterangan"].str.lower().str.contains(in_low)
            ]

        ceklis_all_in = st.checkbox("☑️ Ceklis ALL Data Induk", key="check_all_in")
        df_induk.insert(0, "Pilih", ceklis_all_in)
        ed_induk = st.data_editor(
            df_induk,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kategori_induk": st.column_config.SelectboxColumn(
                    "Kategori Induk", options=list(KATEGORI_INDUK_MAP.keys())
                ),
                "kode_item": st.column_config.TextColumn("Kode Item", disabled=True),
                "nama_item": st.column_config.TextColumn("Nama Pilihan"),
                "nilai_numerik": st.column_config.NumberColumn("Parameter", min_value=0, max_value=500),
                "keterangan": st.column_config.TextColumn("Keterangan"),
                "status_aktif": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_data_induk",
        )
        in_b1, in_b2, _ = st.columns([1.3, 1.3, 1.8])
        if in_b1.button("✏️ Simpan Edit Data Induk", use_container_width=True):
            conn = get_connection()
            for _, r in ed_induk.iterrows():
                conn.execute(
                    "UPDATE master_settings SET kategori_induk=?, nama_item=?, nilai_numerik=?, keterangan=?, status_aktif=? WHERE id=?",
                    (r["kategori_induk"], r["nama_item"], int(r["nilai_numerik"]), r["keterangan"], r["status_aktif"], int(r["id"])),
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_DATA_INDUK", "Memperbarui Data Induk Sistem")
            st.success("✅ Perubahan Data Induk tersimpan & langsung terintegrasi ke seluruh form sistem!")
            st.rerun()
        sel_in_ids = ed_induk[ed_induk["Pilih"] == True]["id"].tolist()
        if in_b2.button(
            f"🗑️ Hapus Data Induk ({len(sel_in_ids)})",
            type="primary",
            use_container_width=True,
            disabled=len(sel_in_ids) == 0,
        ):
            conn = get_connection()
            conn.executemany("DELETE FROM master_settings WHERE id=?", [(int(i),) for i in sel_in_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_DATA_INDUK", f"Menghapus {len(sel_in_ids)} item Data Induk")
            st.warning(f"🗑️ {len(sel_in_ids)} item Data Induk berhasil dihapus.")
            st.rerun()

    # --------------------------------------------------------------------------
    # TAB 5: BERITA & PENGUMUMAN
    # --------------------------------------------------------------------------
    with tab_berita:
        st.subheader("Publikasi Berita & Pengumuman Resmi CPNS 2026")
        with st.form("form_tambah_berita"):
            b1, b2, b3 = st.columns([1, 2, 1])
            b_jenis = b1.selectbox("Jenis Konten:", ["Pengumuman", "Berita"])
            b_judul = b2.text_input("Judul Berita / Pengumuman*:", placeholder="Contoh: Jadwal Simulasi Akbar SKD Nasional 2026")
            b_prio = b3.selectbox("Prioritas:", ["Penting", "Normal"])
            b_ringkas = st.text_input("Ringkasan Singkat*:", placeholder="Tampil di kartu depan Portal Umum...")
            b_isi = st.text_area("Isi Lengkap Berita / Pengumuman*:", height=90)
            if st.form_submit_button("📢 Terbitkan ke Portal Umum", type="primary"):
                if b_judul.strip() and b_isi.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT INTO news_announcements (
                            jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, 'Terbit', ?)
                    """, (b_jenis, b_judul.strip(), b_ringkas.strip() or b_judul.strip(), b_isi.strip(), b_prio, active_user["email"], now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TERBIT_BERITA", f"Menerbitkan {b_jenis}: {b_judul}")
                    st.success("✅ Berita/Pengumuman berhasil diterbitkan dan tersimpan di database!")
                    st.rerun()
                else:
                    st.error("Judul dan Isi Lengkap wajib diisi.")

        st.divider()
        conn = get_connection()
        df_news_op = pd.read_sql_query(
            "SELECT id, jenis_konten, judul, prioritas, status_tayang, penulis_email, created_at FROM news_announcements ORDER BY id DESC",
            conn,
        )
        conn.close()
        ceklis_all_news = st.checkbox("☑️ Ceklis ALL Berita/Pengumuman", key="check_all_news")
        df_news_op.insert(0, "Pilih", ceklis_all_news)
        ed_news = st.data_editor(
            df_news_op,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "status_tayang": st.column_config.SelectboxColumn("Status", options=["Terbit", "Arsip"]),
                "prioritas": st.column_config.SelectboxColumn("Prioritas", options=["Penting", "Normal"]),
            },
            key="editor_news_op",
        )
        nw_b1, nw_b2, _ = st.columns([1.2, 1.2, 2])
        if nw_b1.button("✏️ Simpan Edit Berita/Pengumuman", use_container_width=True):
            conn = get_connection()
            for _, r in ed_news.iterrows():
                conn.execute(
                    "UPDATE news_announcements SET judul=?, prioritas=?, status_tayang=? WHERE id=?",
                    (r["judul"], r["prioritas"], r["status_tayang"], int(r["id"])),
                )
            conn.commit()
            conn.close()
            st.success("✅ Perubahan berita/pengumuman tersimpan permanen!")
            st.rerun()
        sel_news_ids = ed_news[ed_news["Pilih"] == True]["id"].tolist()
        if nw_b2.button(
            f"🗑️ Hapus Konten Terpilih ({len(sel_news_ids)})",
            type="primary",
            use_container_width=True,
            disabled=len(sel_news_ids) == 0,
        ):
            conn = get_connection()
            conn.executemany("DELETE FROM news_announcements WHERE id=?", [(int(i),) for i in sel_news_ids])
            conn.commit()
            conn.close()
            st.warning(f"🗑️ {len(sel_news_ids)} konten berita/pengumuman berhasil dihapus.")
            st.rerun()
