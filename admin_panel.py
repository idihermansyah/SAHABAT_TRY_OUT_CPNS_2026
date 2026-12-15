# -*- coding: utf-8 -*-
"""
admin_panel.py
Panel Kontrol Multi-Role Enterprise untuk Administrator & Operator:
Dilengkapi fitur Pencarian Real-time, Filter Multi-Kriteria, Ceklis Satuan & Ceklis All,
Edit Data Terpadu, serta Hapus Satuan/Massal pada seluruh 5 modul manajemen:
1. 👥 Verifikasi & Data Member (Role / Hak Akses terintegrasi langsung dengan Paket Try Out)
2. 📦 Pengaturan Paket Try Out
3. 📚 Bank Soal & Impor Excel
4. 📰 Berita & Pengumuman
5. ⚙️ Data Induk Sistem
"""

import io
from datetime import datetime
import pandas as pd
import streamlit as st

from config_regulasi import (
    DIFFICULTY_LEVELS,
    KISI_KISI_SKD_2026,
    KISI_KISI_SKB_2026,
    ADMIN_WA_CONTACT,
    REKENING_PEMBAYARAN,
)
from database import get_connection


def generate_excel_template() -> bytes:
    """Membuat file template Excel (.xlsx) resmi untuk impor massal bank soal SKD & SKB."""
    cols = [
        "kode_soal", "jenis_ujian", "kategori", "sub_materi", "difficulty_level",
        "pertanyaan", "opsi_a", "opsi_b", "opsi_c", "opsi_d", "opsi_e",
        "kunci_jawaban", "bobot_a", "bobot_b", "bobot_c", "bobot_d", "bobot_e", "pembahasan"
    ]
    sample_rows = [
        [
            "TWK-101", "SKD", "TWK", "1) Nasionalisme", "Intermediate (Menengah)",
            "Contoh pertanyaan TWK mengenai wawasan kebangsaan...",
            "Opsi A", "Opsi B (Benar)", "Opsi C", "Opsi D", "Opsi E",
            "B", 0, 5, 0, 0, 0, "Penjelasan lengkap alasan jawaban B benar."
        ],
        [
            "TKP-101", "SKD", "TKP", "1) Pelayanan Publik", "HOTS & FR (Tinggi / Field Report)",
            "Contoh studi kasus pelayanan publik dengan bobot skala 1 sampai 5...",
            "Opsi A (Skor 2)", "Opsi B (Skor 5)", "Opsi C (Skor 1)", "Opsi D (Skor 3)", "Opsi E (Skor 4)",
            "B", 2, 5, 1, 3, 4, "Opsi B mencerminkan pelayanan publik responsif dan tuntas (skor 5)."
        ]
    ]
    df_tpl = pd.DataFrame(sample_rows, columns=cols)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_tpl.to_excel(writer, index=False, sheet_name="Template_Bank_Soal")
    return buf.getvalue()


def render_selectable_grid(df: pd.DataFrame, key_prefix: str, display_cols: list):
    """
    Merender tabel interaktif kelas enterprise dengan:
    - Tombol '☑️ Ceklis All' & '⬜ Batal Ceklis'
    - Kotak centang (checkbox) per baris
    - Indikator jumlah baris terfilter vs baris terceklis
    Mengembalikan daftar ID baris yang dicentang oleh Admin/Operator.
    """
    if df.empty:
        st.info("📭 Tidak ada data yang cocok dengan kata kunci pencarian atau filter saat ini.")
        return []

    check_all_state_key = f"{key_prefix}_check_all_val"
    if check_all_state_key not in st.session_state:
        st.session_state[check_all_state_key] = False

    b_col1, b_col2, b_col3 = st.columns([1.5, 1.5, 5.0])
    if b_col1.button("☑️ Ceklis All", key=f"{key_prefix}_btn_all", use_container_width=True):
        st.session_state[check_all_state_key] = True
        for row_id in df["id"].tolist():
            st.session_state[f"{key_prefix}_chk_{row_id}"] = True
        st.rerun()

    if b_col2.button("⬜ Batal Ceklis", key=f"{key_prefix}_btn_none", use_container_width=True):
        st.session_state[check_all_state_key] = False
        for row_id in df["id"].tolist():
            st.session_state[f"{key_prefix}_chk_{row_id}"] = False
        st.rerun()

    df_view = df[["id"] + display_cols].copy()
    df_view.insert(0, "Pilih", [
        st.session_state.get(f"{key_prefix}_chk_{rid}", st.session_state[check_all_state_key])
        for rid in df_view["id"].tolist()
    ])

    edited_df = st.data_editor(
        df_view,
        key=f"{key_prefix}_editor",
        use_container_width=True,
        hide_index=True,
        disabled=display_cols + ["id"],
        column_config={
            "Pilih": st.column_config.CheckboxColumn("☑️ Ceklis", default=False, width="small"),
            "id": st.column_config.NumberColumn("ID", width="small"),
        }
    )

    selected_ids = edited_df[edited_df["Pilih"] == True]["id"].tolist()
    for rid in df_view["id"].tolist():
        st.session_state[f"{key_prefix}_chk_{rid}"] = (rid in selected_ids)

    b_col3.markdown(
        f"<div style='padding-top:0.45rem; font-size:0.86rem; color:#475569;'>"
        f"📌 Menampilkan <b>{len(df)}</b> baris data &nbsp;|&nbsp; "
        f"<span style='color:#4F46E5; font-weight:700;'>Terceklis: {len(selected_ids)} item</span></div>",
        unsafe_allow_html=True
    )
    return selected_ids


def render_search_filter_bar(prefix: str, search_label: str, search_placeholder: str,
                             f1_label: str, f1_options: list,
                             f2_label: str, f2_options: list):
    """
    Merender bilah Pencarian, Filter 1, Filter 2, tombol '🔍 Cari' dan '🧹 Reset'
    secara seragam di seluruh 5 modul manajemen Admin/Operator.
    """
    c_s, c_f1, c_f2, c_btn1, c_btn2 = st.columns([3.0, 2.0, 2.0, 1.1, 1.1])
    q_val = c_s.text_input(search_label, key=f"{prefix}_q", placeholder=search_placeholder)
    f1_val = c_f1.selectbox(f1_label, f1_options, key=f"{prefix}_f1")
    f2_val = c_f2.selectbox(f2_label, f2_options, key=f"{prefix}_f2")

    c_btn1.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
    c_btn2.markdown("<div style='height:1.72rem;'></div>", unsafe_allow_html=True)
    c_btn1.button("🔍 Cari", key=f"{prefix}_btn_search", type="primary", use_container_width=True)
    if c_btn2.button("🧹 Reset", key=f"{prefix}_btn_reset", use_container_width=True):
        st.session_state[f"{prefix}_q"] = ""
        st.session_state[f"{prefix}_f1"] = f1_options[0]
        st.session_state[f"{prefix}_f2"] = f2_options[0]
        st.rerun()

    return q_val, f1_val, f2_val


def render_admin_operator_workspace(user_info: dict):
    """Merender seluruh antarmuka manajemen untuk Admin dan Operator."""
    role = user_info.get("role", "Operator")
    st.markdown(f"## 🛡️ Panel Manajemen {role} — Sahabat Try Out CPNS 2026")
    st.caption(f"Kontak Verifikasi Resmi: WA **{ADMIN_WA_CONTACT}** | Pembayaran: **{REKENING_PEMBAYARAN}**")

    tabs = [
        "📊 Ringkasan Sistem",
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "⚙️ Data Induk Sistem"
    ]
    if role == "Operator":
        tabs = tabs[:5]

    tab_objs = st.tabs(tabs)

    # ==========================================================================
    # TAB 1: RINGKASAN SISTEM
    # ==========================================================================
    with tab_objs[0]:
        conn = get_connection()
        total_users = conn.execute("SELECT COUNT(*) FROM users WHERE role != 'Admin'").fetchone()[0]
        pending_users = conn.execute("SELECT COUNT(*) FROM users WHERE status_akun != 'Aktif'").fetchone()[0]
        total_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
        total_ujian = conn.execute("SELECT COUNT(*) FROM riwayat_ujian").fetchone()[0]
        df_hist = pd.read_sql_query(
            "SELECT nama_peserta, nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_total, status_kelulusan, waktu_selesai "
            "FROM riwayat_ujian ORDER BY id DESC LIMIT 20", conn
        )
        conn.close()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Member Terdaftar", f"{total_users} Peserta")
        k2.metric("Menunggu Verifikasi", f"{pending_users} Akun")
        k3.metric("Total Koleksi Bank Soal", f"{total_soal} Butir")
        k4.metric("Total Sesi Ujian CAT", f"{total_ujian} Sesi")

        st.markdown("### 🏆 20 Riwayat Hasil Simulasi CAT Terbaru")
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

    # ==========================================================================
    # TAB 2: 👥 VERIFIKASI & DATA MEMBER (TERINTEGRASI DENGAN PAKET TRY OUT)
    # ==========================================================================
    with tab_objs[1]:
        st.markdown("### 👥 Manajemen Akun & Aktivasi Member (Terintegrasi Paket Try Out & Form Registrasi)")
        conn = get_connection()
        df_users = pd.read_sql_query(
            "SELECT id, nama_lengkap, email, no_wa, role, kode_paket_terpilih, nama_paket_terpilih, "
            "status_akun, mode_waktu_cat, jenis_formasi, created_at "
            "FROM users WHERE role != 'Admin' ORDER BY id DESC", conn
        )
        df_paket_ref = pd.read_sql_query(
            "SELECT id, kode_paket, nama_paket, role_akses, kategori_ujian, jumlah_soal, durasi_menit, harga_rp, status_aktif "
            "FROM paket_tryout ORDER BY id ASC", conn
        )
        conn.close()

        role_opts_filter = ["Semua Role"] + sorted(list(set(
            df_users["role"].dropna().tolist()
            + df_paket_ref["role_akses"].dropna().tolist()
            + ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Operator"]
        )))
        q_user, f_role, f_status = render_search_filter_bar(
            prefix="mbr",
            search_label="🔍 Pencarian Member",
            search_placeholder="Cari Nama / Email / WhatsApp / Kode & Nama Paket...",
            f1_label="Filter Role / Hak Akses Terintegrasi",
            f1_options=role_opts_filter,
            f2_label="Filter Status Akun",
            f2_options=["Semua Status", "Aktif", "Menunggu Verifikasi Admin", "Nonaktif"]
        )

        df_u_filtered = df_users.copy()
        if q_user:
            mask = (
                df_u_filtered["nama_lengkap"].str.contains(q_user, case=False, na=False)
                | df_u_filtered["email"].str.contains(q_user, case=False, na=False)
                | df_u_filtered["no_wa"].str.contains(q_user, case=False, na=False)
                | df_u_filtered["kode_paket_terpilih"].str.contains(q_user, case=False, na=False)
                | df_u_filtered["nama_paket_terpilih"].str.contains(q_user, case=False, na=False)
            )
            df_u_filtered = df_u_filtered[mask]
        if f_role != "Semua Role":
            df_u_filtered = df_u_filtered[df_u_filtered["role"] == f_role]
        if f_status != "Semua Status":
            df_u_filtered = df_u_filtered[df_u_filtered["status_akun"] == f_status]

        selected_user_ids = render_selectable_grid(
            df_u_filtered,
            key_prefix="tbl_member",
            display_cols=["nama_lengkap", "email", "no_wa", "role", "kode_paket_terpilih", "nama_paket_terpilih", "status_akun", "created_at"]
        )

        # Bilah Tombol Aksi: Aktivasi Massal, Edit Terpilih, Hapus Terceklis
        act_m1, act_m2, act_m3, act_m4 = st.columns([1.8, 1.8, 1.8, 2.6])
        if act_m1.button("✅ Aktifkan Terceklis", disabled=(len(selected_user_ids) == 0), type="primary", use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_user_ids)
            conn.execute(f"UPDATE users SET status_akun = 'Aktif' WHERE id IN ({placeholders})", selected_user_ids)
            conn.commit()
            conn.close()
            st.success(f"{len(selected_user_ids)} akun member berhasil diaktifkan!")
            st.rerun()

        if act_m2.button("✏️ Edit Member Terpilih", disabled=(len(selected_user_ids) != 1), use_container_width=True):
            st.session_state["edit_member_open"] = True

        if act_m3.button("🗑️ Hapus Terceklis", disabled=(len(selected_user_ids) == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_user_ids)
            conn.execute(f"DELETE FROM users WHERE id IN ({placeholders}) AND role != 'Admin'", selected_user_ids)
            conn.commit()
            conn.close()
            st.warning(f"{len(selected_user_ids)} akun member berhasil dihapus dari sistem.")
            st.rerun()

        # Panel Edit Detail Member Terintegrasi Penuh dengan Manajemen Paket Try Out & Form Registrasi
        if not df_u_filtered.empty:
            expand_member = st.session_state.get("edit_member_open", False) or (len(selected_user_ids) == 1)
            with st.expander("✏️ Edit Data Member & Sinkronisasi Paket Try Out / Role Hak Akses", expanded=expand_member):
                default_uid = selected_user_ids[0] if len(selected_user_ids) == 1 else df_u_filtered.iloc[0]["id"]
                uid_list = df_u_filtered["id"].tolist()
                sel_uid = st.selectbox(
                    "Pilih Member yang Akan Diedit",
                    options=uid_list,
                    index=uid_list.index(default_uid) if default_uid in uid_list else 0,
                    format_func=lambda x: f"ID #{x} — {df_u_filtered[df_u_filtered['id']==x].iloc[0]['nama_lengkap']} ({df_u_filtered[df_u_filtered['id']==x].iloc[0]['email']})"
                )
                row_u = df_u_filtered[df_u_filtered["id"] == sel_uid].iloc[0]

                # Bangun opsi sinkronisasi dua arah: Paket Try Out <-> Role / Hak Akses
                paket_active_df = df_paket_ref[df_paket_ref["status_aktif"] == "Aktif"]
                paket_choices = ["(Operator / Hak Akses Non-Paket)"] + [
                    f"{r['kode_paket']} | {r['nama_paket']} → [Role: {r['role_akses']} • Rp {r['harga_rp']:,}]"
                    for _, r in paket_active_df.iterrows()
                ]
                current_pkg_idx = 0
                for idx_p, label_p in enumerate(paket_choices):
                    if row_u["kode_paket_terpilih"] and label_p.startswith(str(row_u["kode_paket_terpilih"])):
                        current_pkg_idx = idx_p
                        break

                chosen_pkg_str = st.selectbox(
                    "📦 Paket Try Out Terintegrasi (Menentukan Role / Hak Akses Member Secara Otomatis)",
                    paket_choices,
                    index=current_pkg_idx,
                    key=f"pkg_sync_sel_{sel_uid}"
                )

                inferred_role = row_u["role"]
                inferred_kode = ""
                inferred_nama = ""
                if chosen_pkg_str != "(Operator / Hak Akses Non-Paket)":
                    kode_split = chosen_pkg_str.split(" | ")[0].strip()
                    match_p = paket_active_df[paket_active_df["kode_paket"] == kode_split]
                    if not match_p.empty:
                        inferred_kode = match_p.iloc[0]["kode_paket"]
                        inferred_nama = match_p.iloc[0]["nama_paket"]
                        inferred_role = match_p.iloc[0]["role_akses"]
                elif row_u["role"] == "Operator":
                    inferred_role = "Operator"

                with st.form("form_edit_member_terintegrasi"):
                    em1, em2, em3 = st.columns(3)
                    edit_nama = em1.text_input("Nama Lengkap", value=row_u["nama_lengkap"])
                    edit_wa = em2.text_input("Nomor WhatsApp", value=row_u["no_wa"])
                    status_opts = ["Aktif", "Menunggu Verifikasi Admin", "Nonaktif"]
                    edit_status = em3.selectbox(
                        "Status Aktivasi Akun",
                        status_opts,
                        index=status_opts.index(row_u["status_akun"]) if row_u["status_akun"] in status_opts else 0
                    )

                    dynamic_roles = sorted(list(set(
                        df_paket_ref["role_akses"].dropna().tolist()
                        + ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Operator"]
                    )))
                    em4, em5 = st.columns(2)
                    edit_role = em4.selectbox(
                        "Role / Hak Akses Terintegrasi",
                        dynamic_roles,
                        index=dynamic_roles.index(inferred_role) if inferred_role in dynamic_roles else 0
                    )
                    em5.text_input(
                        "Paket Try Out Terikat pada Akun",
                        value=f"{inferred_kode} — {inferred_nama}" if inferred_kode else "Tidak terikat paket khusus",
                        disabled=True
                    )

                    col_save_u, col_del_u = st.columns([3, 1])
                    if col_save_u.form_submit_button("💾 Simpan & Sinkronkan Hak Akses Member", type="primary", use_container_width=True):
                        conn = get_connection()
                        conn.execute("""
                        UPDATE users SET
                            nama_lengkap = ?, no_wa = ?, role = ?,
                            kode_paket_terpilih = ?, nama_paket_terpilih = ?, status_akun = ?
                        WHERE id = ?
                        """, (edit_nama.strip(), edit_wa.strip(), edit_role, inferred_kode, inferred_nama, edit_status, int(sel_uid)))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_member_open"] = False
                        st.success(f"Member '{edit_nama}' berhasil disinkronkan dengan Paket '{inferred_nama or edit_role}'!")
                        st.rerun()

                    if col_del_u.form_submit_button("🗑️ Hapus Member Ini", use_container_width=True):
                        conn = get_connection()
                        conn.execute("DELETE FROM users WHERE id = ? AND role != 'Admin'", (int(sel_uid),))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_member_open"] = False
                        st.warning(f"Member '{row_u['nama_lengkap']}' telah dihapus.")
                        st.rerun()

    # ==========================================================================
    # TAB 3: 📦 PENGATURAN PAKET TRY OUT (SEARCH + FILTER + CEKLIS + EDIT + HAPUS)
    # ==========================================================================
    with tab_objs[2]:
        st.markdown("### 📦 Manajemen Paket Try Out (Terintegrasi dengan Form Registrasi & Member)")
        conn = get_connection()
        df_pkg = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id ASC", conn)
        conn.close()

        q_pkg, f_kat_pkg, f_stat_pkg = render_search_filter_bar(
            prefix="pkg",
            search_label="🔍 Pencarian Paket Try Out",
            search_placeholder="Cari Kode / Nama / Role Paket...",
            f1_label="Filter Kategori Ujian",
            f1_options=["Semua Kategori", "SKD", "SKB"],
            f2_label="Filter Status Paket",
            f2_options=["Semua Status", "Aktif", "Nonaktif"]
        )

        df_pkg_filtered = df_pkg.copy()
        if q_pkg:
            df_pkg_filtered = df_pkg_filtered[
                df_pkg_filtered["kode_paket"].str.contains(q_pkg, case=False, na=False)
                | df_pkg_filtered["nama_paket"].str.contains(q_pkg, case=False, na=False)
                | df_pkg_filtered["role_akses"].str.contains(q_pkg, case=False, na=False)
            ]
        if f_kat_pkg != "Semua Kategori":
            df_pkg_filtered = df_pkg_filtered[df_pkg_filtered["kategori_ujian"] == f_kat_pkg]
        if f_stat_pkg != "Semua Status":
            df_pkg_filtered = df_pkg_filtered[df_pkg_filtered["status_aktif"] == f_stat_pkg]

        selected_pkg_ids = render_selectable_grid(
            df_pkg_filtered,
            key_prefix="tbl_paket",
            display_cols=["kode_paket", "nama_paket", "kategori_ujian", "role_akses", "difficulty_level", "jumlah_soal", "durasi_menit", "harga_rp", "status_aktif"]
        )

        ap1, ap2, ap3 = st.columns([1.8, 1.8, 4.4])
        if ap1.button("✏️ Edit Paket Terpilih", disabled=(len(selected_pkg_ids) != 1), use_container_width=True):
            st.session_state["edit_pkg_open"] = True

        if ap2.button("🗑️ Hapus Paket Terceklis", disabled=(len(selected_pkg_ids) == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_pkg_ids)
            conn.execute(f"DELETE FROM paket_tryout WHERE id IN ({placeholders})", selected_pkg_ids)
            conn.commit()
            conn.close()
            st.warning(f"{len(selected_pkg_ids)} paket Try Out berhasil dihapus.")
            st.rerun()

        if not df_pkg_filtered.empty:
            expand_pkg = st.session_state.get("edit_pkg_open", False) or (len(selected_pkg_ids) == 1)
            with st.expander("✏️ Edit Paket Try Out Terpilih (Otomatis Menyelaraskan Hak Akses Member)", expanded=expand_pkg):
                def_pid = selected_pkg_ids[0] if len(selected_pkg_ids) == 1 else df_pkg_filtered.iloc[0]["id"]
                pid_list = df_pkg_filtered["id"].tolist()
                sel_pid = st.selectbox(
                    "Pilih Paket untuk Diedit",
                    options=pid_list,
                    index=pid_list.index(def_pid) if def_pid in pid_list else 0,
                    format_func=lambda x: f"{df_pkg_filtered[df_pkg_filtered['id']==x].iloc[0]['kode_paket']} — {df_pkg_filtered[df_pkg_filtered['id']==x].iloc[0]['nama_paket']}"
                )
                rp = df_pkg_filtered[df_pkg_filtered["id"] == sel_pid].iloc[0]
                with st.form("form_edit_paket_existing"):
                    ep1, ep2, ep3 = st.columns(3)
                    e_kode = ep1.text_input("Kode Paket", value=rp["kode_paket"])
                    e_nama = ep2.text_input("Nama Paket", value=rp["nama_paket"])
                    e_kat = ep3.selectbox("Kategori", ["SKD", "SKB"], index=0 if rp["kategori_ujian"] == "SKD" else 1)

                    ep4, ep5, ep6 = st.columns(3)
                    role_choices = ["Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
                    e_role = ep4.selectbox("Role Akses", role_choices, index=role_choices.index(rp["role_akses"]) if rp["role_akses"] in role_choices else 0)
                    e_diff = ep5.selectbox("Tingkat Kesulitan", DIFFICULTY_LEVELS, index=DIFFICULTY_LEVELS.index(rp["difficulty_level"]) if rp["difficulty_level"] in DIFFICULTY_LEVELS else 0)
                    e_harga = ep6.number_input("Harga (Rp)", min_value=0, value=int(rp["harga_rp"]), step=5000)

                    ep7, ep8, ep9, ep10 = st.columns(4)
                    e_soal = ep7.number_input("Jumlah Soal", 5, 150, int(rp["jumlah_soal"]))
                    e_dur = ep8.number_input("Durasi (Menit)", 5, 180, int(rp["durasi_menit"]))
                    e_sim = ep9.number_input("Jumlah Simulasi", 1, 50, int(rp["jumlah_simulasi"]))
                    e_stat = ep10.selectbox("Status", ["Aktif", "Nonaktif"], index=0 if rp["status_aktif"] == "Aktif" else 1)

                    e_desk = st.text_area("Deskripsi Paket", value=rp["deskripsi"])
                    col_sp1, col_sp2 = st.columns([3, 1])
                    if col_sp1.form_submit_button("💾 Simpan & Sinkronkan ke Member Terkait", type="primary", use_container_width=True):
                        conn = get_connection()
                        conn.execute("""
                        UPDATE paket_tryout SET
                            kode_paket=?, nama_paket=?, kategori_ujian=?, role_akses=?,
                            difficulty_level=?, jumlah_soal=?, durasi_menit=?, jumlah_simulasi=?,
                            harga_rp=?, status_aktif=?, deskripsi=?
                        WHERE id=?
                        """, (e_kode.strip(), e_nama.strip(), e_kat, e_role, e_diff, e_soal, e_dur, e_sim, e_harga, e_stat, e_desk, int(sel_pid)))
                        # Sinkronkan otomatis nama paket & role pada tabel users yang terikat paket ini
                        conn.execute("""
                        UPDATE users SET kode_paket_terpilih=?, nama_paket_terpilih=?, role=?
                        WHERE kode_paket_terpilih=? AND role != 'Admin'
                        """, (e_kode.strip(), e_nama.strip(), e_role, rp["kode_paket"]))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_pkg_open"] = False
                        st.success("Perubahan Paket Try Out & sinkronisasi member terkait berhasil disimpan!")
                        st.rerun()

                    if col_sp2.form_submit_button("🗑️ Hapus Paket Ini", use_container_width=True):
                        conn = get_connection()
                        conn.execute("DELETE FROM paket_tryout WHERE id=?", (int(sel_pid),))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_pkg_open"] = False
                        st.warning(f"Paket '{rp['nama_paket']}' berhasil dihapus.")
                        st.rerun()

    # ==========================================================================
    # TAB 3: 📦 PENGATURAN PAKET TRY OUT (SEARCH + FILTER + CEKLIS + EDIT + HAPUS)
    # ==========================================================================
    with tab_objs[2]:
        st.markdown("### 📦 Manajemen Paket Try Out (Terintegrasi dengan Form Registrasi & Member)")
        conn = get_connection()
        df_pkg = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id ASC", conn)
        conn.close()

        q_pkg, f_kat_pkg, f_stat_pkg = render_search_filter_bar(
            prefix="pkg",
            search_label="🔍 Pencarian Paket Try Out",
            search_placeholder="Cari Kode / Nama / Role Paket...",
            f1_label="Filter Kategori Ujian",
            f1_options=["Semua Kategori", "SKD", "SKB"],
            f2_label="Filter Status Paket",
            f2_options=["Semua Status", "Aktif", "Nonaktif"]
        )

        df_pkg_filtered = df_pkg.copy()
        if q_pkg:
            df_pkg_filtered = df_pkg_filtered[
                df_pkg_filtered["kode_paket"].str.contains(q_pkg, case=False, na=False)
                | df_pkg_filtered["nama_paket"].str.contains(q_pkg, case=False, na=False)
                | df_pkg_filtered["role_akses"].str.contains(q_pkg, case=False, na=False)
            ]
        if f_kat_pkg != "Semua Kategori":
            df_pkg_filtered = df_pkg_filtered[df_pkg_filtered["kategori_ujian"] == f_kat_pkg]
        if f_stat_pkg != "Semua Status":
            df_pkg_filtered = df_pkg_filtered[df_pkg_filtered["status_aktif"] == f_stat_pkg]

        selected_pkg_ids = render_selectable_grid(
            df_pkg_filtered,
            key_prefix="tbl_paket",
            display_cols=["kode_paket", "nama_paket", "kategori_ujian", "role_akses", "difficulty_level", "jumlah_soal", "durasi_menit", "harga_rp", "status_aktif"]
        )

        ap1, ap2, ap3 = st.columns([1.8, 1.8, 4.4])
        if ap1.button("✏️ Edit Paket Terpilih", disabled=(len(selected_pkg_ids) != 1), use_container_width=True):
            st.session_state["edit_pkg_open"] = True

        if ap2.button("🗑️ Hapus Paket Terceklis", disabled=(len(selected_pkg_ids) == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_pkg_ids)
            conn.execute(f"DELETE FROM paket_tryout WHERE id IN ({placeholders})", selected_pkg_ids)
            conn.commit()
            conn.close()
            st.warning(f"{len(selected_pkg_ids)} paket Try Out berhasil dihapus.")
            st.rerun()

        if not df_pkg_filtered.empty:
            expand_pkg = st.session_state.get("edit_pkg_open", False) or (len(selected_pkg_ids) == 1)
            with st.expander("✏️ Edit Paket Try Out Terpilih", expanded=expand_pkg):
                def_pid = selected_pkg_ids[0] if len(selected_pkg_ids) == 1 else df_pkg_filtered.iloc[0]["id"]
                pid_list = df_pkg_filtered["id"].tolist()
                sel_pid = st.selectbox(
                    "Pilih Paket untuk Diedit",
                    options=pid_list,
                    index=pid_list.index(def_pid) if def_pid in pid_list else 0,
                    format_func=lambda x: f"{df_pkg_filtered[df_pkg_filtered['id']==x].iloc[0]['kode_paket']} — {df_pkg_filtered[df_pkg_filtered['id']==x].iloc[0]['nama_paket']}"
                )
                rp = df_pkg_filtered[df_pkg_filtered["id"] == sel_pid].iloc[0]
                with st.form("form_edit_paket_existing"):
                    ep1, ep2, ep3 = st.columns(3)
                    e_kode = ep1.text_input("Kode Paket", value=rp["kode_paket"])
                    e_nama = ep2.text_input("Nama Paket", value=rp["nama_paket"])
                    e_kat = ep3.selectbox("Kategori", ["SKD", "SKB"], index=0 if rp["kategori_ujian"] == "SKD" else 1)

                    ep4, ep5, ep6 = st.columns(3)
                    role_choices = ["Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
                    e_role = ep4.selectbox("Role Akses", role_choices, index=role_choices.index(rp["role_akses"]) if rp["role_akses"] in role_choices else 0)
                    e_diff = ep5.selectbox("Tingkat Kesulitan", DIFFICULTY_LEVELS, index=DIFFICULTY_LEVELS.index(rp["difficulty_level"]) if rp["difficulty_level"] in DIFFICULTY_LEVELS else 0)
                    e_harga = ep6.number_input("Harga (Rp)", min_value=0, value=int(rp["harga_rp"]), step=5000)

                    ep7, ep8, ep9, ep10 = st.columns(4)
                    e_soal = ep7.number_input("Jumlah Soal", 5, 150, int(rp["jumlah_soal"]))
                    e_dur = ep8.number_input("Durasi (Menit)", 5, 180, int(rp["durasi_menit"]))
                    e_sim = ep9.number_input("Jumlah Simulasi", 1, 50, int(rp["jumlah_simulasi"]))
                    e_stat = ep10.selectbox("Status", ["Aktif", "Nonaktif"], index=0 if rp["status_aktif"] == "Aktif" else 1)

                    e_desk = st.text_area("Deskripsi Paket", value=rp["deskripsi"])
                    if st.form_submit_button("💾 Simpan Perubahan Paket", type="primary"):
                        conn = get_connection()
                        conn.execute("""
                        UPDATE paket_tryout SET
                            kode_paket=?, nama_paket=?, kategori_ujian=?, role_akses=?,
                            difficulty_level=?, jumlah_soal=?, durasi_menit=?, jumlah_simulasi=?,
                            harga_rp=?, status_aktif=?, deskripsi=?
                        WHERE id=?
                        """, (e_kode.strip(), e_nama.strip(), e_kat, e_role, e_diff, e_soal, e_dur, e_sim, e_harga, e_stat, e_desk, int(sel_pid)))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_pkg_open"] = False
                        st.success("Perubahan Paket Try Out berhasil disimpan!")
                        st.rerun()

        with st.expander("➕ Tambah Paket Try Out Baru"):
            with st.form("form_paket_baru"):
                p1, p2, p3 = st.columns(3)
                kode_p = p1.text_input("Kode Paket (Unik)", placeholder="PKT-TRYOUT-06")
                nama_p = p2.text_input("Nama Paket", placeholder="Paket Try Out SKD Intensif")
                kat_p = p3.selectbox("Kategori Ujian", ["SKD", "SKB"])

                p4, p5, p6 = st.columns(3)
                role_p = p4.selectbox("Role Akses", ["Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"])
                diff_p = p5.selectbox("Tingkat Kesulitan", DIFFICULTY_LEVELS)
                harga_p = p6.number_input("Harga Paket (Rp)", min_value=0, value=99000, step=5000)

                p7, p8, p9 = st.columns(3)
                jml_soal = p7.number_input("Jumlah Soal", min_value=5, max_value=150, value=110)
                durasi_m = p8.number_input("Durasi (Menit)", min_value=5, max_value=180, value=100)
                jml_sim = p9.number_input("Jumlah Kesempatan Simulasi", min_value=1, max_value=50, value=5)

                desk_p = st.text_area("Deskripsi Paket")
                if st.form_submit_button("Simpan Paket Baru", type="primary"):
                    if kode_p and nama_p:
                        conn = get_connection()
                        conn.execute("""
                        INSERT OR REPLACE INTO paket_tryout
                        (kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level, jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, status_aktif, deskripsi)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                        """, (kode_p.strip(), nama_p.strip(), kat_p, role_p, diff_p, jml_soal, durasi_m, jml_sim, harga_p, desk_p))
                        conn.commit()
                        conn.close()
                        st.success("Paket Try Out baru berhasil ditambahkan!")
                        st.rerun()
                    else:
                        st.error("Kode Paket dan Nama Paket wajib diisi.")

    # ==========================================================================
    # TAB 4: 📚 BANK SOAL & IMPOR EXCEL (SEARCH + FILTER + CEKLIS + EDIT + HAPUS)
    # ==========================================================================
    with tab_objs[3]:
        st.markdown("### 📚 Manajemen Bank Soal SKD & SKB (KepmenPANRB 674/2026)")
        c_ex1, c_ex2 = st.columns([1, 2])
        with c_ex1:
            st.download_button(
                label="📥 Unduh Template Excel (.xlsx)",
                data=generate_excel_template(),
                file_name="Template_Bank_Soal_CPNS_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        with c_ex2:
            uploaded_xlsx = st.file_uploader("Unggah File Bank Soal Excel (.xlsx)", type=["xlsx"])
            if uploaded_xlsx is not None:
                try:
                    df_up = pd.read_excel(uploaded_xlsx)
                    conn = get_connection()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    inserted = 0
                    for _, r in df_up.iterrows():
                        conn.execute("""
                        INSERT INTO bank_soal
                        (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                         opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                         bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(kode_soal) DO UPDATE SET
                            pertanyaan=excluded.pertanyaan,
                            opsi_a=excluded.opsi_a, opsi_b=excluded.opsi_b, opsi_c=excluded.opsi_c,
                            opsi_d=excluded.opsi_d, opsi_e=excluded.opsi_e,
                            kunci_jawaban=excluded.kunci_jawaban,
                            bobot_a=excluded.bobot_a, bobot_b=excluded.bobot_b, bobot_c=excluded.bobot_c,
                            bobot_d=excluded.bobot_d, bobot_e=excluded.bobot_e,
                            pembahasan=excluded.pembahasan
                        """, (
                            str(r["kode_soal"]), str(r["jenis_ujian"]), str(r["kategori"]),
                            str(r["sub_materi"]), str(r["difficulty_level"]), str(r["pertanyaan"]),
                            str(r["opsi_a"]), str(r["opsi_b"]), str(r["opsi_c"]),
                            str(r["opsi_d"]), str(r["opsi_e"]), str(r["kunci_jawaban"]).upper(),
                            int(r.get("bobot_a", 0)), int(r.get("bobot_b", 0)), int(r.get("bobot_c", 0)),
                            int(r.get("bobot_d", 0)), int(r.get("bobot_e", 0)),
                            str(r.get("pembahasan", "")), now_str
                        ))
                        inserted += 1
                    conn.commit()
                    conn.close()
                    st.success(f"✅ Berhasil mengimpor/memperbarui {inserted} butir soal ke database!")
                except Exception as ex:
                    st.error(f"Gagal memproses file Excel: {ex}")

        conn = get_connection()
        df_soal_all = pd.read_sql_query("SELECT * FROM bank_soal ORDER BY id DESC", conn)
        conn.close()

        q_soal, f_kat_soal, f_diff_soal = render_search_filter_bar(
            prefix="soal",
            search_label="🔍 Pencarian Bank Soal",
            search_placeholder="Cari Kode Soal / Pertanyaan / Sub-Materi...",
            f1_label="Filter Kategori Soal",
            f1_options=["Semua Kategori", "TWK", "TIU", "TKP", "SKB"],
            f2_label="Filter Level Kesulitan",
            f2_options=["Semua Level"] + DIFFICULTY_LEVELS
        )

        df_soal_filtered = df_soal_all.copy()
        if q_soal:
            df_soal_filtered = df_soal_filtered[
                df_soal_filtered["kode_soal"].str.contains(q_soal, case=False, na=False)
                | df_soal_filtered["pertanyaan"].str.contains(q_soal, case=False, na=False)
                | df_soal_filtered["sub_materi"].str.contains(q_soal, case=False, na=False)
            ]
        if f_kat_soal != "Semua Kategori":
            df_soal_filtered = df_soal_filtered[df_soal_filtered["kategori"] == f_kat_soal]
        if f_diff_soal != "Semua Level":
            df_soal_filtered = df_soal_filtered[df_soal_filtered["difficulty_level"] == f_diff_soal]

        selected_soal_ids = render_selectable_grid(
            df_soal_filtered,
            key_prefix="tbl_soal",
            display_cols=["kode_soal", "jenis_ujian", "kategori", "sub_materi", "difficulty_level", "kunci_jawaban", "pertanyaan"]
        )

        as1, as2, as3 = st.columns([1.8, 1.8, 4.4])
        if as1.button("✏️ Edit Soal Terpilih", disabled=(len(selected_soal_ids) != 1), use_container_width=True):
            st.session_state["edit_soal_open"] = True

        if as2.button("🗑️ Hapus Soal Terceklis", disabled=(len(selected_soal_ids) == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_soal_ids)
            conn.execute(f"DELETE FROM bank_soal WHERE id IN ({placeholders})", selected_soal_ids)
            conn.commit()
            conn.close()
            st.warning(f"{len(selected_soal_ids)} butir soal berhasil dihapus dari bank soal.")
            st.rerun()

        if not df_soal_filtered.empty:
            expand_soal = st.session_state.get("edit_soal_open", False) or (len(selected_soal_ids) == 1)
            with st.expander("✏️ Edit Butir Soal Terpilih", expanded=expand_soal):
                def_sid = selected_soal_ids[0] if len(selected_soal_ids) == 1 else df_soal_filtered.iloc[0]["id"]
                sid_list = df_soal_filtered["id"].tolist()
                sel_sid = st.selectbox(
                    "Pilih Soal yang Akan Diedit",
                    options=sid_list,
                    index=sid_list.index(def_sid) if def_sid in sid_list else 0,
                    format_func=lambda x: f"{df_soal_filtered[df_soal_filtered['id']==x].iloc[0]['kode_soal']} — {df_soal_filtered[df_soal_filtered['id']==x].iloc[0]['pertanyaan'][:65]}..."
                )
                rs = df_soal_filtered[df_soal_filtered["id"] == sel_sid].iloc[0]
                with st.form("form_edit_soal_existing"):
                    es1, es2, es3, es4 = st.columns(4)
                    e_kodes = es1.text_input("Kode Soal", value=rs["kode_soal"])
                    e_jeniss = es2.selectbox("Jenis Ujian", ["SKD", "SKB"], index=0 if rs["jenis_ujian"] == "SKD" else 1)
                    kat_list = ["TWK", "TIU", "TKP", "SKB"]
                    e_kats = es3.selectbox("Kategori", kat_list, index=kat_list.index(rs["kategori"]) if rs["kategori"] in kat_list else 0)
                    e_diffs = es4.selectbox("Level Kesulitan", DIFFICULTY_LEVELS, index=DIFFICULTY_LEVELS.index(rs["difficulty_level"]) if rs["difficulty_level"] in DIFFICULTY_LEVELS else 0)

                    sub_opts_edit = KISI_KISI_SKD_2026.get(e_kats, KISI_KISI_SKB_2026)
                    if rs["sub_materi"] not in sub_opts_edit:
                        sub_opts_edit = [rs["sub_materi"]] + sub_opts_edit
                    e_subs = st.selectbox("Sub-Materi", sub_opts_edit, index=sub_opts_edit.index(rs["sub_materi"]))
                    e_tanyas = st.text_area("Pertanyaan", value=rs["pertanyaan"])

                    eoa, eob = st.columns(2)
                    e_oa = eoa.text_input("Opsi A", value=rs["opsi_a"])
                    e_ob = eob.text_input("Opsi B", value=rs["opsi_b"])
                    eoc, eod, eoe = st.columns(3)
                    e_oc = eoc.text_input("Opsi C", value=rs["opsi_c"])
                    e_od = eod.text_input("Opsi D", value=rs["opsi_d"])
                    e_oe = eoe.text_input("Opsi E", value=rs["opsi_e"])

                    kunci_list = ["A", "B", "C", "D", "E"]
                    e_kunci = st.selectbox("Kunci Jawaban", kunci_list, index=kunci_list.index(rs["kunci_jawaban"]) if rs["kunci_jawaban"] in kunci_list else 0)
                    eba, ebb, ebc, ebd, ebe = st.columns(5)
                    eb_a = eba.number_input("Bobot A", 0, 5, int(rs["bobot_a"]))
                    eb_b = ebb.number_input("Bobot B", 0, 5, int(rs["bobot_b"]))
                    eb_c = ebc.number_input("Bobot C", 0, 5, int(rs["bobot_c"]))
                    eb_d = ebd.number_input("Bobot D", 0, 5, int(rs["bobot_d"]))
                    eb_e = ebe.number_input("Bobot E", 0, 5, int(rs["bobot_e"]))
                    e_bahas = st.text_area("Pembahasan", value=rs["pembahasan"])

                    if st.form_submit_button("💾 Simpan Perubahan Soal", type="primary"):
                        conn = get_connection()
                        conn.execute("""
                        UPDATE bank_soal SET
                            kode_soal=?, jenis_ujian=?, kategori=?, sub_materi=?, difficulty_level=?,
                            pertanyaan=?, opsi_a=?, opsi_b=?, opsi_c=?, opsi_d=?, opsi_e=?,
                            kunci_jawaban=?, bobot_a=?, bobot_b=?, bobot_c=?, bobot_d=?, bobot_e=?, pembahasan=?
                        WHERE id=?
                        """, (
                            e_kodes.strip(), e_jeniss, e_kats, e_subs, e_diffs,
                            e_tanyas, e_oa, e_ob, e_oc, e_od, e_oe,
                            e_kunci, eb_a, eb_b, eb_c, eb_d, eb_e, e_bahas, int(sel_sid)
                        ))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_soal_open"] = False
                        st.success(f"Soal {e_kodes} berhasil diperbarui!")
                        st.rerun()

        with st.expander("➕ Input Manual 1 Butir Soal Baru"):
            with st.form("form_soal_manual"):
                s1, s2, s3, s4 = st.columns(4)
                kode_s = s1.text_input("Kode Soal", placeholder="TWK-099")
                jenis_s = s2.selectbox("Jenis Ujian", ["SKD", "SKB"])
                kat_s = s3.selectbox("Kategori", ["TWK", "TIU", "TKP", "SKB"])
                diff_s = s4.selectbox("Level Kesulitan", DIFFICULTY_LEVELS)

                sub_opts = KISI_KISI_SKD_2026[kat_s] if kat_s in KISI_KISI_SKD_2026 else KISI_KISI_SKB_2026
                sub_s = st.selectbox("Sub-Materi Kisi-Kisi Resmi 2026", sub_opts)
                tanya_s = st.text_area("Teks Pertanyaan Soal")

                oa, ob = st.columns(2)
                opsi_a = oa.text_input("Opsi A")
                opsi_b = ob.text_input("Opsi B")
                oc, od, oe = st.columns(3)
                opsi_c = oc.text_input("Opsi C")
                opsi_d = od.text_input("Opsi D")
                opsi_e = oe.text_input("Opsi E")

                kunci_s = st.selectbox("Kunci Jawaban Terbaik", ["A", "B", "C", "D", "E"])
                ba, bb, bc, bd, be = st.columns(5)
                b_a = ba.number_input("Bobot A", 0, 5, 5 if kunci_s == "A" else 0)
                b_b = bb.number_input("Bobot B", 0, 5, 5 if kunci_s == "B" else 0)
                b_c = bc.number_input("Bobot C", 0, 5, 5 if kunci_s == "C" else 0)
                b_d = bd.number_input("Bobot D", 0, 5, 5 if kunci_s == "D" else 0)
                b_e = be.number_input("Bobot E", 0, 5, 5 if kunci_s == "E" else 0)

                bahas_s = st.text_area("Pembahasan Lengkap")
                if st.form_submit_button("Simpan Butir Soal Baru", type="primary"):
                    if kode_s and tanya_s and opsi_a and opsi_b:
                        conn = get_connection()
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        conn.execute("""
                        INSERT OR REPLACE INTO bank_soal
                        (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                         opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                         bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            kode_s.strip(), jenis_s, kat_s, sub_s, diff_s, tanya_s,
                            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_s,
                            b_a, b_b, b_c, b_d, b_e, bahas_s, now_str
                        ))
                        conn.commit()
                        conn.close()
                        st.success(f"Soal {kode_s} berhasil disimpan!")
                        st.rerun()
                    else:
                        st.error("Kode soal, pertanyaan, dan opsi jawaban wajib diisi.")

    # ==========================================================================
    # TAB 5: 📰 BERITA & PENGUMUMAN (SEARCH + FILTER + CEKLIS + EDIT + HAPUS)
    # ==========================================================================
    with tab_objs[4]:
        st.markdown("### 📰 Manajemen Berita & Pengumuman Resmi")
        conn = get_connection()
        df_news_all = pd.read_sql_query("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn)
        conn.close()

        q_news, f_tipe_news, f_stat_news = render_search_filter_bar(
            prefix="news",
            search_label="🔍 Pencarian Berita / Pengumuman",
            search_placeholder="Cari Judul / Ringkasan / Isi Konten...",
            f1_label="Filter Tipe Konten",
            f1_options=["Semua Tipe", "Pengumuman", "Berita", "Info Regulasi BKN"],
            f2_label="Filter Status Tayang",
            f2_options=["Semua Status", "Terbit", "Draft"]
        )

        df_news_filtered = df_news_all.copy()
        if q_news:
            df_news_filtered = df_news_filtered[
                df_news_filtered["judul"].str.contains(q_news, case=False, na=False)
                | df_news_filtered["ringkasan"].str.contains(q_news, case=False, na=False)
                | df_news_filtered["isi_lengkap"].str.contains(q_news, case=False, na=False)
            ]
        if f_tipe_news != "Semua Tipe":
            df_news_filtered = df_news_filtered[df_news_filtered["tipe"] == f_tipe_news]
        if f_stat_news != "Semua Status":
            df_news_filtered = df_news_filtered[df_news_filtered["status_publish"] == f_stat_news]

        selected_news_ids = render_selectable_grid(
            df_news_filtered,
            key_prefix="tbl_news",
            display_cols=["tipe", "judul", "ringkasan", "penulis", "status_publish", "created_at"]
        )

        an1, an2, an3 = st.columns([1.8, 1.8, 4.4])
        if an1.button("✏️ Edit Berita Terpilih", disabled=(len(selected_news_ids) != 1), use_container_width=True):
            st.session_state["edit_news_open"] = True

        if an2.button("🗑️ Hapus Berita Terceklis", disabled=(len(selected_news_ids) == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join("?" for _ in selected_news_ids)
            conn.execute(f"DELETE FROM berita_pengumuman WHERE id IN ({placeholders})", selected_news_ids)
            conn.commit()
            conn.close()
            st.warning(f"{len(selected_news_ids)} berita/pengumuman berhasil dihapus.")
            st.rerun()

        if not df_news_filtered.empty:
            expand_news = st.session_state.get("edit_news_open", False) or (len(selected_news_ids) == 1)
            with st.expander("✏️ Edit Berita / Pengumuman Terpilih", expanded=expand_news):
                def_nid = selected_news_ids[0] if len(selected_news_ids) == 1 else df_news_filtered.iloc[0]["id"]
                nid_list = df_news_filtered["id"].tolist()
                sel_nid = st.selectbox(
                    "Pilih Berita untuk Diedit",
                    options=nid_list,
                    index=nid_list.index(def_nid) if def_nid in nid_list else 0,
                    format_func=lambda x: f"ID #{x} — {df_news_filtered[df_news_filtered['id']==x].iloc[0]['judul']}"
                )
                rn = df_news_filtered[df_news_filtered["id"] == sel_nid].iloc[0]
                with st.form("form_edit_berita"):
                    en1, en2 = st.columns(2)
                    tipe_opts = ["Pengumuman", "Berita", "Info Regulasi BKN"]
                    e_tipe = en1.selectbox("Tipe", tipe_opts, index=tipe_opts.index(rn["tipe"]) if rn["tipe"] in tipe_opts else 0)
                    stat_n_opts = ["Terbit", "Draft"]
                    e_stat_n = en2.selectbox("Status Tayang", stat_n_opts, index=stat_n_opts.index(rn["status_publish"]) if rn["status_publish"] in stat_n_opts else 0)
                    e_judul = st.text_input("Judul", value=rn["judul"])
                    e_ringkas = st.text_input("Ringkasan", value=rn["ringkasan"])
                    e_isi = st.text_area("Isi Lengkap", value=rn["isi_lengkap"])
                    if st.form_submit_button("💾 Simpan Perubahan Berita", type="primary"):
                        conn = get_connection()
                        conn.execute("""
                        UPDATE berita_pengumuman SET tipe=?, judul=?, ringkasan=?, isi_lengkap=?, status_publish=?
                        WHERE id=?
                        """, (e_tipe, e_judul, e_ringkas, e_isi, e_stat_n, int(sel_nid)))
                        conn.commit()
                        conn.close()
                        st.session_state["edit_news_open"] = False
                        st.success("Berita/Pengumuman berhasil diperbarui!")
                        st.rerun()

        with st.expander("➕ Tambah Berita & Pengumuman Baru"):
            with st.form("form_berita"):
                b_tipe = st.selectbox("Tipe Konten", ["Pengumuman", "Berita", "Info Regulasi BKN"])
                b_judul = st.text_input("Judul Berita / Pengumuman")
                b_ringkas = st.text_input("Ringkasan Singkat")
                b_isi = st.text_area("Isi Lengkap Pengumuman")
                if st.form_submit_button("Terbitkan Pengumuman", type="primary"):
                    if b_judul and b_isi:
                        conn = get_connection()
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        conn.execute("""
                        INSERT INTO berita_pengumuman (tipe, judul, ringkasan, isi_lengkap, penulis, status_publish, created_at)
                        VALUES (?, ?, ?, ?, ?, 'Terbit', ?)
                        """, (b_tipe, b_judul, b_ringkas, b_isi, user_info.get("nama_lengkap", "Admin"), now_str))
                        conn.commit()
                        conn.close()
                        st.success("Berita/Pengumuman berhasil diterbitkan!")
                        st.rerun()

    # ==========================================================================
    # TAB 6: ⚙️ DATA INDUK SISTEM (SEARCH + FILTER + CEKLIS + EDIT + HAPUS + TAMBAH)
    # ==========================================================================
    if role == "Admin" and len(tab_objs) > 5:
        with tab_objs[5]:
            st.markdown("### ⚙️ Pengaturan Data Induk Terintegrasi")
            conn = get_connection()
            df_ms_all = pd.read_sql_query("SELECT * FROM master_settings ORDER BY grup_induk, urutan ASC", conn)
            conn.close()

            grup_opts = ["Semua Grup"] + sorted(df_ms_all["grup_induk"].dropna().unique().tolist())
            q_ms, f_grup_ms, f_stat_ms = render_search_filter_bar(
                prefix="ms",
                search_label="🔍 Pencarian Data Induk",
                search_placeholder="Cari Kode Item / Label / Nilai Konfigurasi...",
                f1_label="Filter Grup Induk",
                f1_options=grup_opts,
                f2_label="Filter Status Item",
                f2_options=["Semua Status", "Aktif", "Nonaktif"]
            )

            df_ms_filtered = df_ms_all.copy()
            if q_ms:
                df_ms_filtered = df_ms_filtered[
                    df_ms_filtered["kode_item"].str.contains(q_ms, case=False, na=False)
                    | df_ms_filtered["label_item"].str.contains(q_ms, case=False, na=False)
                    | df_ms_filtered["nilai_konfigurasi"].str.contains(q_ms, case=False, na=False)
                ]
            if f_grup_ms != "Semua Grup":
                df_ms_filtered = df_ms_filtered[df_ms_filtered["grup_induk"] == f_grup_ms]
            if f_stat_ms != "Semua Status":
                df_ms_filtered = df_ms_filtered[df_ms_filtered["status_aktif"] == f_stat_ms]

            selected_ms_ids = render_selectable_grid(
                df_ms_filtered,
                key_prefix="tbl_master",
                display_cols=["grup_induk", "kode_item", "label_item", "nilai_konfigurasi", "status_aktif", "urutan"]
            )

            am1, am2, am3 = st.columns([1.8, 1.8, 4.4])
            if am1.button("✏️ Edit Item Terpilih", disabled=(len(selected_ms_ids) != 1), use_container_width=True):
                st.session_state["edit_ms_open"] = True

            if am2.button("🗑️ Hapus Data Induk Terceklis", disabled=(len(selected_ms_ids) == 0), use_container_width=True):
                conn = get_connection()
                placeholders = ",".join("?" for _ in selected_ms_ids)
                conn.execute(f"DELETE FROM master_settings WHERE id IN ({placeholders})", selected_ms_ids)
                conn.commit()
                conn.close()
                st.warning(f"{len(selected_ms_ids)} item data induk berhasil dihapus.")
                st.rerun()

            if not df_ms_filtered.empty:
                expand_ms = st.session_state.get("edit_ms_open", False) or (len(selected_ms_ids) == 1)
                with st.expander("✏️ Edit Item Data Induk Terpilih", expanded=expand_ms):
                    def_mid = selected_ms_ids[0] if len(selected_ms_ids) == 1 else df_ms_filtered.iloc[0]["id"]
                    mid_list = df_ms_filtered["id"].tolist()
                    sel_mid = st.selectbox(
                        "Pilih Item Data Induk untuk Diedit",
                        options=mid_list,
                        index=mid_list.index(def_mid) if def_mid in mid_list else 0,
                        format_func=lambda x: f"{df_ms_filtered[df_ms_filtered['id']==x].iloc[0]['kode_item']} — {df_ms_filtered[df_ms_filtered['id']==x].iloc[0]['label_item']}"
                    )
                    rm = df_ms_filtered[df_ms_filtered["id"] == sel_mid].iloc[0]
                    with st.form("form_edit_master"):
                        em_1, em_2, em_3 = st.columns(3)
                        e_grup = em_1.text_input("Grup Induk", value=rm["grup_induk"])
                        e_kode_m = em_2.text_input("Kode Item", value=rm["kode_item"])
                        e_urut = em_3.number_input("Urutan Tampil", 1, 100, int(rm["urutan"]))

                        em_4, em_5, em_6 = st.columns([2, 2, 1])
                        e_label = em_4.text_input("Label Item", value=rm["label_item"])
                        e_nilai = em_5.text_input("Nilai Konfigurasi", value=rm["nilai_konfigurasi"])
                        e_stat_m = em_6.selectbox("Status", ["Aktif", "Nonaktif"], index=0 if rm["status_aktif"] == "Aktif" else 1)

                        if st.form_submit_button("💾 Simpan Perubahan Data Induk", type="primary"):
                            conn = get_connection()
                            conn.execute("""
                            UPDATE master_settings SET
                                grup_induk=?, kode_item=?, label_item=?, nilai_konfigurasi=?, status_aktif=?, urutan=?
                            WHERE id=?
                            """, (e_grup.strip(), e_kode_m.strip(), e_label.strip(), e_nilai.strip(), e_stat_m, int(e_urut), int(sel_mid)))
                            conn.commit()
                            conn.close()
                            st.session_state["edit_ms_open"] = False
                            st.success("Data Induk berhasil diperbarui!")
                            st.rerun()

            with st.expander("➕ Tambah Item Data Induk Baru"):
                with st.form("form_tambah_master"):
                    tm1, tm2, tm3 = st.columns(3)
                    n_grup = tm1.selectbox("Grup Induk", ["PAKET_KEANGGOTAAN", "MODE_WAKTU_CAT", "JENIS_FORMASI", "KONFIGURASI_UMUM"])
                    n_kode = tm2.text_input("Kode Item Unik", placeholder="FRM_BARU_01")
                    n_urut = tm3.number_input("Urutan", 1, 100, 10)

                    tm4, tm5 = st.columns(2)
                    n_label = tm4.text_input("Label Tampilan")
                    n_nilai = tm5.text_input("Nilai Konfigurasi")
                    if st.form_submit_button("Simpan Data Induk Baru", type="primary"):
                        if n_kode and n_label:
                            conn = get_connection()
                            conn.execute("""
                            INSERT OR REPLACE INTO master_settings
                            (grup_induk, kode_item, label_item, nilai_konfigurasi, status_aktif, urutan)
                            VALUES (?, ?, ?, ?, 'Aktif', ?)
                            """, (n_grup, n_kode.strip(), n_label.strip(), n_nilai.strip(), int(n_urut)))
                            conn.commit()
                            conn.close()
                            st.success("Data Induk baru berhasil ditambahkan!")
                            st.rerun()
                        else:
                            st.error("Kode Item dan Label Tampilan wajib diisi.")
