# app.py — Sahabat Try Out CPNS 2026 (Multi-Role UI, Dashboard 1 Laman Tunggal)

import pandas as pd
import streamlit as st

from config_regulasi import (
    APP_TITLE,
    APP_SUBTITLE,
    KETENTUAN_SKB,
    PAYMENT_WA_LINK,
)
from database import (
    init_db,
    get_db_connection,
    commit_and_close,
    get_payment_settings,
    register_device_session,
    release_device_session,
    get_member_active_packages,
)
from ui_theme import apply_theme
from cat_engine import run_cat_exam
from admin_panel import render_admin_panel

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

init_db()
apply_theme()

user = st.session_state.get("user")

# Header Hero Utama
st.markdown(
    f"""
    <div class="hero-card">
        <span class="hero-badge">SELEKSI CPNS 2026 • RESMI CAT BKN</span>
        <h1>🎓 {APP_TITLE}</h1>
        <p style="margin:0;color:#CBD5E1;font-size:1.05rem;">{APP_SUBTITLE}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# MODE 1: ADMIN / OPERATOR (SUDAH LOGIN)
# ==============================================================================
if user and user.get("role") in ("Admin", "Operator"):
    c_info, c_out = st.columns([5, 1])
    c_info.success(f"🛡️ Login sebagai **{user['nama']}** ({user['role']})")
    if c_out.button("🚪 Keluar", use_container_width=True):
        release_device_session(st.session_state.pop("device_token", ""))
        st.session_state.pop("user", None)
        st.rerun()
    render_admin_panel()

# ==============================================================================
# MODE 2: MEMBER (SUDAH LOGIN & TERVERIFIKASI)
# ==============================================================================
elif user and user.get("role") == "Member":
    c_info, c_out = st.columns([5, 1])
    c_info.success(f"👤 Selamat datang, **{user['nama']}** (`{user['email']}`)")
    if c_out.button("🚪 Keluar / Ganti Akun", use_container_width=True):
        release_device_session(st.session_state.pop("device_token", ""))
        st.session_state.pop("user", None)
        st.rerun()

    menu_member = st.radio(
        "Navigasi Ruang Member:",
        [
            "🎯 Ruang Try Out Member — SKD 110 Butir",
            "🛒 Beli / Upgrade Paket Baru",
            "👤 Edit Profil & Ubah Password",
        ],
        horizontal=True,
    )

    if menu_member == "🎯 Ruang Try Out Member — SKD 110 Butir":
        pkgs = get_member_active_packages(user["id"])
        if not pkgs:
            st.warning("Anda belum memiliki paket Try Out aktif. Silakan ajukan pembelian/upgrade paket baru.")
        else:
            opsi_label = [
                f"{p['nama_paket']} [{p['tingkat_kesulitan']}] — Kuota {p['terpakai']}/{p['kuota_tryout']}"
                for p in pkgs
            ]
            chosen_idx = st.selectbox("Pilih Paket Aktif:", list(range(len(pkgs))), format_func=lambda i: opsi_label[i])
            p_sel = pkgs[chosen_idx]
            quota_exceeded = int(p_sel["terpakai"]) >= int(p_sel["kuota_tryout"])
            run_cat_exam(
                user_id=user["id"],
                nama_peserta=user["nama"],
                paket_label=p_sel["nama_paket"],
                tingkat=p_sel["tingkat_kesulitan"],
                jumlah_soal=int(p_sel["jumlah_soal"]),
                duration_minutes=int(p_sel["durasi_menit"]),
                is_demo=False,
                quota_exceeded=quota_exceeded,
                paket_aktif_id=int(p_sel["id"]),
            )

        st.divider()
        st.markdown("#### 📊 Riwayat Skor Ujian Saya")
        conn = get_db_connection()
        df_r = pd.read_sql_query(
            "SELECT paket_label, tingkat_kesulitan, skor_twk, skor_tiu, skor_tkp, skor_total, status_lulus, selesai_at FROM riwayat_ujian WHERE user_id=? ORDER BY id DESC",
            conn,
            params=(user["id"],),
        )
        conn.close()
        if df_r.empty:
            st.info("Belum ada riwayat ujian.")
        else:
            st.dataframe(df_r, use_container_width=True, hide_index=True)

    elif menu_member == "🛒 Beli / Upgrade Paket Baru":
        pay = get_payment_settings()
        st.markdown(
            f"""
            <div class="payment-card">
                <strong>💳 Informasi Kontribusi Pengembangan Sistem</strong><br>
                • {pay['PAYMENT_BANK_1']}<br>
                • {pay['PAYMENT_BANK_2']}<br>
                • Konfirmasi Wajib WA Admin: <a href="{PAYMENT_WA_LINK}" target="_blank">{pay['PAYMENT_WA']}</a>
            </div>
            """,
            unsafe_allow_html=True,
        )
        conn = get_db_connection()
        df_pk = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY harga ASC", conn)
        conn.close()
        if df_pk.empty:
            st.info("Belum ada paket tersedia.")
        else:
            with st.form("member_beli_paket"):
                pilihan = st.selectbox(
                    "Pilih Paket Baru:",
                    df_pk["nama_paket"].tolist(),
                )
                ref = st.text_input("No. Referensi / Nama Pengirim Transfer")
                if st.form_submit_button("Ajukan Pembelian Paket", type="primary"):
                    row_pk = df_pk[df_pk["nama_paket"] == pilihan].iloc[0]
                    conn = get_db_connection()
                    conn.execute(
                        "INSERT INTO pesanan_paket (user_id, nama_member, email_member, nama_paket, harga, bukti_ref) VALUES (?,?,?,?,?,?)",
                        (user["id"], user["nama"], user["email"], pilihan, int(row_pk["harga"]), ref.strip()),
                    )
                    commit_and_close(conn)
                    st.success("Pengajuan berhasil! Paket baru akan otomatis aktif setelah diverifikasi Admin.")

    else:
        st.subheader("👤 Edit Profil & Ubah Password")
        with st.form("member_edit_profil"):
            pn = st.text_input("Nama Lengkap", value=user.get("nama", ""))
            pw = st.text_input("No. WhatsApp", value=user.get("no_wa", ""))
            pp = st.text_input("Password Baru (kosongkan jika tidak diubah)", type="password")
            if st.form_submit_button("Simpan Perubahan", type="primary"):
                conn = get_db_connection()
                if pp.strip():
                    conn.execute("UPDATE users SET nama=?, no_wa=?, password=? WHERE id=?", (pn.strip(), pw.strip(), pp.strip(), user["id"]))
                else:
                    conn.execute("UPDATE users SET nama=?, no_wa=? WHERE id=?", (pn.strip(), pw.strip(), user["id"]))
                commit_and_close(conn)
                user["nama"] = pn.strip()
                user["no_wa"] = pw.strip()
                st.session_state["user"] = user
                st.success("Profil berhasil diperbarui!")

# ==============================================================================
# MODE 3: DASHBOARD PUBLIK (1 LAMAN TUNGGAL TANPA TAB)
# ==============================================================================
else:
    conn = get_db_connection()
    jml_selesai_to = conn.execute("SELECT COUNT(*) FROM riwayat_ujian").fetchone()[0]
    jml_member = conn.execute("SELECT COUNT(*) FROM users WHERE role='Member'").fetchone()[0]
    jml_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    df_paket = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY harga ASC", conn)
    df_berita = pd.read_sql_query("SELECT * FROM berita_pengumuman ORDER BY id DESC", conn)
    conn.close()

    # 1. Info Pembayaran & Verifikasi WA Resmi
    pay = get_payment_settings()
    st.markdown(
        f"""
        <div class="payment-card">
            <strong>💳 Kontribusi Pengembangan Sistem & Verifikasi Resmi</strong><br>
            • {pay['PAYMENT_BANK_1']}<br>
            • {pay['PAYMENT_BANK_2']}<br>
            • <strong>Wajib Verifikasi WA Admin:</strong> <a href="{PAYMENT_WA_LINK}" target="_blank">{pay['PAYMENT_WA']}</a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Akses Akun (3 Kolom dalam 1 Laman Tanpa Tab)
    st.markdown("### 🔐 Akses Akun Member & Admin")
    col_login, col_daftar, col_lupa = st.columns(3)

    with col_login:
        with st.container(border=True):
            st.markdown("#### 🔐 Masuk Akun")
            with st.form("dash_form_login"):
                l_email = st.text_input("Email Terdaftar", key="dash_l_email")
                l_pass = st.text_input("Password", type="password", key="dash_l_pass")
                submit_login = st.form_submit_button("Masuk Sekarang", use_container_width=True, type="primary")
            if submit_login:
                c_l = get_db_connection()
                user_row = c_l.execute(
                    "SELECT * FROM users WHERE LOWER(TRIM(email))=LOWER(TRIM(?)) AND TRIM(password)=TRIM(?)",
                    (l_email.strip(), l_pass.strip()),
                ).fetchone()
                c_l.close()
                if not user_row:
                    st.error("Email atau password salah.")
                elif user_row["role"] == "Member" and user_row["status_verifikasi"] != "Terverifikasi":
                    st.warning("Akun belum diverifikasi Admin. Silakan konfirmasi via WA 0857-6822-9932.")
                else:
                    ok_dev, dev_token_or_msg = register_device_session(user_row["id"], max_devices=2)
                    if not ok_dev:
                        st.error(dev_token_or_msg)
                    else:
                        st.session_state["device_token"] = dev_token_or_msg
                        st.session_state["user"] = dict(user_row)
                        st.rerun()

    with col_daftar:
        with st.container(border=True):
            st.markdown("#### 📝 Daftar Member Baru")
            with st.form("dash_form_daftar"):
                d_nama = st.text_input("Nama Lengkap", key="dash_d_nama")
                d_email = st.text_input("Email Aktif", key="dash_d_email")
                d_wa = st.text_input("No. WhatsApp", key="dash_d_wa")
                d_pass = st.text_input("Buat Password", type="password", key="dash_d_pass")
                paket_opts = df_paket["nama_paket"].tolist() if not df_paket.empty else ["Paket Gratis"]
                d_paket = st.selectbox("Pilihan Paket", paket_opts, key="dash_d_paket")
                submit_daftar = st.form_submit_button("Daftar Sekarang", use_container_width=True)
            if submit_daftar:
                if not (d_nama.strip() and d_email.strip() and d_pass.strip()):
                    st.warning("Nama, email, dan password wajib diisi.")
                else:
                    try:
                        c_d = get_db_connection()
                        c_d.execute(
                            "INSERT INTO users (nama, email, no_wa, password, role, paket_pilihan, status_verifikasi) VALUES (?,?,?,?, 'Member', ?, 'Menunggu Verifikasi')",
                            (d_nama.strip(), d_email.strip().lower(), d_wa.strip(), d_pass.strip(), d_paket),
                        )
                        commit_and_close(c_d)
                        st.success("Pendaftaran berhasil! Silakan verifikasi via WA Admin.")
                    except Exception as e:
                        st.error(f"Gagal mendaftar (email mungkin sudah terdaftar): {e}")

    with col_lupa:
        with st.container(border=True):
            st.markdown("#### 🔑 Lupa Password")
            with st.form("dash_form_lupa"):
                f_email = st.text_input("Email Akun Anda", key="dash_f_email")
                f_wa = st.text_input("No. WhatsApp Terdaftar", key="dash_f_wa")
                f_new_pass = st.text_input("Password Baru", type="password", key="dash_f_new_pass")
                submit_lupa = st.form_submit_button("Reset Password", use_container_width=True)
            if submit_lupa:
                c_f = get_db_connection()
                row_f = c_f.execute(
                    "SELECT id FROM users WHERE LOWER(email)=LOWER(?) AND no_wa=?",
                    (f_email.strip(), f_wa.strip()),
                ).fetchone()
                if row_f and f_new_pass.strip():
                    c_f.execute("UPDATE users SET password=? WHERE id=?", (f_new_pass.strip(), row_f["id"]))
                    commit_and_close(c_f)
                    st.success("Password berhasil diperbarui! Silakan login.")
                else:
                    c_f.close()
                    st.error("Data email / WhatsApp tidak cocok atau password baru kosong.")

    st.divider()

    # 3. Visualisasi & Detail Data Live
    st.markdown("### 📊 Visualisasi & Detail Data Live")
    c1, c2, c3 = st.columns(3)
    c1.metric("✅ Jumlah Selesai Try Out", jml_selesai_to)
    c2.metric("👥 Jumlah Member", jml_member)
    c3.metric("📚 Jumlah Soal", jml_soal)

    df_chart = pd.DataFrame({
        "Indikator": ["Selesai Try Out", "Member Terdaftar", "Bank Soal"],
        "Jumlah": [jml_selesai_to, jml_member, jml_soal],
    }).set_index("Indikator")
    st.bar_chart(df_chart, use_container_width=True)

    st.divider()

    # 4. Berita, Informasi Paket, & Pengumuman (1 Laman)
    col_b, col_p, col_pg = st.columns(3)
    with col_b:
        st.markdown("#### 📰 Berita")
        berita_only = df_berita[df_berita["kategori"].str.contains("Berita", case=False, na=False)]
        if berita_only.empty:
            st.info("Belum ada berita terbaru.")
        for _, b in berita_only.iterrows():
            with st.expander(b["judul"]):
                st.write(b["isi"])

    with col_p:
        st.markdown("#### 📦 Informasi Paket")
        if not df_paket.empty:
            for _, pk in df_paket.iterrows():
                with st.expander(f"{pk['nama_paket']} — Rp {int(pk.get('harga', 0)):,}".replace(",", ".")):
                    st.write(f"Tingkat: **{pk.get('tingkat_kesulitan', 'Basic / Standard')}**")
                    st.write(f"Jumlah Try Out: **{pk.get('jumlah_tryout', 0)}x** | Durasi: **{pk.get('durasi_menit', 100)} Menit**")
                    st.caption(pk.get("deskripsi", ""))
        else:
            st.info("Informasi paket belum tersedia.")

    with col_pg:
        st.markdown("#### 📢 Pengumuman")
        peng_only = df_berita[~df_berita["kategori"].str.contains("Berita", case=False, na=False)]
        if peng_only.empty:
            st.info("Belum ada pengumuman resmi.")
        for _, b in peng_only.iterrows():
            with st.expander(b["judul"]):
                st.write(b["isi"])

    st.info(KETENTUAN_SKB)
    st.divider()

    # 5. Simulasi Kilat CAT SKD (10 Soal • 10 Menit)
    st.markdown("### ⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)")
    run_cat_exam(
        user_id=0,
        nama_peserta="Tamu Dashboard",
        paket_label="Simulasi Kilat Dashboard",
        tingkat="Basic / Standard",
        jumlah_soal=10,
        duration_minutes=10,
        is_demo=True,
    )
