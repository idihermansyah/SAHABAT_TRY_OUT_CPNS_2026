# app.py
import streamlit as st
import pandas as pd
from config_regulasi import APP_TITLE, APP_SUBTITLE, APP_ICON, KETENTUAN_SKB, PAYMENT_WA_LINK
from ui_theme import apply_theme
from database import (
    init_db, get_connection, register_member, authenticate_user,
    register_device_session, validate_device_session, remove_device_session,
    get_user_active_packages, count_user_completed_tryouts,
    create_package_order, get_user_orders, get_payment_settings, update_user_profile,
)
from cat_engine import render_cat_exam
from admin_panel import render_admin_panel

st.set_page_config(page_title=APP_TITLE, page_icon=APP_ICON, layout="wide")
apply_theme()
init_db()

if "user" in st.session_state and st.session_state["user"]:
    if not validate_device_session(st.session_state["user"]["id"], st.session_state.get("session_token", "")):
        st.session_state["user"] = None
        st.session_state["session_token"] = ""
        st.warning("Sesi berakhir. Silakan login kembali.")

with st.sidebar:
    st.markdown(f"## {APP_ICON} {APP_TITLE}")
    st.caption(APP_SUBTITLE)
    st.divider()
    if st.session_state.get("user"):
        u = st.session_state["user"]
        st.success(f"👤 **{u['nama_lengkap']}**\nRole: `{u['role']}`")
        if u["role"] in ("Admin", "Operator"):
            menu = st.radio("Navigasi", ["🛡️ Panel Admin & Operator", "🎯 Ruang Try Out Member", "🏠 Beranda Publik"])
        else:
            menu = st.radio("Navigasi", ["🎯 Ruang Try Out Member", "🛒 Beli / Upgrade Paket Baru", "👤 Edit Profil", "🏠 Beranda Publik"])
        if st.button("🚪 Keluar / Ganti Akun"):
            remove_device_session(st.session_state.get("session_token", ""))
            st.session_state["user"] = None
            st.session_state["session_token"] = ""
            st.rerun()
    else:
        menu = st.radio("Navigasi", ["🏠 Beranda Publik", "⚡ Simulasi Kilat CAT SKD", "📝 Daftar Member Baru", "🔑 Login"])

if menu == "🏠 Beranda Publik":
    st.markdown(
        f"""
        <div class="hero-card">
            <span class="badge-gold">PLATFORM RESMI SIMULASI CAT BKN 2026</span>
            <h1>{APP_ICON} {APP_TITLE}</h1>
            <p style="font-size:1.08rem;opacity:0.92;">{APP_SUBTITLE} — Soal Acak Anti-Duplikasi, Gambar BLOB Permanen & Multi-Paket Aktif</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    conn = get_connection()
    jml_member = conn.execute("SELECT COUNT(*) FROM users WHERE role='Member'").fetchone()[0]
    jml_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    jml_paket = conn.execute("SELECT COUNT(*) FROM paket_tryout").fetchone()[0]
    df_berita = pd.read_sql_query("SELECT judul, kategori, isi FROM berita_pengumuman WHERE aktif=1 ORDER BY id DESC LIMIT 5", conn)
    conn.close()

    c1, c2, c3 = st.columns(3)
    c1.metric("Member Terdaftar", jml_member)
    c2.metric("Total Bank Soal", jml_soal)
    c3.metric("Paket Try Out", jml_paket)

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

    st.subheader("📰 Berita & Pengumuman Resmi")
    for _, b in df_berita.iterrows():
        with st.expander(f"[{b['kategori']}] {b['judul']}"):
            st.write(b["isi"])
    st.info(KETENTUAN_SKB)

elif menu == "⚡ Simulasi Kilat CAT SKD":
    render_cat_exam(
        session_prefix="kilat",
        title="Simulasi Kilat CAT SKD (10 Soal • 10 Menit) — Tingkat Basic / Standard",
        target_count=10, duration_minutes=10, tingkat="Basic / Standard", user_id=None,
    )

elif menu == "📝 Daftar Member Baru":
    st.title("📝 Pendaftaran Member Baru")
    pay = get_payment_settings()
    st.info(f"**Kontribusi Pengembangan Sistem:**\n- {pay['PAYMENT_BANK_1']}\n- {pay['PAYMENT_BANK_2']}\n- **Wajib Verifikasi WA:** {pay['PAYMENT_WA']}")
    conn = get_connection()
    df_p = pd.read_sql_query("SELECT kode_paket, nama_paket, harga FROM paket_tryout WHERE aktif=1", conn)
    conn.close()
    pkt_opts = {f"{r['nama_paket']} (Rp {r['harga']:,})": r["kode_paket"] for _, r in df_p.iterrows()}
    with st.form("form_reg"):
        nama = st.text_input("Nama Lengkap")
        email = st.text_input("Email Aktif")
        wa = st.text_input("No. WhatsApp")
        pw = st.text_input("Password", type="password")
        pilih_pkt = st.selectbox("Pilih Paket", list(pkt_opts.keys()))
        if st.form_submit_button("Daftar Sekarang", type="primary"):
            ok, msg = register_member(nama, email, wa, pw, pkt_opts[pilih_pkt])
            st.success(msg) if ok else st.error(msg)

elif menu == "🔑 Login":
    st.title("🔑 Login Member / Admin")
    with st.form("form_login"):
        em = st.text_input("Email")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Masuk", type="primary"):
            user, msg = authenticate_user(em, pw)
            if not user:
                st.error(msg)
            else:
                token, s_msg = register_device_session(user["id"], max_devices=2)
                if not token:
                    st.error(s_msg)
                else:
                    st.session_state["user"] = user
                    st.session_state["session_token"] = token
                    st.rerun()

elif menu == "🎯 Ruang Try Out Member":
    u = st.session_state["user"]
    pkgs = get_user_active_packages(u["id"])
    if not pkgs:
        st.warning("Belum ada paket aktif.")
    else:
        pkt_map = {f"{p['nama_paket']} ({p['tingkat_kesulitan']})": p for p in pkgs}
        p = pkt_map[st.selectbox("Pilih Paket Aktif:", list(pkt_map.keys()))]
        used_q = count_user_completed_tryouts(u["id"], p["kode_paket"])
        st.caption(f"Kuota Sesi Terpakai: **{used_q} / {p['jumlah_tryout']}**")
        render_cat_exam(
            session_prefix=f"member_{p['kode_paket']}",
            title=f"Try Out SKD — {p['nama_paket']} ({p['tingkat_kesulitan']})",
            target_count=int(p["jumlah_soal"]), duration_minutes=int(p["durasi_menit"]),
            tingkat=p["tingkat_kesulitan"], user_id=u["id"], kode_paket=p["kode_paket"],
            quota_exceeded=(used_q >= int(p["jumlah_tryout"])),
        )

elif menu == "🛒 Beli / Upgrade Paket Baru":
    u = st.session_state["user"]
    st.title("🛒 Beli / Tambah Paket Baru")
    pay = get_payment_settings()
    st.info(f"**Kontribusi Pengembangan Sistem:**\n- {pay['PAYMENT_BANK_1']}\n- {pay['PAYMENT_BANK_2']}\n- **Wajib Verifikasi WA:** {pay['PAYMENT_WA']}")
    conn = get_connection()
    df_p = pd.read_sql_query("SELECT kode_paket, nama_paket, harga FROM paket_tryout WHERE aktif=1", conn)
    conn.close()
    pkt_map = {f"{r['nama_paket']} (Rp {r['harga']:,})": (r["kode_paket"], int(r["harga"])) for _, r in df_p.iterrows()}
    sel = st.selectbox("Pilih Paket Tambahan:", list(pkt_map.keys()))
    cat = st.text_input("Catatan Pembayaran (opsional)")
    if st.button("Ajukan Pembelian Paket", type="primary"):
        kp, hrg = pkt_map[sel]
        create_package_order(u["id"], u["nama_lengkap"], u["email"], kp, hrg, cat)
        st.success("Pesanan dikirim! Hubungi WA 0857-6822-9932 untuk verifikasi Admin.")
    st.dataframe(pd.DataFrame(get_user_orders(u["id"])), use_container_width=True)

elif menu == "👤 Edit Profil":
    u = st.session_state["user"]
    st.title("👤 Edit Profil & Ubah Password")
    with st.form("form_edit_prof"):
        nb = st.text_input("Nama Lengkap", value=u["nama_lengkap"])
        wb = st.text_input("No. WhatsApp", value=u.get("no_wa", ""))
        pb = st.text_input("Password Baru (kosongkan jika tidak diubah)", type="password")
        if st.form_submit_button("Simpan Perubahan", type="primary"):
            update_user_profile(u["id"], nb, wb, pb)
            st.success("Profil diperbarui!")

elif menu == "🛡️ Panel Admin & Operator":
    render_admin_panel()
