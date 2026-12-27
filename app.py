# -*- coding: utf-8 -*-
"""Aplikasi Utama Sahabat Try Out CPNS 2026 (Multi-Role UI)."""

import random
import pandas as pd
import streamlit as st

from admin_panel import render_admin_panel
from cat_engine import render_cat_interface
from config_regulasi import (
    BRAND_NAME,
    BRAND_TAGLINE,
    PAYMENT_BANK,
    PAYMENT_OWNER,
    PAYMENT_WA,
    TINGKAT_KESULITAN_LIST,
)
from database import (
    commit_and_close,
    get_db_connection,
    init_db,
    register_device_session,
    release_device_session,
    safe_read_sql,
)
from ui_theme import apply_custom_theme

st.set_page_config(
    page_title=BRAND_NAME,
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Pastikan database, tabel, migrasi skema lama & akun Admin default selalu siap
init_db()
apply_custom_theme()

# Cek parameter URL khusus Admin (?admin=true)
try:
    is_admin_url = st.query_params.get("admin", "false").lower() == "true"
except Exception:
    is_admin_url = False

if "user" not in st.session_state:
    st.session_state["user"] = None
if "session_token" not in st.session_state:
    st.session_state["session_token"] = ""


def _render_logout_button() -> None:
    """Tombol Logout aman yang sekaligus melepas slot sesi perangkat aktif."""
    if st.sidebar.button("🚪 Logout", use_container_width=True):
        release_device_session(st.session_state.get("session_token", ""))
        st.session_state["user"] = None
        st.session_state["session_token"] = ""
        st.rerun()


def _render_public_dashboard() -> None:
    """Dashboard Publik 1 Laman Tunggal: Hero, Akses Akun 3 Kolom, Info Paket, Berita & Simulasi Kilat."""
    st.markdown(
        f"""
        <div class='hero-banner'>
            <h1>🎯 {BRAND_NAME}</h1>
            <p>{BRAND_TAGLINE}</p>
            <p><b>Kontribusi Pengembangan Sistem:</b> {PAYMENT_BANK} a.n. <b>{PAYMENT_OWNER}</b> |
               <b>Verifikasi WhatsApp:</b> {PAYMENT_WA}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if is_admin_url:
        st.warning("🔐 Mode Akses Khusus Admin & Operator Aktif (`?admin=true`).")

    # Akses Akun 3 Kolom
    c_login, c_reg, c_forgot = st.columns(3)

    with c_login:
        st.markdown("### 🔑 Masuk Akun")
        with st.form("form_login_main"):
            l_email = st.text_input("Email Terdaftar")
            l_pass = st.text_input("Password", type="password")
            if st.form_submit_button("Masuk Sekarang", type="primary", use_container_width=True):
                conn = get_db_connection()
                row = conn.execute(
                    "SELECT * FROM users WHERE LOWER(TRIM(email)) = LOWER(TRIM(?)) AND password = ?",
                    (l_email.strip(), l_pass.strip()),
                ).fetchone()
                conn.close()
                if not row:
                    st.error("Email atau password salah.")
                elif row["role"] not in ("Admin", "Operator") and row["status_verifikasi"] != "Aktif":
                    st.warning(
                        f"Akun Anda masih **{row['status_verifikasi']}**. "
                        f"Silakan konfirmasi ke Admin via WhatsApp **{PAYMENT_WA}**."
                    )
                elif is_admin_url and row["role"] not in ("Admin", "Operator"):
                    st.error("Akses ditolak: URL ini khusus untuk Admin & Operator.")
                else:
                    ok, msg_or_tok = register_device_session(row["id"], max_devices=2)
                    if not ok:
                        st.error(msg_or_tok)
                    else:
                        st.session_state["user"] = dict(row)
                        st.session_state["session_token"] = msg_or_tok
                        st.rerun()

    with c_reg:
        st.markdown("### 📝 Daftar Member Baru")
        with st.form("form_reg_main"):
            r_nama = st.text_input("Nama Lengkap")
            r_email = st.text_input("Email Aktif")
            r_wa = st.text_input("No. WhatsApp (Contoh: 0812...)")
            r_pass = st.text_input("Buat Password", type="password")
            r_paket = st.selectbox("Pilih Tingkatan Paket", TINGKAT_KESULITAN_LIST)
            if st.form_submit_button("Daftar Akun", use_container_width=True):
                if not (r_nama.strip() and r_email.strip() and r_pass.strip()):
                    st.error("Nama, Email, dan Password wajib diisi.")
                else:
                    try:
                        conn = get_db_connection()
                        conn.execute(
                            """
                            INSERT INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi)
                            VALUES (?, ?, ?, ?, 'Member', ?, 'Menunggu Verifikasi')
                            """,
                            (r_nama.strip(), r_email.strip().lower(), r_wa.strip(), r_pass.strip(), r_paket),
                        )
                        commit_and_close(conn)
                        st.success(
                            f"Pendaftaran berhasil! Akun aktif setelah verifikasi Admin via WA **{PAYMENT_WA}**. "
                            f"Kontribusi pengembangan: **{PAYMENT_BANK}** a.n. **{PAYMENT_OWNER}**."
                        )
                    except Exception:
                        st.error("Email tersebut sudah terdaftar. Silakan gunakan email lain atau login.")

    with c_forgot:
        st.markdown("### 🔁 Lupa Password")
        with st.form("form_forgot_otp"):
            f_email = st.text_input("Email Akun")
            if st.form_submit_button("Buat Kode OTP 6 Digit", use_container_width=True):
                otp = f"{random.randint(100000, 999999)}"
                conn = get_db_connection()
                cur = conn.execute(
                    "UPDATE users SET otp_code=? WHERE LOWER(TRIM(email))=LOWER(TRIM(?))",
                    (otp, f_email.strip()),
                )
                commit_and_close(conn)
                if cur.rowcount > 0:
                    st.info(f"Kode OTP Anda: **{otp}** (gunakan untuk reset di bawah).")
                else:
                    st.error("Email tidak ditemukan.")

        with st.form("form_reset_pw"):
            re_email = st.text_input("Konfirmasi Email")
            re_otp = st.text_input("Kode OTP")
            re_pass = st.text_input("Password Baru", type="password")
            if st.form_submit_button("Reset Password", use_container_width=True):
                conn = get_db_connection()
                cur = conn.execute(
                    "UPDATE users SET password=?, otp_code='' WHERE LOWER(TRIM(email))=LOWER(TRIM(?)) AND otp_code=? AND otp_code!=''",
                    (re_pass.strip(), re_email.strip(), re_otp.strip()),
                )
                commit_and_close(conn)
                if cur.rowcount > 0:
                    st.success("Password berhasil diperbarui! Silakan login.")
                else:
                    st.error("Email atau kode OTP tidak valid.")

    st.divider()

    # Ringkasan Live & Informasi Paket Try Out
    conn = get_db_connection()
    df_pkt = safe_read_sql("SELECT nama_paket, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga FROM paket_tryout WHERE aktif=1 ORDER BY harga ASC", conn)
    df_news = safe_read_sql("SELECT tipe, judul, isi, created_at FROM berita_pengumuman WHERE status='Publik' ORDER BY id DESC LIMIT 6", conn)
    total_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    total_member = conn.execute("SELECT COUNT(*) FROM users WHERE role='Member'").fetchone()[0]
    conn.close()

    m1, m2, m3 = st.columns(3)
    m1.metric("Bank Soal Terintegrasi", f"{total_soal} Butir")
    m2.metric("Member Terdaftar", f"{total_member} Peserta")
    m3.metric("Maksimal Perangkat / Akun", "2 Perangkat")

    col_p, col_b = st.columns([3, 2])
    with col_p:
        st.markdown("### 📦 Informasi Paket Try Out")
        if not df_pkt.empty:
            st.dataframe(df_pkt, use_container_width=True, hide_index=True)
        else:
            st.info("Paket Try Out sedang disiapkan oleh Admin.")

    with col_b:
        st.markdown("### 📰 Berita & Pengumuman Resmi")
        if not df_news.empty:
            for _, row in df_news.iterrows():
                with st.expander(f"[{row['tipe']}] {row['judul']}"):
                    st.write(row["isi"])
                    st.caption(f"Dipublikasikan: {row['created_at']}")
        else:
            st.info("Belum ada pengumuman terbaru.")

    st.divider()

    # Simulasi Kilat CAT SKD (10 Soal • 10 Menit)
    render_cat_interface(
        prefix="public_flash",
        title="Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
        jumlah_soal=10,
        durasi_menit=10,
        tingkat_kesulitan=None,
        user_id=None,
        paket_nama="Simulasi Kilat Publik",
        save_to_db=False,
    )


def _render_member_room(user: dict) -> None:
    """Ruang Try Out Member dengan filter tingkatan soal ketat & anti-duplikasi."""
    st.sidebar.success(f"👤 **{user['nama']}**\n\nRole: `{user['role']}`\n\nPaket: `{user['paket_pilihan']}`")
    _render_logout_button()

    st.markdown(
        f"""
        <div class='hero-banner'>
            <h1>🎓 Ruang Try Out Member — {BRAND_NAME}</h1>
            <p>Selamat datang, <b>{user['nama']}</b> | Tingkatan Soal Aktif: <b>{user['paket_pilihan']}</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    menu = st.sidebar.radio("Navigasi Member", ["🖥️ Mulai Try Out CAT", "📊 Riwayat Skor Ujian Saya", "📦 Paket & Pembayaran"])

    if menu == "🖥️ Mulai Try Out CAT":
        render_cat_interface(
            prefix=f"mem_cat_{user['id']}",
            title=f"Try Out SKD CPNS 2026 ({user['paket_pilihan']})",
            jumlah_soal=110,
            durasi_menit=100,
            tingkat_kesulitan=user["paket_pilihan"],
            user_id=user["id"],
            paket_nama=f"Paket {user['paket_pilihan']}",
            save_to_db=True,
        )

    elif menu == "📊 Riwayat Skor Ujian Saya":
        st.markdown("### 📊 Riwayat Skor Ujian Saya")
        conn = get_db_connection()
        df_h = safe_read_sql(
            """
            SELECT created_at, paket_nama, tingkat_kesulitan, skor_twk, skor_tiu, skor_tkp, skor_total, status_lulus
            FROM riwayat_ujian WHERE user_id=? ORDER BY id DESC
            """,
            conn,
            params=(user["id"],),
        )
        conn.close()
        if df_h.empty:
            st.info("Anda belum memiliki riwayat ujian.")
        else:
            st.dataframe(df_h, use_container_width=True, hide_index=True)

    else:
        st.markdown("### 📦 Pemesanan Paket Try Out Tambahan")
        st.info(
            f"Setelah membuat pesanan, silakan konfirmasi via WhatsApp **{PAYMENT_WA}**.\n\n"
            f"Kontribusi Pengembangan Sistem: **{PAYMENT_BANK}** a.n. **{PAYMENT_OWNER}**."
        )
        conn = get_db_connection()
        df_p = safe_read_sql("SELECT id, nama_paket, tingkat_kesulitan, jumlah_tryout, harga FROM paket_tryout WHERE aktif=1", conn)
        conn.close()
        if not df_p.empty:
            st.dataframe(df_p, use_container_width=True, hide_index=True)
            opsi = {f"{r['nama_paket']} (Rp {int(r['harga']):,})": (int(r["id"]), int(r["harga"])) for _, r in df_p.iterrows()}
            pilih = st.selectbox("Pilih Paket", list(opsi.keys()))
            if st.button("🛒 Pesan Paket Sekarang", type="primary"):
                pid, hrg = opsi[pilih]
                conn = get_db_connection()
                conn.execute(
                    "INSERT INTO pesanan_paket (user_id, paket_id, nominal, status) VALUES (?,?,?, 'Menunggu Verifikasi')",
                    (user["id"], pid, hrg),
                )
                commit_and_close(conn)
                st.success("Pesanan berhasil dicatat! Silakan tunggu verifikasi Admin.")


# ------------------------------------------------------------------------------
# ROUTING UTAMA MULTI-ROLE
# ------------------------------------------------------------------------------
current_user = st.session_state.get("user")
if not current_user:
    _render_public_dashboard()
elif current_user.get("role") in ("Admin", "Operator"):
    st.sidebar.info(f"🛡️ **{current_user['nama']}**\n\nRole: `{current_user['role']}`")
    _render_logout_button()
    render_admin_panel()
else:
    _render_member_room(current_user)
