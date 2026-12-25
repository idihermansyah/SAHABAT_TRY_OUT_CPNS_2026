# -*- coding: utf-8 -*-
"""Aplikasi Utama Sahabat Try Out CPNS 2026 — Dashboard Publik 1 Laman Tunggal & Multi-Role UI."""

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
)
from ui_theme import apply_custom_theme

st.set_page_config(page_title=BRAND_NAME, page_icon="🏛️", layout="wide")
apply_custom_theme()
init_db()

if "user" not in st.session_state:
    st.session_state["user"] = None
if "dev_token" not in st.session_state:
    st.session_state["dev_token"] = ""


def logout_user() -> None:
    if st.session_state.get("dev_token"):
        release_device_session(st.session_state["dev_token"])
    st.session_state["user"] = None
    st.session_state["dev_token"] = ""
    st.rerun()


# ==============================================================================
# JIKA SUDAH LOGIN (ROLE: ADMIN / OPERATOR / MEMBER)
# ==============================================================================
if st.session_state["user"]:
    user = st.session_state["user"]
    with st.sidebar:
        st.markdown(f"### 👋 {user['nama']}")
        st.caption(f"Role: **{user['role']}** | Paket: **{user.get('paket_pilihan','-')}**")
        if st.button("🚪 Keluar / Ganti Akun", use_container_width=True):
            logout_user()

    if user["role"] in ("Admin", "Operator"):
        render_admin_panel()
    else:
        st.markdown(f"## 🎓 Ruang Try Out Member — {user['nama']}")
        menu_m = st.radio(
            "Menu Member:",
            ["🖥️ Ruang Try Out CAT BKN", "🛒 Beli / Upgrade Paket Baru", "📈 Riwayat Skor Ujian Saya"],
            horizontal=True,
        )

        if menu_m == "🖥️ Ruang Try Out CAT BKN":
            conn = get_db_connection()
            pkt_rows = conn.execute(
                """
                SELECT mpa.id, mpa.kuota_total, mpa.kuota_terpakai, p.nama_paket, p.tingkat_kesulitan, p.jumlah_soal, p.durasi_menit
                FROM member_paket_aktif mpa
                JOIN paket_tryout p ON p.id = mpa.paket_id
                WHERE mpa.user_id=? AND mpa.status='Aktif'
                """,
                (user["id"],),
            ).fetchall()
            conn.close()

            if pkt_rows:
                pilih_pkt = st.selectbox(
                    "Pilih Paket Aktif:",
                    pkt_rows,
                    format_func=lambda r: f"{r['nama_paket']} ({r['tingkat_kesulitan']}) — Sisa Kuota: {r['kuota_total'] - r['kuota_terpakai']}",
                )
                kuota_habis = pilih_pkt["kuota_terpakai"] >= pilih_pkt["kuota_total"]
                render_cat_interface(
                    prefix=f"mem_cat_{pilih_pkt['id']}",
                    title=f"Try Out SKD — {pilih_pkt['nama_paket']}",
                    jumlah_soal=pilih_pkt["jumlah_soal"],
                    durasi_menit=pilih_pkt["durasi_menit"],
                    tingkat_kesulitan=pilih_pkt["tingkat_kesulitan"],
                    user_id=user["id"],
                    paket_nama=pilih_pkt["nama_paket"],
                    quota_exceeded=kuota_habis,
                    save_to_db=True,
                )
            else:
                render_cat_interface(
                    prefix="mem_cat_default",
                    title=f"Try Out SKD — {user.get('paket_pilihan','Basic / Standard')}",
                    jumlah_soal=110,
                    durasi_menit=100,
                    tingkat_kesulitan=user.get("paket_pilihan", "Basic / Standard"),
                    user_id=user["id"],
                    paket_nama=user.get("paket_pilihan", "Basic / Standard"),
                    quota_exceeded=False,
                    save_to_db=True,
                )

        elif menu_m == "🛒 Beli / Upgrade Paket Baru":
            st.info(f"Transfer ke **{PAYMENT_BANK} a.n. {PAYMENT_OWNER}** | Konfirmasi WA: **{PAYMENT_WA}**")
            conn = get_db_connection()
            pkts = conn.execute("SELECT * FROM paket_tryout WHERE aktif=1").fetchall()
            conn.close()
            for pk in pkts:
                with st.container(border=True):
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"**{pk['nama_paket']}** (`{pk['tingkat_kesulitan']}`) — Rp {pk['harga']:,}")
                    c1.caption(f"{pk['jumlah_tryout']}x Try Out • {pk['jumlah_soal']} Soal • {pk['durasi_menit']} Menit")
                    if c2.button("🛒 Ajukan Beli", key=f"buy_{pk['id']}"):
                        conn = get_db_connection()
                        conn.execute(
                            "INSERT INTO pesanan_paket (user_id, paket_id, nominal, status) VALUES (?,?,?, 'Menunggu Verifikasi')",
                            (user["id"], pk["id"], pk["harga"]),
                        )
                        commit_and_close(conn)
                        st.success("Pengajuan pembelian terkirim! Menunggu verifikasi Admin.")

        else:
            conn = get_db_connection()
            df_h = pd.read_sql_query(
                "SELECT created_at, paket_nama, tingkat_kesulitan, skor_twk, skor_tiu, skor_tkp, skor_total, status_lulus FROM riwayat_ujian WHERE user_id=? ORDER BY id DESC",
                conn,
                params=(user["id"],),
            )
            conn.close()
            if df_h.empty:
                st.info("Belum ada riwayat ujian.")
            else:
                st.dataframe(df_h, use_container_width=True, hide_index=True)

# ==============================================================================
# DASHBOARD PUBLIK — 1 LAMAN TUNGGAL TANPA TAB LAIN
# ==============================================================================
else:
    st.markdown(
        f"""
        <div class='hero-banner'>
            <h1>🏛️ {BRAND_NAME}</h1>
            <p>{BRAND_TAGLINE}</p>
            <p>Pembayaran Resmi: <b>{PAYMENT_BANK} a.n. {PAYMENT_OWNER}</b> &nbsp;|&nbsp; Konfirmasi WhatsApp: <b>{PAYMENT_WA}</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 1. AKSES AKUN 3 KOLOM SEJAJAR (TANPA TAB)
    col_login, col_reg, col_otp = st.columns(3)

    with col_login:
        with st.container(border=True):
            st.markdown("### 🔐 Masuk Akun")
            with st.form("form_login"):
                email_login = st.text_input("Email Terdaftar")
                pass_login = st.text_input("Password", type="password")
                if st.form_submit_button("Masuk Sekarang", type="primary", use_container_width=True):
                    email_in = email_login.strip().lower()
                    pass_in = pass_login.strip()
                    conn = get_db_connection()
                    user_row = conn.execute(
                        "SELECT * FROM users WHERE LOWER(TRIM(email)) = ? AND password = ?",
                        (email_in, pass_in),
                    ).fetchone()
                    conn.close()

                    if not user_row:
                        st.error("Email atau password salah.")
                    elif user_row["status_verifikasi"] not in ("Aktif", "Terverifikasi") and user_row["role"] != "Admin":
                        st.warning("Akun Anda menunggu verifikasi Admin.")
                    else:
                        ok_dev, dev_token_or_msg = register_device_session(user_row["id"], max_devices=2)
                        if not ok_dev:
                            st.error(dev_token_or_msg)
                        else:
                            st.session_state["user"] = dict(user_row)
                            st.session_state["dev_token"] = dev_token_or_msg
                            st.rerun()

    with col_reg:
        with st.container(border=True):
            st.markdown("### 📝 Daftar Member Baru")
            with st.form("form_register"):
                r_nama = st.text_input("Nama Lengkap")
                r_email = st.text_input("Email Aktif")
                r_wa = st.text_input("No. WhatsApp")
                r_pass = st.text_input("Buat Password", type="password")
                r_pkt = st.selectbox("Tingkatan Paket", TINGKAT_KESULITAN_LIST)
                if st.form_submit_button("Daftar Member", use_container_width=True):
                    if not r_nama.strip() or not r_email.strip() or not r_pass.strip():
                        st.error("Lengkapi nama, email, dan password.")
                    else:
                        try:
                            conn = get_db_connection()
                            conn.execute(
                                "INSERT INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi) VALUES (?,?,?,?, 'Member', ?, 'Menunggu Verifikasi')",
                                (r_nama.strip(), r_email.strip().lower(), r_wa.strip(), r_pass.strip(), r_pkt),
                            )
                            commit_and_close(conn)
                            st.success("Pendaftaran berhasil! Hubungi Admin untuk aktivasi.")
                        except Exception:
                            st.error("Email sudah terdaftar.")

    with col_otp:
        with st.container(border=True):
            st.markdown("### 🔑 Lupa Password")
            with st.form("form_forgot"):
                f_email = st.text_input("Email Akun")
                if st.form_submit_button("Kirim Kode OTP", use_container_width=True):
                    otp = str(random.randint(100000, 999999))
                    conn = get_db_connection()
                    conn.execute("UPDATE users SET otp_code=? WHERE LOWER(TRIM(email))=?", (otp, f_email.strip().lower()))
                    commit_and_close(conn)
                    st.info(f"Kode OTP simulasi: **{otp}** (hubungi Admin jika perlu bantuan).")

    st.divider()

    # 2. VISUALISASI & DETAIL DATA LIVE
    st.markdown("## 📊 Visualisasi & Detail Data Live")
    conn = get_db_connection()
    jml_selesai = conn.execute("SELECT COUNT(*) FROM riwayat_ujian").fetchone()[0]
    jml_member = conn.execute("SELECT COUNT(*) FROM users WHERE role='Member'").fetchone()[0]
    jml_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    try:
        df_berita = pd.read_sql_query("SELECT judul, isi, created_at FROM berita_pengumuman WHERE tipe='Berita' ORDER BY id DESC LIMIT 5", conn)
    except Exception:
        df_berita = pd.DataFrame()
    try:
        df_pengumuman = pd.read_sql_query("SELECT judul, isi, created_at FROM berita_pengumuman WHERE tipe='Pengumuman' ORDER BY id DESC LIMIT 5", conn)
    except Exception:
        df_pengumuman = pd.DataFrame()
    try:
        df_paket = pd.read_sql_query("SELECT nama_paket, tingkat_kesulitan, jumlah_tryout, jumlah_soal, durasi_menit, harga, deskripsi FROM paket_tryout WHERE aktif=1", conn)
    except Exception:
        df_paket = pd.DataFrame()
    conn.close()

    m1, m2, m3 = st.columns(3)
    m1.metric("Jumlah Selesai Try Out", f"{jml_selesai:,} Sesi")
    m2.metric("Jumlah Member", f"{jml_member:,} Akun")
    m3.metric("Jumlah Soal", f"{jml_soal:,} Butir")

    st.bar_chart(pd.DataFrame({"Metrik": ["Selesai Try Out", "Member", "Bank Soal"], "Total": [jml_selesai, jml_member, jml_soal]}).set_index("Metrik"))

    st.divider()

    # 3. BERITA, INFORMASI PAKET & PENGUMUMAN
    i1, i2, i3 = st.columns(3)
    with i1:
        st.markdown("### 📰 Berita")
        if df_berita.empty:
            st.caption("Belum ada berita terbaru.")
        else:
            for _, r in df_berita.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{r['judul']}**")
                    st.caption(r["isi"])

    with i2:
        st.markdown("### 📦 Informasi Paket")
        if df_paket.empty:
            st.caption("Belum ada paket aktif.")
        else:
            for _, r in df_paket.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{r['nama_paket']}** — Rp {r['harga']:,}")
                    st.caption(f"{r['tingkat_kesulitan']} • {r['jumlah_tryout']}x TO • {r['jumlah_soal']} Soal")

    with i3:
        st.markdown("### 📢 Pengumuman")
        if df_pengumuman.empty:
            st.caption("Belum ada pengumuman resmi.")
        else:
            for _, r in df_pengumuman.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{r['judul']}**")
                    st.caption(r["isi"])

    st.divider()

    # 4. SIMULASI KILAT CAT SKD (10 SOAL • 10 MENIT)
    render_cat_interface(
        prefix="pub_kilat",
        title="Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
        jumlah_soal=10,
        durasi_menit=10,
        tingkat_kesulitan=None,
        user_id=None,
        paket_nama="Simulasi Kilat Publik",
        quota_exceeded=False,
        save_to_db=False,
    )
