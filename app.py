# -*- coding: utf-8 -*-
"""
app.py
Aplikasi Utama Sahabat Try Out CPNS 2026 - Multi-Role UI
Navigasi Bersih 8 Menu Utama (Tanpa Menu 9 di dalam UI Website).
"""

import pandas as pd
import streamlit as st

from config_regulasi import (
    APP_NAME,
    APP_SUBTITLE,
    DEFAULT_ADMIN_EMAIL,
    ADMIN_WA_CONTACT,
    REKENING_PEMBAYARAN,
    KISI_KISI_SKD_2026,
)
from database import (
    init_db,
    get_connection,
    authenticate_user,
    register_member,
    request_password_reset_email,
    verify_and_reset_password,
    get_master_items,
)
from ui_styles import inject_custom_css
from ui_cat_bkn import render_cat_bkn_interface, start_cat_session
from ui_admin_panel import render_admin_operator_panel

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Pastikan database & akun Admin Utama langsung aktif setiap aplikasi berjalan
init_db()
inject_custom_css()

# Inisialisasi Session State
if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "active_nav" not in st.session_state:
    st.session_state.active_nav = "1. UI Dashboard & Portal Umum"
if "otp_preview_code" not in st.session_state:
    st.session_state.otp_preview_code = None
if "otp_target_email" not in st.session_state:
    st.session_state.otp_target_email = ""

NAV_OPTIONS = [
    "1. UI Dashboard & Portal Umum",
    "2. UI Login & Registrasi Member",
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
    "7. UI Member Operator & Admin",
    "8. Simulasi CAT Sistem BKN (Acak Random)"
]

# Sidebar Navigasi Multi-Role UI
with st.sidebar:
    st.markdown(f"""
    <div style="background:#0A192F; padding:16px; border-radius:14px; border-bottom:4px solid #F59E0B; margin-bottom:14px;">
        <h3 style="color:#FFFFFF; margin:0; font-size:1.1rem;">🏆 {APP_NAME}</h3>
        <p style="color:#CBD5E1; font-size:11px; margin:4px 0 0 0;">KepmenPANRB No. 674 Tahun 2026</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.current_user
    if u:
        st.success(f"👤 **{u['nama_lengkap']}**\n\nPaket: `{u['role']}`")
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.active_nav = "1. UI Dashboard & Portal Umum"
            st.rerun()
    else:
        st.info("Mode Pengunjung Umum • Login untuk menyimpan riwayat paket berbayar.")

    selected_nav = st.radio(
        "Navigasi Multi-Role UI:",
        NAV_OPTIONS,
        index=NAV_OPTIONS.index(st.session_state.active_nav)
    )
    if selected_nav != st.session_state.active_nav:
        st.session_state.active_nav = selected_nav
        st.rerun()

    st.markdown("---")
    st.caption(f"Verifikasi Admin:\n\n📧 {DEFAULT_ADMIN_EMAIL}\n\n📱 WA {ADMIN_WA_CONTACT}")


def _go_to_exam(title: str, jenis: str, n_soal: int, durasi: int, diff: str):
    u_cur = st.session_state.get("current_user")
    formasi_u = u_cur.get("jenis_formasi", "Umum") if u_cur else "Umum"
    is_disab = False
    if u_cur and ("Disabilitas" in u_cur.get("mode_waktu_cat", "") or "130" in u_cur.get("mode_waktu_cat", "")):
        is_disab = True
    if is_disab and n_soal in (80, 100, 110):
        durasi = 130 if jenis == "SKD" else 120
    start_cat_session(title, jenis, n_soal, durasi, diff, formasi_u)
    st.session_state.active_nav = "8. Simulasi CAT Sistem BKN (Acak Random)"
    st.rerun()


# ==============================================================================
# ROUTING 8 ANTARMUKA MULTI-ROLE UI
# ==============================================================================
nav = st.session_state.active_nav

# 1. UI DASHBOARD & PORTAL UMUM
if nav == "1. UI Dashboard & Portal Umum":
    st.markdown(f"""
    <div class="hero-navy">
        <span class="badge-gold">STANDAR RESMI PENGADAAN PNS TA 2026</span>
        <h1>{APP_NAME} — Multi-Role Platform</h1>
        <p>{APP_SUBTITLE}. Sistem CAT Acak Random dengan Analisis Diagnostik Kompetensi Akurat.</p>
    </div>
    """, unsafe_allow_html=True)

    c_cta1, c_cta2, c_cta3 = st.columns(3)
    with c_cta1:
        if st.button("⚡ Coba Langsung 1 Try Out (10 Soal SKD • 10 Menit)", type="primary", use_container_width=True):
            _go_to_exam("Simulasi Kilat Dashboard — 1 Try Out SKD (10 Soal • 10 Menit)", "SKD", 10, 10, "SEMUA")
    with c_cta2:
        if st.button("🔐 Login / Daftar Member Baru", use_container_width=True):
            st.session_state.active_nav = "2. UI Login & Registrasi Member"
            st.rerun()
    with c_cta3:
        if st.button("🆓 Masuk Ruang Member Gratis (110 Soal)", use_container_width=True):
            st.session_state.active_nav = "3. UI Member Gratis"
            st.rerun()

    st.subheader("📋 Matriks Materi & Pembobotan Resmi KepmenPANRB Nomor 674 Tahun 2026")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-teal">TWK • 30 SOAL (MAKS 150)</span>
            <h4>Tes Wawasan Kebangsaan</h4>
            <p style="font-size:13px; color:#475569;">Nasionalisme, Integritas, Bela Negara, Empat Konsensus Kebangsaan, dan <strong>Bahasa Indonesia</strong>. Benar = 5, Salah/Kosong = 0.</p>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-indigo">TIU • 35 SOAL (MAKS 175)</span>
            <h4>Tes Intelegensia Umum</h4>
            <p style="font-size:13px; color:#475569;">Verbal (Silogisme, <strong>Penalaran Induktif</strong>, Analitis), Numerik (Berhitung, Deret, Perbandingan, Cerita), Figural. Benar = 5.</p>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-gold">TKP • 45 SOAL (MAKS 225)</span>
            <h4>Tes Karakteristik Pribadi</h4>
            <p style="font-size:13px; color:#475569;">Pelayanan Publik, Jejaring Kerja, Sosial Budaya, TIK, Profesionalisme, & <strong>Anti Radikalisme</strong>. Skala 1–5, Kosong = 0.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("📰 Berita & Pengumuman Terbaru")
    conn = get_connection()
    df_news = pd.read_sql_query("SELECT tipe, judul, ringkasan, isi_lengkap, created_at FROM berita_pengumuman WHERE status_publish='Terbit' ORDER BY id DESC LIMIT 5", conn)
    conn.close()
    for _, n in df_news.iterrows():
        with st.expander(f"[{n['tipe']}] {n['judul']} ({n['created_at']})"):
            st.write(n["isi_lengkap"])

# 2. UI LOGIN & REGISTRASI MEMBER (TANPA NIK, TANPA TPK, + LUPA PASSWORD EMAIL OTP)
elif nav == "2. UI Login & Registrasi Member":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-indigo">PORTAL AUTENTIKASI TERPADU</span>
        <h1>2. UI Login, Registrasi & Lupa Password Member</h1>
        <p>Registrasi praktis tanpa NIK & tanpa input nilai TPK. Dilengkapi pemulihan kata sandi otomatis ke email pengguna.</p>
    </div>
    """, unsafe_allow_html=True)

    t_login, t_reg, t_lupa = st.tabs([
        "🔑 Masuk (Login)",
        "📝 Registrasi Member Baru (Tanpa NIK)",
        "📧 Lupa Password (Kirim ke Email User)"
    ])

    with t_login:
        with st.form("form_login_portal"):
            lg_email = st.text_input("Alamat Email")
            lg_pass  = st.text_input("Kata Sandi", type="password")
            if st.form_submit_button("Masuk ke Sistem", type="primary"):
                user_obj, msg = authenticate_user(lg_email, lg_pass)
                if msg == "OK" and user_obj:
                    st.session_state.current_user = user_obj
                    role_map = {
                        "Admin": "7. UI Member Operator & Admin",
                        "Operator": "7. UI Member Operator & Admin",
                        "Member Gratis": "3. UI Member Gratis",
                        "Member Premium SKD": "4. UI Member Premium SKD",
                        "Member Premium SKB": "5. UI Member Premium SKB",
                        "Member Gold (SKD & SKB)": "6. UI Member Gold (SKD & SKB)",
                    }
                    st.session_state.active_nav = role_map.get(user_obj["role"], "1. UI Dashboard & Portal Umum")
                    st.rerun()
                else:
                    st.error(msg)

    with t_reg:
        st.info(
            "💳 **Informasi Pembayaran & Verifikasi Paket Berbayar (Premium SKD, Premium SKB, Gold):**\n\n"
            f"• Pembayaran Melalui **{REKENING_PEMBAYARAN}**\n\n"
            f"• Status awal paket berbayar: **Menunggu verifikasi admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT})**"
        )
        df_paket_induk = get_master_items("PAKET_KEANGGOTAAN")
        df_waktu_induk = get_master_items("MODE_WAKTU_CAT")
        df_formasi_induk = get_master_items("JENIS_FORMASI")

        waktu_opts = df_waktu_induk["label_item"].tolist() if not df_waktu_induk.empty else ["Reguler (100 Menit SKD / 90 Menit SKB)"]
        formasi_opts = df_formasi_induk["label_item"].tolist() if not df_formasi_induk.empty else ["Formasi Umum"]

        with st.form("form_registrasi_tanpa_nik"):
            rg_nama = st.text_input("Nama Lengkap & Gelar")
            rg_email = st.text_input("Alamat Email Aktif")
            rg_wa = st.text_input("Nomor WhatsApp Aktif (untuk konfirmasi verifikasi)")
            rg_pass = st.text_input("Buat Kata Sandi", type="password")
            rg_role = st.selectbox("Pilih Paket Keanggotaan:", [
                "Member Gratis",
                "Member Premium SKD",
                "Member Premium SKB",
                "Member Gold (SKD & SKB)"
            ])
            rc1, rc2 = st.columns(2)
            rg_waktu = rc1.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", waktu_opts)
            rg_formasi = rc2.selectbox("Jenis Penetapan Formasi:", formasi_opts)

            if st.form_submit_button("✅ Daftar Akun Sekarang", type="primary"):
                ok, info_msg = register_member(rg_nama, rg_email, rg_wa, rg_pass, rg_role, rg_waktu, rg_formasi)
                if ok:
                    if info_msg == "Aktif":
                        st.success("🎉 Registrasi Member Gratis berhasil & langsung AKTIF! Silakan masuk pada tab Login.")
                    else:
                        st.warning(
                            f"⏳ Registrasi **{rg_role}** berhasil dicatat dengan status **{info_msg}**.\n\n"
                            f"Silakan lakukan transfer ke **{REKENING_PEMBAYARAN}** dan konfirmasi ke **{DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}**."
                        )
                else:
                    st.error(info_msg)

    with t_lupa:
        st.write("Masukkan email terdaftar Anda untuk menerima kode verifikasi OTP pengaturan ulang kata sandi.")
        with st.form("form_kirim_otp_email"):
            fp_email = st.text_input("Email Terdaftar Anda", value=st.session_state.get("otp_target_email", ""))
            if st.form_submit_button("📨 Kirim Kode Reset ke Email User", type="primary"):
                ok, msg_otp, fallback_code = request_password_reset_email(fp_email)
                if ok:
                    st.session_state.otp_target_email = fp_email.strip()
                    st.session_state.otp_preview_code = fallback_code
                    st.success(msg_otp)
                    if fallback_code:
                        st.info(f"🔑 **Kode Verifikasi OTP Anda:** `{fallback_code}` (salin kode ini ke kolom verifikasi di bawah).")
                else:
                    st.error(msg_otp)

        with st.form("form_verifikasi_otp_baru"):
            v_email = st.text_input("Konfirmasi Email", value=st.session_state.get("otp_target_email", ""))
            v_otp   = st.text_input("Masukkan 6 Digit Kode OTP", value=st.session_state.get("otp_preview_code") or "")
            v_new_p = st.text_input("Kata Sandi Baru (Minimal 6 karakter)", type="password")
            if st.form_submit_button("🔒 Simpan Kata Sandi Baru"):
                ok_r, msg_r = verify_and_reset_password(v_email, v_otp, v_new_p)
                if ok_r:
                    st.session_state.otp_preview_code = None
                    st.success(msg_r)
                else:
                    st.error(msg_r)

# 3. UI MEMBER GRATIS
elif nav == "3. UI Member Gratis":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-teal">MEMBER GRATIS • BASIC / STANDARD (DASAR)</span>
        <h1>3. UI Member Gratis — Simulasi SKD Dasar</h1>
        <p>Paket Try Out SKD 110 Soal • Durasi 100 Menit (130 Menit Disabilitas Netra) • Tingkat Kesulitan Basic / Standard (Dasar).</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="pro-card">
        <h3>📦 Try Out Nasional SKD Dasar #01 (Gratis)</h3>
        <p>Komposisi Resmi: <strong>30 TWK + 35 TIU + 45 TKP = 110 Soal</strong> | Durasi: <strong>100 Menit</strong> | Level: <strong>Basic / Standard (Dasar)</strong> | Pengacakan Soal Otomatis.</p>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🚀 Mulai Try Out SKD Gratis (110 Soal • 100 Menit)", type="primary"):
        _go_to_exam("Try Out Member Gratis — SKD Basic / Standard (110 Soal)", "SKD", 110, 100, "Basic / Standard (Dasar)")

# 4. UI MEMBER PREMIUM SKD
elif nav == "4. UI Member Premium SKD":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-indigo">MEMBER PREMIUM SKD • INTERMEDIATE (MENENGAH)</span>
        <h1>4. UI Member Premium SKD (5 Paket Try Out • 110 Soal • 100 Menit)</h1>
        <p>Dilengkapi 5 Paket Try Out SKD 110 Soal (Durasi 100 Menit) tingkat Intermediate (Menengah) + Analisis Mendalam.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Premium SKD", "Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(f"🔒 Paket ini khusus **Member Premium SKD** atau **Member Gold**. Silakan daftar/login dan lakukan verifikasi ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}).")
    else:
        for i in range(1, 6):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**Try Out Premium SKD #{i:02d}** — 110 Soal (30 TWK, 35 TIU, 45 TKP) • 100 Menit • *Intermediate (Menengah)*")
            if c2.button(f"▶️ Kerjakan SKD #{i:02d}", key=f"btn_prem_skd_{i}", type="primary", use_container_width=True):
                _go_to_exam(f"Try Out Premium SKD #{i:02d} (Intermediate)", "SKD", 110, 100, "Intermediate (Menengah)")

# 5. UI MEMBER PREMIUM SKB
elif nav == "5. UI Member Premium SKB":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-teal">MEMBER PREMIUM SKB • INTERMEDIATE (MENENGAH)</span>
        <h1>5. UI Member Premium SKB (5 Paket Try Out • 100 Soal • 90 Menit)</h1>
        <p>Simulasi Seleksi Kompetensi Bidang 100 Soal (Durasi 90 Menit) tingkat Intermediate (Menengah) sesuai Diktum G KepmenPANRB 674/2026.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Premium SKB", "Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(f"🔒 Paket ini khusus **Member Premium SKB** atau **Member Gold**. Silakan daftar/login dan verifikasi ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}).")
    else:
        for i in range(1, 6):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**Try Out Premium SKB #{i:02d}** — 100 Soal Kompetensi Bidang • 90 Menit • *Intermediate (Menengah)*")
            if c2.button(f"▶️ Kerjakan SKB #{i:02d}", key=f"btn_prem_skb_{i}", type="primary", use_container_width=True):
                _go_to_exam(f"Try Out Premium SKB #{i:02d} (Intermediate)", "SKB", 100, 90, "Intermediate (Menengah)")

# 6. UI MEMBER GOLD (SKD & SKB)
elif nav == "6. UI Member Gold (SKD & SKB)":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-gold">MEMBER GOLD VIP • HOTS & FIELD REPORT (FR)</span>
        <h1>6. UI Member Gold (10 Try Out SKD + 5 Try Out SKB • HOTS & FR)</h1>
        <p>Akses penuh 10 Paket Try Out SKD (110 Soal • 100 Menit) dan 5 Paket Try Out SKB (100 Soal • 90 Menit) tingkat HOTS & FR.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(f"🔒 Paket VIP ini khusus **Member Gold (SKD & SKB)**. Silakan registrasi dan konfirmasi pembayaran ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}).")
    else:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.subheader("🏆 10 Try Out SKD — HOTS & FR (110 Soal • 100 Menit)")
            for i in range(1, 11):
                if st.button(f"🔥 Mulai SKD Gold HOTS & FR #{i:02d} (110 Soal)", key=f"gold_skd_{i}", use_container_width=True):
                    _go_to_exam(f"Try Out Gold VIP SKD HOTS & FR #{i:02d}", "SKD", 110, 100, "HOTS & FR (Tinggi / Field Report)")
        with col_g2:
            st.subheader("🎖️ 5 Try Out SKB — HOTS & FR (100 Soal • 90 Menit)")
            for i in range(1, 6):
                if st.button(f"⚡ Mulai SKB Gold HOTS & FR #{i:02d} (100 Soal)", key=f"gold_skb_{i}", use_container_width=True):
                    _go_to_exam(f"Try Out Gold VIP SKB HOTS & FR #{i:02d}", "SKB", 100, 90, "HOTS & FR (Tinggi / Field Report)")

# 7. UI MEMBER OPERATOR & ADMIN
elif nav == "7. UI Member Operator & Admin":
    render_admin_operator_panel()

# 8. SIMULASI CAT SISTEM BKN (ACAK RANDOM)
elif nav == "8. Simulasi CAT Sistem BKN (Acak Random)":
    render_cat_bkn_interface()
