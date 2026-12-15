# -*- coding: utf-8 -*-
"""
ui_admin_panel.py
Panel Lengkap Member Operator & Administrator Utama:
1. Manajemen Bank Soal (Template Excel & CSV, Upload Excel/CSV, Filter, Pencarian, Edit, Ceklis, Ceklis ALL, Hapus)
2. Manajemen Member & Verifikasi Pembayaran (Filter, Pencarian, Edit, Ceklis, Ceklis ALL, Hapus)
3. Pengaturan Paket Try Out (Input Paket, Filter, Pencarian, Edit, Ceklis, Ceklis ALL, Hapus)
4. Pengaturan Data Induk Terintegrasi (Pilih Paket Keanggotaan, Mode Waktu CAT, Jenis Penetapan Formasi)
5. Manajemen Berita & Pengumuman
"""

import io
from datetime import datetime
import pandas as pd
import streamlit as st

from database import get_connection, init_db
from config_regulasi import (
    DEFAULT_ADMIN_EMAIL,
    DIFFICULTY_LEVELS,
    KISI_KISI_SKD_2026,
    KISI_KISI_SKB_2026,
)


def _generate_template_df():
    return pd.DataFrame([
        {
            "kode_soal": "TWK-TPL-01",
            "jenis_ujian": "SKD",
            "kategori": "TWK",
            "sub_materi": "5) Bahasa Indonesia (Kebahasaan & Kemampuan Berbahasa)",
            "difficulty_level": "Intermediate (Menengah)",
            "pertanyaan": "Contoh pertanyaan TWK Bahasa Indonesia sesuai EYD V...",
            "opsi_a": "Pilihan A",
            "opsi_b": "Pilihan B (Benar)",
            "opsi_c": "Pilihan C",
            "opsi_d": "Pilihan D",
            "opsi_e": "Pilihan E",
            "kunci_jawaban": "B",
            "bobot_a": 0,
            "bobot_b": 5,
            "bobot_c": 0,
            "bobot_d": 0,
            "bobot_e": 0,
            "pembahasan": "Penjelasan lengkap jawaban benar B."
        },
        {
            "kode_soal": "TKP-TPL-01",
            "jenis_ujian": "SKD",
            "kategori": "TKP",
            "sub_materi": "1) Pelayanan Publik",
            "difficulty_level": "HOTS & FR (Tinggi / Field Report)",
            "pertanyaan": "Contoh studi kasus pelayanan publik TKP skala 1-5...",
            "opsi_a": "Opsi skor 2",
            "opsi_b": "Opsi skor 5 (Terbaik)",
            "opsi_c": "Opsi skor 3",
            "opsi_d": "Opsi skor 1",
            "opsi_e": "Opsi skor 4",
            "kunci_jawaban": "B",
            "bobot_a": 2,
            "bobot_b": 5,
            "bobot_c": 3,
            "bobot_d": 1,
            "bobot_e": 4,
            "pembahasan": "Opsi B mencerminkan pelayanan publik paling responsif dan solutif."
        }
    ])


def render_admin_operator_panel():
    init_db()
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-gold">PANEL KENDALI TERPUSAT</span>
        <h1>6. UI Member Operator & Administrator Utama</h1>
        <p>Kelola Bank Soal (Excel/CSV), Verifikasi Member, Pengaturan Paket, Data Induk Terintegrasi, serta Berita & Pengumuman.</p>
    </div>
    """, unsafe_allow_html=True)

    user = st.session_state.get("current_user")
    if not user or user.get("role") not in ["Admin", "Operator"]:
        st.warning(
            "🔒 Akses Terbatas: Silakan login menggunakan akun **Admin Utama** "
            "(`idihermansyah677@gmail.com`) atau **Operator** pada menu **2. UI Login & Registrasi Member**."
        )
        return

    tab_soal, tab_member, tab_paket, tab_induk, tab_berita = st.tabs([
        "📚 Bank Soal (Excel/CSV & CRUD)",
        "👥 Manajemen Member & Verifikasi",
        "📦 Pengaturan Paket Try Out",
        "⚙️ Pengaturan Data Induk Terintegrasi",
        "📰 Berita & Pengumuman"
    ])

    # ==========================================================================
    # TAB 1: MANAJEMEN BANK SOAL (TEMPLATE, UPLOAD EXCEL/CSV, FILTER, CEKLIS ALL)
    # ==========================================================================
    with tab_soal:
        st.subheader("Unduh Template & Upload Massal Bank Soal (Excel / CSV)")
        c_dl1, c_dl2, c_up = st.columns([1, 1, 2])
        tpl_df = _generate_template_df()

        with c_dl1:
            csv_bytes = tpl_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Template Soal (.CSV)",
                data=csv_bytes,
                file_name="template_bank_soal_cpns2026.csv",
                mime="text/csv",
                use_container_width=True
            )

        with c_dl2:
            excel_buf = io.BytesIO()
            with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
                tpl_df.to_excel(writer, index=False, sheet_name="BankSoal_2026")
            st.download_button(
                "⬇️ Template Soal (.XLSX)",
                data=excel_buf.getvalue(),
                file_name="template_bank_soal_cpns2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with c_up:
            uploaded_file = st.file_uploader("Upload File Soal (.xlsx / .xls / .csv)", type=["xlsx", "xls", "csv"], key="upload_bank_soal")
            if uploaded_file is not None:
                if st.button("🚀 Proses & Simpan Soal ke Database", type="primary"):
                    try:
                        if uploaded_file.name.lower().endswith(".csv"):
                            df_up = pd.read_csv(uploaded_file)
                        else:
                            df_up = pd.read_excel(uploaded_file)
                        conn = get_connection()
                        cur = conn.cursor()
                        now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        inserted = 0
                        for idx, r in df_up.iterrows():
                            kode = str(r.get("kode_soal") or f"IMP-{int(datetime.now().timestamp())}-{idx}")
                            cur.execute("""
                            INSERT OR REPLACE INTO bank_soal
                            (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                             opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                             bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                kode,
                                str(r.get("jenis_ujian", "SKD")),
                                str(r.get("kategori", "TWK")),
                                str(r.get("sub_materi", "1) Nasionalisme")),
                                str(r.get("difficulty_level", "Intermediate (Menengah)")),
                                str(r.get("pertanyaan", "")),
                                str(r.get("opsi_a", "")),
                                str(r.get("opsi_b", "")),
                                str(r.get("opsi_c", "")),
                                str(r.get("opsi_d", "")),
                                str(r.get("opsi_e", "")),
                                str(r.get("kunci_jawaban", "A")).strip().upper(),
                                int(r.get("bobot_a", 0) or 0),
                                int(r.get("bobot_b", 0) or 0),
                                int(r.get("bobot_c", 0) or 0),
                                int(r.get("bobot_d", 0) or 0),
                                int(r.get("bobot_e", 0) or 0),
                                str(r.get("pembahasan", "")),
                                now_s
                            ))
                            inserted += 1
                        conn.commit()
                        conn.close()
                        st.success(f"✅ Berhasil mengimpor {inserted} butir soal ke database!")
                        st.rerun()
                    except Exception as ex:
                        st.error(f"Gagal memproses file: {ex}")

        with st.expander("➕ Tambah Butir Soal Manual (KepmenPANRB 674/2026)"):
            with st.form("form_tambah_soal_manual"):
                fc1, fc2, fc3, fc4 = st.columns(4)
                in_kode = fc1.text_input("Kode Soal", value=f"SOAL-{int(datetime.now().timestamp())%100000}")
                in_jenis = fc2.selectbox("Jenis Ujian", ["SKD", "SKB"])
                in_kat = fc3.selectbox("Kategori", ["TWK", "TIU", "TKP", "SKB"])
                in_diff = fc4.selectbox("Tingkat Kesulitan", DIFFICULTY_LEVELS)

                sub_choices = KISI_KISI_SKD_2026.get(in_kat, KISI_KISI_SKB_2026)
                in_sub = st.selectbox("Sub-Materi Kisi-Kisi", sub_choices)
                in_tanya = st.text_area("Teks Pertanyaan Soal")
                oc1, oc2 = st.columns(2)
                in_oa = oc1.text_input("Opsi A")
                in_ob = oc2.text_input("Opsi B")
                oc3, oc4, oc5 = st.columns(3)
                in_oc = oc3.text_input("Opsi C")
                in_od = oc4.text_input("Opsi D")
                in_oe = oc5.text_input("Opsi E")
                in_kunci = st.selectbox("Kunci Jawaban", ["A", "B", "C", "D", "E"])
                in_bahas = st.text_area("Pembahasan Lengkap")
                if st.form_submit_button("💾 Simpan Soal Baru", type="primary"):
                    conn = get_connection()
                    conn.execute("""
                    INSERT OR REPLACE INTO bank_soal
                    (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                     opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                     bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        in_kode, in_jenis, in_kat, in_sub, in_diff, in_tanya,
                        in_oa, in_ob, in_oc, in_od, in_oe, in_kunci,
                        5 if in_kunci == "A" else 1,
                        5 if in_kunci == "B" else 1,
                        5 if in_kunci == "C" else 1,
                        5 if in_kunci == "D" else 1,
                        5 if in_kunci == "E" else 1,
                        in_bahas,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ))
                    conn.commit()
                    conn.close()
                    st.success("✅ Soal baru tersimpan!")
                    st.rerun()

        st.markdown("---")
        st.subheader("Tabel Bank Soal (Filter, Pencarian, Edit, Ceklis, Ceklis ALL, Hapus)")
        f1, f2, f3 = st.columns([1, 1, 2])
        flt_kat = f1.selectbox("Filter Kategori:", ["SEMUA", "TWK", "TIU", "TKP", "SKB"], key="flt_soal_kat")
        flt_diff = f2.selectbox("Filter Tingkat Kesulitan:", ["SEMUA"] + DIFFICULTY_LEVELS, key="flt_soal_diff")
        cari_soal = f3.text_input("🔍 Pencarian Kode / Pertanyaan / Sub-Materi:", key="cari_soal_txt")

        conn = get_connection()
        df_soal = pd.read_sql_query("SELECT * FROM bank_soal ORDER BY id DESC", conn)
        conn.close()

        if flt_kat != "SEMUA":
            df_soal = df_soal[df_soal["kategori"] == flt_kat]
        if flt_diff != "SEMUA":
            df_soal = df_soal[df_soal["difficulty_level"] == flt_diff]
        if cari_soal.strip():
            kw = cari_soal.strip().lower()
            df_soal = df_soal[
                df_soal["kode_soal"].str.lower().str.contains(kw, na=False) |
                df_soal["pertanyaan"].str.lower().str.contains(kw, na=False) |
                df_soal["sub_materi"].str.lower().str.contains(kw, na=False)
            ]

        ceklis_all_soal = st.checkbox("☑️ Ceklis ALL (Pilih Semua Soal Terfilter)", key="ceklis_all_soal")
        df_soal_view = df_soal[["id", "kode_soal", "kategori", "sub_materi", "difficulty_level", "pertanyaan", "kunci_jawaban"]].copy()
        df_soal_view.insert(0, "Pilih", ceklis_all_soal)

        edited_soal = st.data_editor(
            df_soal_view,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "kode_soal"],
            key="editor_bank_soal"
        )

        bs1, bs2 = st.columns(2)
        if bs1.button("💾 Simpan Perubahan Edit Tabel Soal"):
            conn = get_connection()
            for _, row in edited_soal.iterrows():
                conn.execute("""
                UPDATE bank_soal SET kategori=?, sub_materi=?, difficulty_level=?, pertanyaan=?, kunci_jawaban=?
                WHERE id=?
                """, (row["kategori"], row["sub_materi"], row["difficulty_level"], row["pertanyaan"], row["kunci_jawaban"], int(row["id"])))
            conn.commit()
            conn.close()
            st.success("✅ Perubahan pada tabel Bank Soal disimpan!")
            st.rerun()

        if bs2.button("🗑️ Hapus Soal Terceklis"):
            ids_del = edited_soal[edited_soal["Pilih"] == True]["id"].tolist()
            if ids_del:
                conn = get_connection()
                conn.executemany("DELETE FROM bank_soal WHERE id=?", [(int(i),) for i in ids_del])
                conn.commit()
                conn.close()
                st.success(f"🗑️ {len(ids_del)} soal berhasil dihapus.")
                st.rerun()
            else:
                st.warning("Centang minimal satu soal terlebih dahulu.")

    # ==========================================================================
    # TAB 2: MANAJEMEN MEMBER (FILTER, PENCARIAN, EDIT, CEKLIS, CEKLIS ALL, HAPUS)
    # ==========================================================================
    with tab_member:
        st.subheader("Tabel Member & Verifikasi Pembayaran")
        mf1, mf2, mf3 = st.columns([1, 1, 2])
        flt_role = mf1.selectbox("Filter Paket/Role:", [
            "SEMUA", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Operator", "Admin"
        ])
        flt_stat = mf2.selectbox("Filter Status:", ["SEMUA", "Aktif", "Menunggu Verifikasi Admin", "Nonaktif"])
        cari_mem = mf3.text_input("🔍 Pencarian Nama / Email / WhatsApp:")

        conn = get_connection()
        df_mem = pd.read_sql_query(
            "SELECT id, nama_lengkap, email, no_wa, role, nama_paket_terpilih, status_akun, mode_waktu_cat, jenis_formasi, created_at FROM users ORDER BY id DESC",
            conn
        )
        conn.close()

        if flt_role != "SEMUA":
            df_mem = df_mem[df_mem["role"] == flt_role]
        if flt_stat != "SEMUA":
            df_mem = df_mem[df_mem["status_akun"] == flt_stat]
        if cari_mem.strip():
            kw = cari_mem.strip().lower()
            df_mem = df_mem[
                df_mem["nama_lengkap"].str.lower().str.contains(kw, na=False) |
                df_mem["email"].str.lower().str.contains(kw, na=False) |
                df_mem["no_wa"].str.lower().str.contains(kw, na=False)
            ]

        ceklis_all_mem = st.checkbox("☑️ Ceklis ALL (Pilih Semua Member Terfilter)", key="ceklis_all_mem")
        df_mem_view = df_mem.copy()
        df_mem_view.insert(0, "Pilih", ceklis_all_mem)

        edited_mem = st.data_editor(
            df_mem_view,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "email", "created_at"],
            column_config={
                "role": st.column_config.SelectboxColumn("Paket / Role", options=[
                    "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Operator", "Admin"
                ]),
                "status_akun": st.column_config.SelectboxColumn("Status Akun", options=[
                    "Aktif", "Menunggu Verifikasi Admin", "Nonaktif"
                ])
            },
            key="editor_member"
        )

        bm1, bm2, bm3 = st.columns(3)
        if bm1.button("💾 Simpan Edit & Aktivasi Member", type="primary"):
            conn = get_connection()
            for _, r in edited_mem.iterrows():
                conn.execute("""
                UPDATE users SET nama_lengkap=?, no_wa=?, role=?, status_akun=?, mode_waktu_cat=?, jenis_formasi=?
                WHERE id=?
                """, (r["nama_lengkap"], r["no_wa"], r["role"], r["status_akun"], r["mode_waktu_cat"], r["jenis_formasi"], int(r["id"])))
            conn.commit()
            conn.close()
            st.success("✅ Data & status verifikasi member berhasil diperbarui!")
            st.rerun()

        if bm2.button("✅ Aktifkan Massal Member Terceklis"):
            ids_act = edited_mem[edited_mem["Pilih"] == True]["id"].tolist()
            if ids_act:
                conn = get_connection()
                conn.executemany("UPDATE users SET status_akun='Aktif' WHERE id=?", [(int(i),) for i in ids_act])
                conn.commit()
                conn.close()
                st.success(f"✅ {len(ids_act)} member telah diaktifkan!")
                st.rerun()

        if bm3.button("🗑️ Hapus Member Terceklis"):
            ids_del = edited_mem[
                (edited_mem["Pilih"] == True) &
                (edited_mem["email"].str.lower() != DEFAULT_ADMIN_EMAIL.lower())
            ]["id"].tolist()
            if ids_del:
                conn = get_connection()
                conn.executemany(
                    "DELETE FROM users WHERE id=? AND LOWER(email) != LOWER(?)",
                    [(int(i), DEFAULT_ADMIN_EMAIL) for i in ids_del]
                )
                conn.commit()
                conn.close()
                st.success(f"🗑️ {len(ids_del)} akun member dihapus (Akun Admin Utama tetap terlindungi).")
                st.rerun()
            else:
                st.warning("Tidak ada member non-admin yang dipilih.")

    # ==========================================================================
    # TAB 3: PENGATURAN PAKET TRY OUT (INPUT, FILTER, PENCARIAN, EDIT, CEKLIS ALL)
    # ==========================================================================
    with tab_paket:
        st.subheader("Input & Pengaturan Paket Try Out (Terintegrasi ke Form Registrasi)")
        with st.expander("➕ Tambah Paket Try Out Baru"):
            with st.form("form_paket_baru"):
                pc1, pc2, pc3 = st.columns(3)
                pk_kode = pc1.text_input("Kode Paket", value=f"PKT-{int(datetime.now().timestamp())%10000}")
                pk_nama = pc2.text_input("Nama Paket Try Out")
                pk_kat  = pc3.selectbox("Kategori Ujian", ["SKD", "SKB"])

                pc4, pc5, pc6 = st.columns(3)
                pk_role = pc4.selectbox("Hak Akses Role", [
                    "Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"
                ])
                pk_diff = pc5.selectbox("Tingkat Kesulitan Soal", DIFFICULTY_LEVELS)
                pk_stat = pc6.selectbox("Status", ["Aktif", "Nonaktif"])

                pc7, pc8, pc9, pc10 = st.columns(4)
                pk_soal = pc7.number_input("Jumlah Soal", min_value=10, max_value=110, value=110)
                pk_dur  = pc8.number_input("Durasi (Menit)", min_value=10, max_value=130, value=100)
                pk_sim  = pc9.number_input("Jumlah Simulasi", min_value=1, max_value=50, value=5)
                pk_hrg  = pc10.number_input("Harga (Rp)", min_value=0, step=1000, value=99000)

                pk_desk = st.text_input("Deskripsi Paket")
                if st.form_submit_button("💾 Simpan Paket Baru", type="primary"):
                    conn = get_connection()
                    conn.execute("""
                    INSERT OR REPLACE INTO paket_tryout
                    (kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level, jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, status_aktif, deskripsi)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (pk_kode, pk_nama, pk_kat, pk_role, pk_diff, int(pk_soal), int(pk_dur), int(pk_sim), int(pk_hrg), pk_stat, pk_desk))
                    conn.commit()
                    conn.close()
                    st.success("✅ Paket Try Out berhasil disimpan & otomatis tersinkron ke Form Registrasi!")
                    st.rerun()

        pf1, pf2 = st.columns([1, 2])
        flt_pk_role = pf1.selectbox("Filter Role Paket:", [
            "SEMUA", "Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"
        ])
        cari_pk = pf2.text_input("🔍 Pencarian Kode / Nama Paket:")

        conn = get_connection()
        df_pk = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id ASC", conn)
        conn.close()

        if flt_pk_role != "SEMUA":
            df_pk = df_pk[df_pk["role_akses"] == flt_pk_role]
        if cari_pk.strip():
            kw = cari_pk.strip().lower()
            df_pk = df_pk[df_pk["kode_paket"].str.lower().str.contains(kw) | df_pk["nama_paket"].str.lower().str.contains(kw)]

        ceklis_all_pk = st.checkbox("☑️ Ceklis ALL (Pilih Semua Paket Terfilter)", key="ceklis_all_pk")
        df_pk_view = df_pk.copy()
        df_pk_view.insert(0, "Pilih", ceklis_all_pk)

        edited_pk = st.data_editor(
            df_pk_view,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "kode_paket"],
            key="editor_paket"
        )

        bp1, bp2 = st.columns(2)
        if bp1.button("💾 Simpan Perubahan Paket"):
            conn = get_connection()
            for _, r in edited_pk.iterrows():
                conn.execute("""
                UPDATE paket_tryout SET nama_paket=?, kategori_ujian=?, role_akses=?, difficulty_level=?,
                jumlah_soal=?, durasi_menit=?, jumlah_simulasi=?, harga_rp=?, status_aktif=?, deskripsi=?
                WHERE id=?
                """, (
                    r["nama_paket"], r["kategori_ujian"], r["role_akses"], r["difficulty_level"],
                    int(r["jumlah_soal"]), int(r["durasi_menit"]), int(r["jumlah_simulasi"]),
                    int(r["harga_rp"]), r["status_aktif"], r["deskripsi"], int(r["id"])
                ))
            conn.commit()
            conn.close()
            st.success("✅ Pengaturan Paket berhasil diperbarui!")
            st.rerun()

        if bp2.button("🗑️ Hapus Paket Terceklis"):
            ids_del = edited_pk[edited_pk["Pilih"] == True]["id"].tolist()
            if ids_del:
                conn = get_connection()
                conn.executemany("DELETE FROM paket_tryout WHERE id=?", [(int(i),) for i in ids_del])
                conn.commit()
                conn.close()
                st.success(f"🗑️ {len(ids_del)} paket dihapus.")
                st.rerun()

    # ==========================================================================
    # TAB 4: PENGATURAN DATA INDUK TERINTEGRASI KE SEMUA SISTEM
    # ==========================================================================
    with tab_induk:
        st.subheader("Pengaturan Data Induk Terintegrasi (Sinkron ke Registrasi, Dashboard & CAT BKN)")
        grup_pilihan = st.selectbox(
            "Pilih Kategori Data Induk:",
            ["PAKET_KEANGGOTAAN", "MODE_WAKTU_CAT", "JENIS_FORMASI"],
            format_func=lambda x: {
                "PAKET_KEANGGOTAAN": "1. Pilih Paket Keanggotaan",
                "MODE_WAKTU_CAT": "2. Mode Waktu CAT (Diktum F.2 & G.3)",
                "JENIS_FORMASI": "3. Jenis Penetapan Formasi"
            }[x]
        )

        with st.form("form_tambah_induk"):
            ic1, ic2, ic3, ic4 = st.columns([1, 2, 1.5, 0.8])
            ind_kode = ic1.text_input("Kode Item", value=f"IND-{int(datetime.now().timestamp())%10000}")
            ind_label = ic2.text_input("Label Tampilan di Sistem")
            ind_val = ic3.text_input("Nilai / Parameter")
            ind_urut = ic4.number_input("Urutan", min_value=1, value=10)
            if st.form_submit_button("➕ Tambah Item Data Induk", type="primary"):
                if ind_label.strip():
                    conn = get_connection()
                    conn.execute("""
                    INSERT OR REPLACE INTO master_settings
                    (grup_induk, kode_item, label_item, nilai_konfigurasi, status_aktif, urutan)
                    VALUES (?, ?, ?, ?, 'Aktif', ?)
                    """, (grup_pilihan, ind_kode.strip(), ind_label.strip(), ind_val.strip(), int(ind_urut)))
                    conn.commit()
                    conn.close()
                    st.success("✅ Item data induk berhasil ditambahkan dan terintegrasi ke seluruh sistem!")
                    st.rerun()

        conn = get_connection()
        df_ind = pd.read_sql_query(
            "SELECT * FROM master_settings WHERE grup_induk = ? ORDER BY urutan ASC, id ASC",
            conn,
            params=[grup_pilihan]
        )
        conn.close()

        ceklis_all_ind = st.checkbox("☑️ Ceklis ALL Data Induk", key="ceklis_all_ind")
        df_ind_view = df_ind.copy()
        df_ind_view.insert(0, "Pilih", ceklis_all_ind)

        edited_ind = st.data_editor(
            df_ind_view,
            use_container_width=True,
            hide_index=True,
            disabled=["id", "grup_induk", "kode_item"],
            column_config={"status_aktif": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"])},
            key="editor_induk"
        )

        bi1, bi2 = st.columns(2)
        if bi1.button("💾 Simpan Perubahan Data Induk"):
            conn = get_connection()
            for _, r in edited_ind.iterrows():
                conn.execute("""
                UPDATE master_settings SET label_item=?, nilai_konfigurasi=?, status_aktif=?, urutan=?
                WHERE id=?
                """, (r["label_item"], r["nilai_konfigurasi"], r["status_aktif"], int(r["urutan"]), int(r["id"])))
            conn.commit()
            conn.close()
            st.success("✅ Perubahan Data Induk langsung terintegrasi ke seluruh sistem!")
            st.rerun()

        if bi2.button("🗑️ Hapus Item Data Induk Terceklis"):
            ids_del = edited_ind[edited_ind["Pilih"] == True]["id"].tolist()
            if ids_del:
                conn = get_connection()
                conn.executemany("DELETE FROM master_settings WHERE id=?", [(int(i),) for i in ids_del])
                conn.commit()
                conn.close()
                st.success(f"🗑️ {len(ids_del)} item data induk dihapus.")
                st.rerun()

    # ==========================================================================
    # TAB 5: BERITA & PENGUMUMAN
    # ==========================================================================
    with tab_berita:
        st.subheader("Publikasi Berita & Pengumuman Resmi")
        with st.form("form_berita_baru"):
            bc1, bc2 = st.columns([1, 3])
            b_tipe = bc1.selectbox("Tipe Informasi", ["Pengumuman", "Berita"])
            b_judul = bc2.text_input("Judul Berita / Pengumuman")
            b_ringkas = st.text_input("Ringkasan Singkat")
            b_isi = st.text_area("Isi Lengkap Berita / Pengumuman")
            if st.form_submit_button("📢 Terbitkan ke Portal Utama", type="primary"):
                if b_judul.strip():
                    conn = get_connection()
                    conn.execute("""
                    INSERT INTO berita_pengumuman (tipe, judul, ringkasan, isi_lengkap, penulis, status_publish, created_at)
                    VALUES (?, ?, ?, ?, ?, 'Terbit', ?)
                    """, (
                        b_tipe, b_judul.strip(), b_ringkas.strip(), b_isi.strip(),
                        user["nama_lengkap"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ))
                    conn.commit()
                    conn.close()
                    st.success("✅ Berita/Pengumuman berhasil diterbitkan!")
                    st.rerun()

        conn = get_connection()
        df_brt = pd.read_sql_query(
            "SELECT id, tipe, judul, ringkasan, status_publish, created_at FROM berita_pengumuman ORDER BY id DESC",
            conn
        )
        conn.close()
        st.dataframe(df_brt, use_container_width=True, hide_index=True)
