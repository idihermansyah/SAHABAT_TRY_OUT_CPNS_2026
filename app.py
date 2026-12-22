import urllib.parse
import pandas as pd
import streamlit as st

from config_regulasi import APP_TITLE, APP_SUBTITLE, PAYMENT_CONFIG
from database import (
    init_db,
    get_connection,
    register_member,
    authenticate_user,
    generate_otp_reset,
    verify_otp_reset_password,
    update_user_profile,
    verify_and_change_password,
    get_paket_detail,
    fetch_exam_questions,
)
try:
    from database import get_used_question_ids
except ImportError:
    def get_used_question_ids(user_id, kode_paket: str) -> list:
        """Fallback aman jika database.py versi lama belum memiliki get_used_question_ids."""
        return []
try:
    from database import register_device_session, validate_device_session, remove_device_session
except ImportError:
    def register_device_session(user_id: int, max_devices: int = 2, device_info: str = "Web Browser") -> tuple:
        return True, "local-fallback-token"
    def validate_device_session(user_id: int, session_token: str) -> bool:
        return True
    def remove_device_session(session_token: str):
        pass
try:
    from database import get_payment_verification_info
except ImportError:
    def get_payment_verification_info() -> dict:
        return {
            "wa_display": PAYMENT_CONFIG["wa_display"],
            "wa_number": PAYMENT_CONFIG["wa_number"],
            "header_info": "Daftar Akun Member Premium Sesuai Paket Pilihan dan Gold Sesuai Paket Pilihan Wajib Verifikasi Via WA 0857-6822-9932",
            "rek_bri": "BRI 5733 0102 0163 535 Idi Hermansyah",
            "rek_bsi": "BSI 1171168879 Idi Hermansyah",
        }
from ui_theme import inject_premium_css, render_hero
from cat_engine import render_cat_exam_interface
from admin_panel import render_admin_operator_workspace

st.set_page_config(page_title=APP_TITLE, page_icon="🎯", layout="wide")
init_db()
inject_premium_css()

if "user_info" not in st.session_state:
    st.session_state["user_info"] = None

if "public_auth_view" not in st.session_state:
    st.session_state["public_auth_view"] = None

is_admin_portal = str(st.query_params.get("admin", "")).lower() in ("true", "1", "yes")

# Top Navigation Bar di atas banner (Khusus halaman publik sebelum login)
if st.session_state["user_info"] is None and not is_admin_portal:
    nav_brand, nav_btn1, nav_btn2, nav_btn3 = st.columns([3.5, 1.35, 1.65, 1.45])
    with nav_brand:
        st.markdown(
            f"<div style='font-family: Plus Jakarta Sans, sans-serif; font-weight:800; font-size:1.15rem; color:#0A192F; padding-top:0.35rem;'>🎯 {APP_TITLE}</div>",
            unsafe_allow_html=True,
        )
    with nav_btn1:
        if st.button(
            "🔐 Masuk Akun",
            type="primary" if st.session_state["public_auth_view"] == "login" else "secondary",
            use_container_width=True,
            key="top_nav_login",
        ):
            st.session_state["public_auth_view"] = "login"
            st.rerun()
    with nav_btn2:
        if st.button(
            "📝 Daftar Member Baru",
            type="primary" if st.session_state["public_auth_view"] == "register" else "secondary",
            use_container_width=True,
            key="top_nav_register",
        ):
            st.session_state["public_auth_view"] = "register"
            st.rerun()
    with nav_btn3:
        if st.button(
            "🔑 Lupa Password",
            type="primary" if st.session_state["public_auth_view"] == "forgot" else "secondary",
            use_container_width=True,
            key="top_nav_forgot",
        ):
            st.session_state["public_auth_view"] = "forgot"
            st.rerun()

render_hero(
    f"{APP_TITLE} — Portal Admin" if is_admin_portal else APP_TITLE,
    "Akses Khusus Administrator & Operator Sistem" if is_admin_portal else APP_SUBTITLE,
    badge="PORTAL ADMIN KHUSUS" if is_admin_portal else "MULTI-ROLE UI • TERINTEGRASI DATABASE",
)

# ==============================================================================
# HALAMAN LOGIN KHUSUS ADMIN (?admin=true)
# ==============================================================================
if st.session_state["user_info"] is None and is_admin_portal:
    _, col_adm, _ = st.columns([1.2, 1.8, 1.2])
    with col_adm:
        st.subheader("🛡️ Login Khusus Admin & Operator")
        st.caption("Halaman ini hanya diakses melalui URL khusus admin (`?admin=true`).")
        with st.form("form_login_admin_portal"):
            a_email = st.text_input("Email Admin / Operator", placeholder="idihermansyah677@gmail.com")
            a_pass = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi admin")
            if st.form_submit_button("Masuk ke Panel Admin", type="primary", use_container_width=True):
                user = authenticate_user(a_email, a_pass)
                if user and user.get("role") in ("Admin", "Operator"):
                    ok_dev, dev_res = register_device_session(user["id"], max_devices=2, device_info="Admin Portal")
                    if not ok_dev:
                        st.error(dev_res)
                    else:
                        st.session_state["user_info"] = user
                        st.session_state["session_token"] = dev_res
                        st.success(f"Selamat datang, {user['nama']}!")
                        st.rerun()
                elif user:
                    st.error("Akun ini bukan Admin/Operator. Silakan login melalui halaman utama member.")
                else:
                    st.error("Email atau kata sandi Admin tidak valid.")
        if st.button("⬅️ Kembali ke Halaman Utama", use_container_width=True):
            st.query_params.clear()
            st.rerun()

# ==============================================================================
# HALAMAN DASHBOARD PUBLIK (SEBELUM LOGIN)
# ==============================================================================
elif st.session_state["user_info"] is None:
    # --- STATISTIK & VISUALISASI DATA REAL-TIME (TERINTEGRASI DATABASE) ---
    conn_stat = get_connection()
    jml_selesai_to = conn_stat.execute("SELECT COUNT(*) FROM riwayat_ujian").fetchone()[0]
    jml_member_all = conn_stat.execute("SELECT COUNT(*) FROM users WHERE role NOT IN ('Admin', 'Operator')").fetchone()[0]
    jml_member_ver = conn_stat.execute("SELECT COUNT(*) FROM users WHERE role NOT IN ('Admin', 'Operator') AND status = 'Terverifikasi'").fetchone()[0]
    jml_soal_all = conn_stat.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
    df_soal_kat = pd.read_sql_query("SELECT kategori, COUNT(*) AS jumlah FROM bank_soal GROUP BY kategori", conn_stat)
    df_mbr_role = pd.read_sql_query(
        "SELECT role, status, COUNT(*) AS jumlah FROM users WHERE role NOT IN ('Admin', 'Operator') GROUP BY role, status",
        conn_stat,
    )
    df_to_kat = pd.read_sql_query(
        "SELECT kode_paket AS Paket, COUNT(*) AS Selesai FROM riwayat_ujian GROUP BY kode_paket",
        conn_stat,
    )
    conn_stat.close()

    st.markdown("### 📊 Statistik Live Platform Sahabat Try Out CPNS 2026")
    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.metric("🏁 Total Selesai Try Out", f"{jml_selesai_to:,}")
    sc2.metric("👥 Jumlah Member Terdaftar", f"{jml_member_all:,}")
    sc3.metric("✅ Member Terverifikasi", f"{jml_member_ver:,}")
    sc4.metric("📚 Total Bank Soal", f"{jml_soal_all:,}")

    with st.expander("📈 Visualisasi & Detail Data (Selesai Try Out • Member • Bank Soal)", expanded=False):
        vc1, vc2, vc3 = st.columns(3)
        with vc1:
            st.caption("🏁 Distribusi Selesai Try Out per Paket")
            if not df_to_kat.empty:
                st.bar_chart(df_to_kat.set_index("Paket")[["Selesai"]], color="#4F46E5")
            else:
                st.info("Belum ada riwayat Try Out selesai.")
        with vc2:
            st.caption("👥 Detail Member berdasarkan Role & Status")
            if not df_mbr_role.empty:
                st.dataframe(df_mbr_role, use_container_width=True, hide_index=True)
            else:
                st.info("Belum ada member terdaftar.")
        with vc3:
            st.caption("📚 Distribusi Jumlah Soal per Kategori")
            if not df_soal_kat.empty:
                st.bar_chart(df_soal_kat.set_index("kategori")[["jumlah"]], color="#0D9488")
            else:
                st.info("Belum ada soal pada bank soal.")

    active_view = st.session_state.get("public_auth_view")
    if active_view in ("login", "register", "forgot"):
        _, col_center, _ = st.columns([1, 2.2, 1])
        with col_center:
            if st.button("✖️ Tutup Form", key="btn_close_auth_panel"):
                st.session_state["public_auth_view"] = None
                st.rerun()

            if active_view == "login":
                st.subheader("🔐 Masuk Akun")
                with st.form("form_login"):
                    l_email = st.text_input("Email", placeholder="nama@email.com")
                    l_pass = st.text_input("Kata Sandi", type="password", placeholder="Masukkan kata sandi")
                    if st.form_submit_button("Masuk ke Dashboard", type="primary", use_container_width=True):
                        user = authenticate_user(l_email, l_pass)
                        if user:
                            if user.get("role") not in ("Admin", "Operator") and user.get("status") != "Terverifikasi":
                                pay_db_login = get_payment_verification_info()
                                try:
                                    from database import get_active_payment_channels
                                    ch_login = get_active_payment_channels()
                                except ImportError:
                                    ch_login = []
                                if ch_login:
                                    rek_login = " • ".join([f"**{ch['label_saluran']} {ch['nomor_rekening']} {ch['atas_nama']}**" for ch in ch_login])
                                else:
                                    rek_login = f"**{pay_db_login['rek_bri']}** • **{pay_db_login['rek_bsi']}**"
                                st.warning(
                                    f"⏳ Akun Anda (**{user['nama']}**) saat ini masih berstatus **{user.get('status')}**.\n\n"
                                    f"📌 **{pay_db_login['header_info']}**\n\n"
                                    f"💳 **Kontribusi Pengembangan Sistem Via:**\n\n"
                                    f"- {rek_login}\n\n"
                                    f"📲 **Wajib Verifikasi Via WhatsApp:** `{pay_db_login['wa_display']}`"
                                )
                                pesan_wa = urllib.parse.quote(
                                    f"Halo Admin Sahabat Try Out CPNS, mohon verifikasi aktivasi akun Member saya:\n"
                                    f"Nama: {user['nama']}\nEmail: {user['email']}\nPaket: {user.get('kode_paket_terpilih', '-')}"
                                )
                                st.link_button(
                                    f"📲 Hubungi Admin Via WhatsApp ({pay_db_login['wa_display']})",
                                    f"https://wa.me/{pay_db_login['wa_number']}?text={pesan_wa}",
                                    type="primary",
                                    use_container_width=True,
                                )
                            else:
                                ok_dev, dev_res = register_device_session(user["id"], max_devices=2, device_info="Member Browser")
                                if not ok_dev:
                                    st.error(dev_res)
                                else:
                                    st.session_state["user_info"] = user
                                    st.session_state["session_token"] = dev_res
                                    st.success(f"Selamat datang, {user['nama']}!")
                                    st.rerun()
                        else:
                            st.error("Email atau kata sandi tidak ditemukan di database.")

            elif active_view == "register":
                st.subheader("📝 Daftar Member Baru")
                pay_db = get_payment_verification_info()
                try:
                    from database import get_active_payment_channels
                    channels = get_active_payment_channels()
                except ImportError:
                    channels = []
                if channels:
                    rek_lines = " • ".join([f"**{ch['label_saluran']} {ch['nomor_rekening']} {ch['atas_nama']}**" for ch in channels])
                else:
                    rek_lines = f"**{pay_db['rek_bri']}** • **{pay_db['rek_bsi']}**"
                st.info(
                    f"📌 **{pay_db['header_info']}**\n\n"
                    f"💳 **Kontribusi Pengembangan Sistem Via:**\n\n"
                    f"- {rek_lines}\n\n"
                    f"📲 **Wajib Verifikasi Via WhatsApp:** `{pay_db['wa_display']}`"
                )
                conn = get_connection()
                df_pkt_opt = pd.read_sql_query("SELECT kode_paket, nama_paket, harga FROM paket_tryout", conn)
                conn.close()
                opsi_pkt = [
                    f"{r['kode_paket']} — {r['nama_paket']} (Rp {int(r['harga']):,})"
                    for _, r in df_pkt_opt.iterrows()
                ] or ["PKT-SKD-110 — SKD 110 Butir Premium (Intermediate) (Rp 49,000)"]
                with st.form("form_register"):
                    r_nama = st.text_input("Nama Lengkap")
                    r_email = st.text_input("Email Aktif")
                    r_pass = st.text_input("Kata Sandi", type="password")
                    r_pkt = st.selectbox("Pilih Paket Try Out", opsi_pkt)
                    if st.form_submit_button("Daftar & Simpan ke Database", type="primary", use_container_width=True):
                        kode_pilih = r_pkt.split(" — ")[0]
                        ok, msg = register_member(r_nama, r_email, r_pass, kode_pilih)
                        if ok:
                            st.success(msg)
                            pesan_wa = urllib.parse.quote(
                                f"Halo Admin Sahabat Try Out CPNS, saya ingin verifikasi akun Member:\n"
                                f"Nama: {r_nama}\nEmail: {r_email}\nPaket: {r_pkt}"
                            )
                            wa_url = f"https://wa.me/{pay_db['wa_number']}?text={pesan_wa}"
                            st.link_button(
                                f"📲 Verifikasi Sekarang Via WhatsApp ({pay_db['wa_display']})",
                                wa_url,
                                type="primary",
                                use_container_width=True,
                            )
                        else:
                            st.error(msg)

            elif active_view == "forgot":
                st.subheader("🔑 Lupa Password")
                st.write("Masukkan email terdaftar untuk membuat kode OTP reset kata sandi.")
                with st.form("form_request_otp"):
                    fp_email = st.text_input("Email Terdaftar", placeholder="nama@email.com")
                    if st.form_submit_button("📩 Kirim Kode OTP", use_container_width=True):
                        if fp_email.strip():
                            otp_gen = generate_otp_reset(fp_email)
                            st.info(f"Kode OTP simulasi Anda (tersimpan di DB): **{otp_gen}**")
                with st.form("form_verify_otp"):
                    v_email = st.text_input("Konfirmasi Email", placeholder="nama@email.com")
                    v_otp = st.text_input("Kode OTP (6 Digit)")
                    v_pass = st.text_input("Kata Sandi Baru", type="password")
                    if st.form_submit_button("🔄 Reset Kata Sandi", type="primary", use_container_width=True):
                        if verify_otp_reset_password(v_email, v_otp, v_pass):
                            st.success("Kata sandi berhasil diperbarui di database! Silakan login kembali.")
                        else:
                            st.error("Email atau kode OTP tidak cocok.")

    st.markdown("---")
    dash_tab_paket, dash_tab_berita, dash_tab_pengumuman, dash_tab_kilat = st.tabs([
        "📦 Informasi Paket Try Out",
        "📰 Berita Terbaru",
        "📢 Pengumuman Resmi",
        "⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
    ])

    with dash_tab_paket:
        st.subheader("📦 Pilihan Paket Try Out Resmi (Tersinkronisasi Database)")
        conn = get_connection()
        df_pkt_pub = pd.read_sql_query(
            "SELECT kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga FROM paket_tryout",
            conn,
        )
        conn.close()
        if df_pkt_pub.empty:
            st.info("Belum ada paket aktif di database.")
        else:
            cols_pkt = st.columns(min(3, len(df_pkt_pub)))
            for idx, r in df_pkt_pub.iterrows():
                with cols_pkt[idx % len(cols_pkt)]:
                    st.markdown(
                        f"""
                        <div style="border:1px solid #E2E8F0; border-top:4px solid #4F46E5; border-radius:12px; padding:1rem; margin-bottom:0.8rem; background:#FFFFFF;">
                            <div style="font-weight:800; color:#0A192F; font-size:1.05rem;">{r['nama_paket']}</div>
                            <div style="color:#4F46E5; font-size:0.85rem; margin:0.2rem 0;">Kode: {r['kode_paket']} • {r.get('paket_skd', 'SKD 110 Butir')}</div>
                            <div style="color:#334155; font-size:0.9rem;">📚 {r['jumlah_tryout']}x Try Out • 📝 {r['jumlah_soal']} Butir • ⏱️ {r['durasi_menit']} Menit</div>
                            <div style="color:#F59E0B; font-size:0.82rem; font-weight:700; margin-top:0.25rem;">🎯 Tingkat: {r.get('tingkat_kesulitan', 'Intermediate')}</div>
                            <div style="font-weight:700; color:#0D9488; margin-top:0.5rem;">Rp {int(r['harga']):,}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

    with dash_tab_berita:
        st.subheader("📰 Berita & Informasi CPNS 2026")
        conn = get_connection()
        df_brt = pd.read_sql_query("SELECT judul, kategori, isi FROM berita_pengumuman WHERE LOWER(kategori)='berita' ORDER BY id DESC", conn)
        conn.close()
        if df_brt.empty:
            st.info("Belum ada berita terbaru di database.")
        else:
            for _, r in df_brt.iterrows():
                with st.expander(f"📰 {r['judul']}", expanded=True):
                    st.write(r["isi"])

    with dash_tab_pengumuman:
        st.subheader("📢 Pengumuman Resmi Sistem")
        conn = get_connection()
        df_pgm = pd.read_sql_query("SELECT judul, kategori, isi FROM berita_pengumuman WHERE LOWER(kategori)!='berita' ORDER BY id DESC", conn)
        conn.close()
        if df_pgm.empty:
            st.info("Belum ada pengumuman aktif di database.")
        else:
            for _, r in df_pgm.iterrows():
                st.warning(f"**{r['judul']}**\n\n{r['isi']}")

    with dash_tab_kilat:
        q_key_pub = "kilat_publik_active_questions"
        if q_key_pub not in st.session_state:
            st.session_state[q_key_pub] = fetch_exam_questions(
                target_count=10,
                exclude_ids=st.session_state.get("kilat_publik_used_ids", []),
                tingkat="Basic / Standard",
            )
        render_cat_exam_interface(
            "Simulasi Kilat CAT SKD (10 Soal • 10 Menit) — Tingkat Basic / Standard",
            st.session_state[q_key_pub],
            duration_minutes=10,
            session_prefix="kilat_publik",
        )

# ==============================================================================
# RUANG KERJA SETELAH LOGIN (MULTI-ROLE)
# ==============================================================================
else:
    user = st.session_state["user_info"]
    if not validate_device_session(user.get("id"), st.session_state.get("session_token", "")):
        st.session_state["user_info"] = None
        st.session_state.pop("session_token", None)
        st.warning("Sesi perangkat Anda telah berakhir. Silakan login kembali.")
        st.rerun()
    st.sidebar.markdown(f"### 👤 {user.get('nama')}")
    st.sidebar.caption(f"Role: **{user.get('role')}** | Status: **{user.get('status')}**")

    nav_items = [
        "⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
        "🎯 Ruang Try Out Member — SKD 110 Butir",
        "🛒 Beli / Upgrade Paket Baru",
        "👤 Edit Profil & Ubah Password",
    ]
    if user.get("role") in ("Admin", "Operator"):
        if is_admin_portal:
            nav_items.insert(0, "🛡️ Panel Admin & Operator")
        else:
            nav_items.append("🛡️ Panel Admin & Operator")

    menu = st.sidebar.radio("Navigasi Utama", nav_items)
    if st.sidebar.button("🚪 Keluar / Ganti Akun", use_container_width=True):
        remove_device_session(st.session_state.get("session_token", ""))
        st.session_state["user_info"] = None
        st.session_state.pop("session_token", None)
        st.rerun()

    if menu == "⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)":
        q_key_mem = "kilat_member_active_questions"
        if q_key_mem not in st.session_state:
            st.session_state[q_key_mem] = fetch_exam_questions(
                target_count=10,
                exclude_ids=st.session_state.get("kilat_member_used_ids", []),
                tingkat="Basic / Standard",
            )
        render_cat_exam_interface(
            "Simulasi Kilat CAT SKD (10 Soal • 10 Menit) — Tingkat Basic / Standard",
            st.session_state[q_key_mem],
            duration_minutes=10,
            session_prefix="kilat_member",
        )

    elif menu == "🎯 Ruang Try Out Member — SKD 110 Butir":
        default_kode_pkt = user.get("kode_paket_terpilih", "PKT-SKD-110")
        try:
            from database import get_user_active_packages
            daftar_paket_aktif = get_user_active_packages(user.get("id"), default_kode_pkt)
        except Exception:
            daftar_paket_aktif = [default_kode_pkt]

        if len(daftar_paket_aktif) > 1:
            opsi_aktif = {
                kp: f"{kp} — {get_paket_detail(kp)['nama_paket']} ({get_paket_detail(kp)['tingkat_kesulitan']})"
                for kp in daftar_paket_aktif
            }
            kode_pkt = st.selectbox(
                "📚 Pilih Paket Aktif yang Ingin Dikerjakan:",
                options=daftar_paket_aktif,
                format_func=lambda k: opsi_aktif.get(k, k),
                key="member_selected_active_paket",
            )
        else:
            kode_pkt = daftar_paket_aktif[0] if daftar_paket_aktif else default_kode_pkt

        detail_pkt = get_paket_detail(kode_pkt)
        tingkat_member = detail_pkt.get("tingkat_kesulitan") or (
            "HOTS & FR" if "GOLD" in kode_pkt.upper() or "GOLD" in str(user.get("role", "")).upper() else "Intermediate"
        )
        try:
            from database import count_user_completed_tryouts
            kuota_selesai = count_user_completed_tryouts(user.get("id"), kode_pkt)
        except Exception:
            kuota_selesai = 0
        kuota_maks = int(detail_pkt.get("jumlah_tryout", 1))
        sisa_kuota = max(0, kuota_maks - kuota_selesai)

        st.info(
            f"📦 Paket Aktif Anda: **{detail_pkt['nama_paket']}** (`{detail_pkt['kode_paket']}` • **{detail_pkt.get('paket_skd', 'Ruang Try Out Member — SKD 110 Butir')}**) — "
            f"Tingkat Soal: **{tingkat_member}** | Kuota Try Out: **{kuota_selesai}/{kuota_maks} selesai (Sisa: {sisa_kuota}x)** | "
            f"**{detail_pkt['jumlah_soal']} Butir** | **{detail_pkt['durasi_menit']} Menit**"
        )
        q_key_pkt = f"{kode_pkt}_active_questions"
        done_key_pkt = f"{kode_pkt}_done"
        if kuota_selesai >= kuota_maks and not st.session_state.get(done_key_pkt):
            st.error(
                f"🔒 **Ruang Try Out Terkunci!** Kuota Try Out paket **{detail_pkt['nama_paket']}** Anda sudah terpenuhi "
                f"(**{kuota_selesai}/{kuota_maks}**). Silakan hubungi Admin untuk perpanjangan atau upgrade paket."
            )
            pay_db_lock = get_payment_verification_info()
            pesan_wa_lock = urllib.parse.quote(
                f"Halo Admin Sahabat Try Out CPNS, kuota Try Out saya sudah habis ({kuota_selesai}/{kuota_maks}). Mohon info perpanjangan/upgrade paket:\n"
                f"Nama: {user.get('nama')}\nEmail: {user.get('email')}\nPaket: {kode_pkt}"
            )
            st.link_button(
                f"📲 Hubungi Admin Via WhatsApp ({pay_db_lock['wa_display']})",
                f"https://wa.me/{pay_db_lock['wa_number']}?text={pesan_wa_lock}",
                type="primary",
                use_container_width=True,
            )
        else:
            if q_key_pkt not in st.session_state:
                db_used_ids = get_used_question_ids(user.get("id"), kode_pkt)
                sess_used_ids = st.session_state.get(f"{kode_pkt}_used_ids", [])
                combined_exclude = list(set(db_used_ids).union(set(sess_used_ids)))
                st.session_state[q_key_pkt] = fetch_exam_questions(
                    target_count=int(detail_pkt["jumlah_soal"]),
                    exclude_ids=combined_exclude,
                    tingkat=tingkat_member,
                )
            render_cat_exam_interface(
                f"Ruang Try Out Member — {detail_pkt['nama_paket']} ({tingkat_member})",
                st.session_state[q_key_pkt],
                duration_minutes=int(detail_pkt["durasi_menit"]),
                session_prefix=kode_pkt,
            )
        with st.expander("📊 Riwayat Skor Ujian Saya (Tersimpan di Database)"):
            conn = get_connection()
            df_riw = pd.read_sql_query(
                "SELECT kode_paket, skor_total, waktu_selesai FROM riwayat_ujian WHERE user_id = ? ORDER BY id DESC",
                conn,
                params=(user.get("id"),),
            )
            conn.close()
            if df_riw.empty:
                st.caption("Belum ada riwayat ujian tersimpan untuk akun ini.")
            else:
                st.dataframe(df_riw, use_container_width=True, hide_index=True)

    elif menu == "🛒 Beli / Upgrade Paket Baru":
        st.subheader("🛒 Pembelian / Upgrade Paket Try Out Baru")
        pay_db = get_payment_verification_info()
        try:
            from database import get_active_payment_channels, create_package_order, get_user_orders
            channels = get_active_payment_channels()
        except ImportError:
            channels = []
            def create_package_order(uid, kp, np, h): return False, "Modul database perlu diperbarui."
            def get_user_orders(uid): return []
        if channels:
            rek_lines = " • ".join([f"**{ch['label_saluran']} {ch['nomor_rekening']} {ch['atas_nama']}**" for ch in channels])
        else:
            rek_lines = f"**{pay_db['rek_bri']}** • **{pay_db['rek_bsi']}**"

        st.info(
            f"📌 **Paket baru akan aktif otomatis setelah Anda melakukan pembayaran dan diverifikasi oleh Admin.**\n\n"
            f"💳 **Kontribusi Pengembangan Sistem Via:**\n\n- {rek_lines}\n\n"
            f"📲 **Wajib Verifikasi Via WhatsApp:** `{pay_db['wa_display']}`"
        )

        conn_p = get_connection()
        df_pkt_beli = pd.read_sql_query(
            "SELECT kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga FROM paket_tryout ORDER BY harga ASC",
            conn_p,
        )
        conn_p.close()

        if df_pkt_beli.empty:
            st.warning("Belum ada paket tersedia saat ini.")
        else:
            opsi_beli = [
                f"{r['kode_paket']} — {r['nama_paket']} ({r['jumlah_tryout']}x TO • {r['tingkat_kesulitan']}) — Rp {int(r['harga']):,}"
                for _, r in df_pkt_beli.iterrows()
            ]
            with st.form("form_beli_paket_member"):
                pilih_beli = st.selectbox("Pilih Paket Try Out Baru", opsi_beli)
                if st.form_submit_button("🛒 Ajukan Pembelian Paket Baru", type="primary", use_container_width=True):
                    kode_sel = pilih_beli.split(" — ")[0]
                    row_sel = df_pkt_beli[df_pkt_beli["kode_paket"] == kode_sel].iloc[0]
                    ok_ord, msg_ord = create_package_order(
                        user.get("id"),
                        str(row_sel["kode_paket"]),
                        str(row_sel["nama_paket"]),
                        int(row_sel["harga"]),
                    )
                    if ok_ord:
                        st.success(msg_ord)
                        pesan_wa_ord = urllib.parse.quote(
                            f"Halo Admin Sahabat Try Out CPNS, saya mengajukan pembelian/upgrade paket baru:\n"
                            f"Nama: {user.get('nama')}\nEmail: {user.get('email')}\n"
                            f"Paket: {row_sel['nama_paket']} ({row_sel['kode_paket']})\nHarga: Rp {int(row_sel['harga']):,}"
                        )
                        st.link_button(
                            f"📲 Konfirmasi Pembayaran Via WhatsApp ({pay_db['wa_display']})",
                            f"https://wa.me/{pay_db['wa_number']}?text={pesan_wa_ord}",
                            type="primary",
                            use_container_width=True,
                        )
                    else:
                        st.error(msg_ord)

        st.markdown("##### 📋 Riwayat Pembelian Paket Saya")
        orders = get_user_orders(user.get("id"))
        if not orders:
            st.caption("Belum ada riwayat pembelian paket baru.")
        else:
            st.dataframe(pd.DataFrame(orders), use_container_width=True, hide_index=True)

    elif menu == "👤 Edit Profil & Ubah Password":
        st.subheader("👤 Edit Profil & Ubah Password")
        tab_prof, tab_pwd = st.tabs(["📝 Edit Profil", "🔐 Ubah Password"])
        with tab_prof:
            with st.form("form_edit_profil"):
                ep_nama = st.text_input("Nama Lengkap", value=user.get("nama", ""))
                st.text_input("Email (ID Login)", value=user.get("email", ""), disabled=True)
                st.text_input("Role / Hak Akses", value=user.get("role", ""), disabled=True)
                if st.form_submit_button("💾 Simpan Perubahan Profil", type="primary"):
                    update_user_profile(user.get("email", ""), ep_nama, "")
                    st.session_state["user_info"]["nama"] = ep_nama.strip() or user.get("nama")
                    st.success("Profil berhasil diperbarui dan tersimpan permanen di database!")
                    st.rerun()
        with tab_pwd:
            with st.form("form_ubah_password"):
                old_p = st.text_input("Kata Sandi Lama", type="password")
                new_p = st.text_input("Kata Sandi Baru", type="password")
                conf_p = st.text_input("Konfirmasi Kata Sandi Baru", type="password")
                if st.form_submit_button("🔄 Ubah Password Permanen", type="primary"):
                    if not new_p.strip():
                        st.error("Kata sandi baru tidak boleh kosong.")
                    elif new_p != conf_p:
                        st.error("Konfirmasi kata sandi baru tidak cocok.")
                    else:
                        ok, msg = verify_and_change_password(user.get("email", ""), old_p, new_p)
                        if ok:
                            st.success(msg)
                        else:
                            st.error(msg)

    elif menu == "🛡️ Panel Admin & Operator":
        render_admin_operator_workspace(user)
