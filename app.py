# -*- coding: utf-8 -*-
"""
app.py
Aplikasi Utama Sahabat Try Out CPNS 2026 (Multi-Role UI)
- Tipografi: Plus Jakarta Sans & Inter
- Palet Warna: Deep Navy #0A192F, Indigo #4F46E5, Gold #F59E0B, Teal #0D9488
- Regulasi: Keputusan Menteri PANRB Nomor 674 Tahun 2026
- Multi-Role Terpadu:
  1. Pengunjung Umum (Guest) -> Simulasi Kilat 10 Soal, Kisi-Kisi 2026, Registrasi, Login, Lupa Password OTP
  2. Member Premium SKD / SKB / Gold VIP -> Workspace Try Out Terjadwal, Analitik Skor & Riwayat CAT
  3. Operator & Admin Utama -> Panel Manajemen Lengkap
"""

import pandas as pd
import streamlit as st

from config_regulasi import (
    APP_NAME,
    APP_SUBTITLE,
    ADMIN_WA_CONTACT,
    REKENING_PEMBAYARAN,
    KISI_KISI_SKD_2026,
    KISI_KISI_SKB_2026,
    PASSING_GRADE_SKD,
)
from database import (
    init_db,
    get_connection,
    authenticate_user,
    register_member,
    generate_and_send_otp,
    verify_otp_and_reset_password,
    get_all_paket,
    get_master_settings,
)
from ui_theme import (
    inject_enterprise_css,
    render_hero_banner,
    render_kpi_card,
)
from cat_engine import (
    start_cat_session,
    render_cat_workspace,
)
from admin_panel import render_admin_operator_workspace


# Konfigurasi Halaman Wajib di Baris Pertama Streamlit
st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 • Simulasi CAT BKN",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inisialisasi Database & Suntik CSS Enterprise
init_db()
inject_enterprise_css()

# Inisialisasi Session State Pengguna
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "user_info" not in st.session_state:
    st.session_state["user_info"] = {
        "nama_lengkap": "Pengunjung Tamu",
        "email": "tamu@sahabatcpns.id",
        "role": "Guest",
        "mode_waktu_cat": "Reguler (100 Menit SKD / 90 Menit SKB)",
        "jenis_formasi": "Formasi Umum (PG: TWK 65, TIU 80, TKP 166)",
    }


def logout_user():
    st.session_state["logged_in"] = False
    st.session_state["cat_active"] = False
    st.session_state["cat_finished"] = False
    st.session_state["user_info"] = {
        "nama_lengkap": "Pengunjung Tamu",
        "email": "tamu@sahabatcpns.id",
        "role": "Guest",
        "mode_waktu_cat": "Reguler (100 Menit SKD / 90 Menit SKB)",
        "jenis_formasi": "Formasi Umum (PG: TWK 65, TIU 80, TKP 166)",
    }


# ==============================================================================
# SIDEBAR NAVIGASI MULTI-ROLE
# ==============================================================================
with st.sidebar:
    st.markdown("### 🏛️ SAHABAT CPNS 2026")
    st.caption("CAT Simulation Enterprise")
    st.markdown("---")

    user = st.session_state["user_info"]
    role = user.get("role", "Guest")

    if st.session_state["logged_in"]:
        st.markdown(f"👤 **{user['nama_lengkap']}**")
        st.caption(f"Role: **{role}**")
        if role in ["Admin", "Operator"]:
            menu_options = [
                "🛡️ Panel Manajemen Admin/Operator",
                "🏠 Beranda & Simulasi CAT",
                "📋 Kisi-Kisi & Passing Grade 2026"
            ]
        else:
            menu_options = [
                "🎯 Ruang Try Out Member",
                "📈 Riwayat & Analisis Skor",
                "📋 Kisi-Kisi & Passing Grade 2026",
                "📰 Berita & Pengumuman"
            ]
        selected_menu = st.radio("Navigasi Utama", menu_options)
        st.markdown("---")
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            logout_user()
            st.rerun()
    else:
        menu_options = [
            "🏠 Beranda & Simulasi Kilat",
            "🔐 Login Member / Admin",
            "📝 Daftar Paket Member",
            "🔑 Lupa Password (OTP)",
            "📋 Kisi-Kisi & Passing Grade 2026"
        ]
        selected_menu = st.radio("Menu Pengunjung", menu_options)
        st.markdown("---")
        st.caption(f"📞 Bantuan & Verifikasi:\nWA **{ADMIN_WA_CONTACT}**")


# ==============================================================================
# JIKA SESI UJIAN CAT SEDANG AKTIF ATAU BARU SELESAI -> TAMPILKAN WORKSPACE CAT
# ==============================================================================
if st.session_state.get("cat_active") or st.session_state.get("cat_finished"):
    render_cat_workspace(st.session_state["user_info"])
    st.stop()


# ==============================================================================
# ROUTING HALAMAN BERDASARKAN PILIHAN MENU & ROLE
# ==============================================================================
if selected_menu == "🛡️ Panel Manajemen Admin/Operator" and role in ["Admin", "Operator"]:
    render_admin_operator_workspace(user)

elif selected_menu in ["🏠 Beranda & Simulasi Kilat", "🏠 Beranda & Simulasi CAT"]:
    render_hero_banner(
        badge="Regulasi Resmi • KepmenPANRB No. 674 Tahun 2026",
        title="Platform Simulasi CAT CPNS 2026 Berstandar BKN",
        subtitle=(
            "Ukur kesiapan seleksi SKD (TWK, TIU, TKP) dan SKB dengan mesin ujian real-time, "
            "analitik nilai ambang batas otomatis, serta bank soal HOTS & Field Report terkini."
        )
    )

    # Baris KPI Eksekutif
    conn = get_connection()
    jml_soal_db = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    jml_pkt_db = conn.execute("SELECT COUNT(*) FROM paket_tryout WHERE status_aktif='Aktif'").fetchone()[0]
    conn.close()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Komposisi SKD Resmi", "110 Soal", "30 TWK • 35 TIU • 45 TKP", "#4F46E5")
    with k2:
        render_kpi_card("Durasi CAT Reguler", "100 Menit", "130 Menit Disabilitas Netra", "#0D9488")
    with k3:
        render_kpi_card("Bank Soal Terkurasi", f"{jml_soal_db}+ Butir", "Basic, Intermediate & HOTS", "#F59E0B")
    with k4:
        render_kpi_card("Paket Simulasi Aktif", f"{jml_pkt_db} Paket", "Gratis, Premium & Gold VIP", "#0A192F")

    st.markdown("### 🚀 Mulai Simulasi CAT & Pilihan Paket Unggulan")
    df_pakets = get_all_paket(only_active=True)

    cols = st.columns(2)
    for i, pkt in df_pakets.iterrows():
        col = cols[i % 2]
        card_cls = "gold" if "Gold" in pkt["role_akses"] else ("teal" if pkt["harga_rp"] == 0 else "")
        harga_label = "GRATIS (Tanpa Login)" if pkt["harga_rp"] == 0 else f"Rp {pkt['harga_rp']:,}".replace(",", ".")
        with col:
            st.markdown(f"""
            <div class="pkg-card {card_cls}">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <span class="pill-tag pill-indigo">{pkt['kategori_ujian']} • {pkt['difficulty_level']}</span>
                    <span class="pill-tag pill-gold">{harga_label}</span>
                </div>
                <h4 style="margin:0.2rem 0 0.4rem 0;">{pkt['nama_paket']}</h4>
                <p style="font-size:0.88rem; color:#475569; margin-bottom:0.75rem;">{pkt['deskripsi']}</p>
                <div style="font-size:0.82rem; color:#0A192F; font-weight:600;">
                    📝 {pkt['jumlah_soal']} Soal &nbsp;|&nbsp; ⏱️ {pkt['durasi_menit']} Menit &nbsp;|&nbsp; 🔄 {pkt['jumlah_simulasi']}x Simulasi
                </div>
            </div>
            """, unsafe_allow_html=True)

            if pkt["harga_rp"] == 0:
                if st.button(f"▶️ Mulai {pkt['nama_paket']}", key=f"btn_free_{pkt['id']}", type="primary", use_container_width=True):
                    start_cat_session(dict(pkt), st.session_state["user_info"])
                    st.rerun()
            else:
                if st.session_state["logged_in"]:
                    if st.button(f"🖥️ Buka Ruang Ujian ({pkt['kode_paket']})", key=f"btn_mem_{pkt['id']}", type="primary", use_container_width=True):
                        start_cat_session(dict(pkt), st.session_state["user_info"])
                        st.rerun()
                else:
                    st.caption("🔒 Login sebagai Member aktif untuk mengerjakan paket ini.")

    # Pengumuman Terbaru di Beranda
    st.markdown("### 📰 Pengumuman & Informasi Seleksi Terbaru")
    conn = get_connection()
    df_news = pd.read_sql_query(
        "SELECT tipe, judul, ringkasan, isi_lengkap, created_at FROM berita_pengumuman WHERE status_publish='Terbit' ORDER BY id DESC LIMIT 5",
        conn
    )
    conn.close()
    for _, nw in df_news.iterrows():
        with st.expander(f"[{nw['tipe']}] {nw['judul']} — ({nw['created_at'][:10]})", expanded=True):
            st.write(nw["isi_lengkap"])

elif selected_menu == "🎯 Ruang Try Out Member" and st.session_state["logged_in"]:
    render_hero_banner(
        badge=f"Member Area • {user['role']}",
        title=f"Selamat Datang, {user['nama_lengkap']}",
        subtitle=f"Formasi Terdaftar: {user.get('jenis_formasi')} | Mode Waktu: {user.get('mode_waktu_cat')}"
    )
    df_pakets = get_all_paket(only_active=True)
    for _, pkt in df_pakets.iterrows():
        # Filter paket sesuai hak akses role member
        allowed = (
            pkt["role_akses"] == "Semua Pengunjung"
            or user["role"] == "Member Gold (SKD & SKB)"
            or pkt["role_akses"] == user["role"]
        )
        if allowed:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown(f"#### {pkt['nama_paket']}")
                    st.caption(f"{pkt['deskripsi']} • **{pkt['jumlah_soal']} Soal** | **{pkt['durasi_menit']} Menit** | Level: **{pkt['difficulty_level']}**")
                with c2:
                    st.write("")
                    if st.button("🚀 Mulai Ujian", key=f"start_member_{pkt['id']}", type="primary", use_container_width=True):
                        start_cat_session(dict(pkt), user)
                        st.rerun()

elif selected_menu == "📈 Riwayat & Analisis Skor" and st.session_state["logged_in"]:
    st.markdown("## 📈 Riwayat & Evaluasi Hasil Try Out Anda")
    conn = get_connection()
    df_my_hist = pd.read_sql_query(
        "SELECT nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb, skor_total, status_kelulusan, waktu_selesai "
        "FROM riwayat_ujian WHERE LOWER(user_email) = LOWER(?) ORDER BY id DESC",
        conn, params=(user["email"],)
    )
    conn.close()
    if df_my_hist.empty:
        st.info("Anda belum memiliki riwayat simulasi ujian. Silakan mulai Try Out pada menu Ruang Try Out Member.")
    else:
        st.dataframe(df_my_hist, use_container_width=True, hide_index=True)

elif selected_menu == "🔐 Login Member / Admin":
    render_hero_banner(
        badge="Akses Terpadu Multi-Role",
        title="Masuk ke Akun Sahabat Try Out CPNS 2026",
        subtitle="Gunakan email dan kata sandi terdaftar untuk mengakses paket simulasi SKD, SKB, atau panel manajemen."
    )
    col_l1, col_l2 = st.columns([1.2, 1])
    with col_l1:
        with st.form("form_login_utama"):
            email_in = st.text_input("Alamat Email", placeholder="nama@email.com")
            pass_in = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi")
            if st.form_submit_button("🔐 Masuk Sekarang", type="primary", use_container_width=True):
                user_obj, msg = authenticate_user(email_in, pass_in)
                if user_obj:
                    st.session_state["logged_in"] = True
                    st.session_state["user_info"] = user_obj
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
    with col_l2:
        st.info(
            f"**Informasi Aktivasi & Bantuan:**\n\n"
            f"- Belum punya akun? Pilih menu **Daftar Paket Member** di sidebar.\n"
            f"- Lupa kata sandi? Gunakan menu **Lupa Password (OTP)**.\n"
            f"- Konfirmasi pembayaran ke WA **{ADMIN_WA_CONTACT}**."
        )

elif selected_menu == "📝 Daftar Paket Member":
    render_hero_banner(
        badge="Registrasi Peserta 2026",
        title="Pendaftaran Member Premium SKD, SKB & Gold VIP",
        subtitle="Formulir pendaftaran ringkas tanpa NIK — langsung terintegrasi dengan katalog paket Try Out resmi."
    )
    df_pkg_paid = get_all_paket(only_active=True)
    df_pkg_paid = df_pkg_paid[df_pkg_paid["harga_rp"] > 0]
    df_waktu = get_master_settings("MODE_WAKTU_CAT")
    df_formasi = get_master_settings("JENIS_FORMASI")

    with st.form("form_registrasi_member"):
        r1, r2 = st.columns(2)
        nama_reg = r1.text_input("Nama Lengkap (Sesuai KTP/Ijazah)")
        email_reg = r2.text_input("Alamat Email Aktif")

        r3, r4 = st.columns(2)
        wa_reg = r3.text_input("Nomor WhatsApp Aktif", placeholder="08xxxxxxxxxx")
        pass_reg = r4.text_input("Buat Kata Sandi", type="password")

        paket_opts = df_pkg_paid["nama_paket"].tolist()
        sel_paket_nama = st.selectbox("Pilih Paket Keanggotaan Try Out", paket_opts)
        sel_row = df_pkg_paid[df_pkg_paid["nama_paket"] == sel_paket_nama].iloc[0]

        r5, r6 = st.columns(2)
        sel_waktu = r5.selectbox("Preferensi Durasi Ujian CAT", df_waktu["label_item"].tolist())
        sel_formasi = r6.selectbox("Jalur / Jenis Formasi CPNS 2026", df_formasi["label_item"].tolist())

        st.info(
            f"💳 **Informasi Pembayaran Paket ({sel_row['nama_paket']} - Rp {sel_row['harga_rp']:,}):**\n\n"
            f"{REKENING_PEMBAYARAN}\n\n"
            f"Setelah mendaftar, kirim bukti transfer ke WhatsApp Admin **{ADMIN_WA_CONTACT}** untuk aktivasi instan."
        )

        if st.form_submit_button("✅ Daftar & Buat Akun Member", type="primary", use_container_width=True):
            if not (nama_reg and email_reg and pass_reg):
                st.error("Nama lengkap, email, dan kata sandi wajib diisi.")
            else:
                ok, msg = register_member(
                    nama=nama_reg,
                    email=email_reg,
                    no_wa=wa_reg,
                    raw_password=pass_reg,
                    role_paket=sel_row["role_akses"],
                    kode_paket=sel_row["kode_paket"],
                    nama_paket=sel_row["nama_paket"],
                    mode_waktu=sel_waktu,
                    jenis_formasi=sel_formasi
                )
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

elif selected_menu == "🔑 Lupa Password (OTP)":
    st.markdown("## 🔑 Pemulihan Kata Sandi dengan Kode OTP Email")
    c_otp1, c_otp2 = st.columns(2)
    with c_otp1:
        with st.form("form_minta_otp"):
            st.markdown("#### Langkah 1: Minta Kode OTP 6 Digit")
            email_otp = st.text_input("Masukkan Email Terdaftar")
            if st.form_submit_button("📨 Kirim Kode OTP", type="primary", use_container_width=True):
                sender = st.secrets.get("SMTP_EMAIL_SENDER", "") if hasattr(st, "secrets") else ""
                app_pw = st.secrets.get("SMTP_APP_PASSWORD", "") if hasattr(st, "secrets") else ""
                ok, msg, fallback_otp = generate_and_send_otp(email_otp, sender, app_pw)
                if ok:
                    st.success(msg)
                    if fallback_otp:
                        st.warning(f"🔑 Kode OTP Verifikasi Anda: **{fallback_otp}** (Berlaku 15 menit)")
                else:
                    st.error(msg)

    with c_otp2:
        with st.form("form_reset_otp"):
            st.markdown("#### Langkah 2: Verifikasi OTP & Sandi Baru")
            email_ver = st.text_input("Email Terdaftar")
            kode_otp_in = st.text_input("Kode OTP (6 Digit)")
            new_pw_in = st.text_input("Kata Sandi Baru", type="password")
            if st.form_submit_button("🔄 Perbarui Kata Sandi", type="primary", use_container_width=True):
                ok, msg = verify_otp_and_reset_password(email_ver, kode_otp_in, new_pw_in)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

elif selected_menu == "📋 Kisi-Kisi & Passing Grade 2026":
    render_hero_banner(
        badge="KepmenPANRB No. 674 Tahun 2026",
        title="Matriks Kisi-Kisi & Nilai Ambang Batas SKD / SKB 2026",
        subtitle="Acuan resmi materi ujian Seleksi Kompetensi Dasar (110 Soal) dan Seleksi Kompetensi Bidang."
    )
    st.markdown("### 🎯 Nilai Ambang Batas (Passing Grade) SKD TA 2026")
    df_pg = pd.DataFrame([
        {"Kategori Formasi": k, "TWK (Maks 150)": v["TWK"], "TIU (Maks 175)": v["TIU"], "TKP (Maks 225)": v["TKP"],
         "Total PG": v["TWK"] + v["TIU"] + v["TKP"]}
        for k, v in PASSING_GRADE_SKD.items()
    ])
    st.dataframe(df_pg, use_container_width=True, hide_index=True)

    c_k1, c_k2 = st.columns(2)
    with c_k1:
        st.markdown("### 📘 Kisi-Kisi Resmi SKD 2026")
        for sub_k, items in KISI_KISI_SKD_2026.items():
            with st.expander(f"Materi {sub_k}", expanded=True):
                for it in items:
                    st.write(f"• {it}")
    with c_k2:
        st.markdown("### 📙 Rumpun Materi SKB 2026")
        with st.expander("Daftar Rumpun Kompetensi Bidang", expanded=True):
            for it in KISI_KISI_SKB_2026:
                st.write(f"• {it}")

elif selected_menu == "📰 Berita & Pengumuman":
    st.markdown("## 📰 Berita & Pengumuman Resmi")
    conn = get_connection()
    df_news = pd.read_sql_query(
        "SELECT tipe, judul, isi_lengkap, penulis, created_at FROM berita_pengumuman WHERE status_publish='Terbit' ORDER BY id DESC",
        conn
    )
    conn.close()
    for _, nw in df_news.iterrows():
        with st.container(border=True):
            st.markdown(f"#### [{nw['tipe']}] {nw['judul']}")
            st.caption(f"Diterbitkan oleh {nw['penulis']} pada {nw['created_at']}")
            st.write(nw["isi_lengkap"])
