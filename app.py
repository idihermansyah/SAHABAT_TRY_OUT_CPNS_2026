# ==============================================================================
# SAHABAT TRY OUT CPNS 2026 — APLIKASI UTAMA MULTI-ROLE UI (8 MENU NAVIGASI)
# ==============================================================================
import pandas as pd
import streamlit as st
from database import (
    init_db,
    authenticate_user,
    register_new_member,
    request_password_reset_email,
    verify_and_reset_password,
    get_master_items,
    get_packages_df,
    get_news_df,
    get_connection,
)
from config_regulasi import REGULASI_INFO, SKD_SPEC, SKB_SPEC, DIFFICULTY_LEVELS
from ui_styles import inject_custom_css
from ui_admin_panel import render_admin_operator_panel
from ui_cat_bkn import render_cat_bkn_interface

st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 — Sistem CAT BKN",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Pastikan database & akun admin awal (idihermansyah677@gmail.com / Ped2nncdba*) aktif otomatis
init_db()
inject_custom_css()

NAV_ITEMS = [
    "1. UI Dashboard & Portal Umum",
    "2. UI Login & Registrasi Member",
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
    "7. UI Member Operator & Admin",
    "8. Simulasi CAT Sistem BKN (Acak Random)",
]

if "active_nav" not in st.session_state:
    st.session_state.active_nav = NAV_ITEMS[0]
if "logged_user" not in st.session_state:
    st.session_state.logged_user = None
if "reset_email_target" not in st.session_state:
    st.session_state.reset_email_target = ""


def launch_try_out(judul: str, jenis_ujian: str, total_soal: int, durasi_menit: int, difficulty: str):
    st.session_state.preset_cat_config = {
        "judul": judul,
        "jenis_ujian": jenis_ujian,
        "total_soal": total_soal,
        "durasi_menit": durasi_menit,
        "difficulty": difficulty,
    }
    st.session_state.cat_active = False
    st.session_state.cat_result = None
    st.session_state.cat_questions = []
    st.session_state.active_nav = "8. Simulasi CAT Sistem BKN (Acak Random)"
    st.rerun()


# ==============================================================================
# SIDEBAR NAVIGASI MULTI-ROLE UI (8 MENU UTAMA)
# ==============================================================================
with st.sidebar:
    st.markdown(
        """
        <div style="background:#0A192F;color:#FFFFFF;padding:16px;border-radius:14px;border-bottom:3px solid #F59E0B;margin-bottom:12px;">
            <div style="font-size:11px;color:#FBBF24;font-weight:700;letter-spacing:0.06em;">PLATFORM CAT BKN 2026</div>
            <div style="font-size:18px;font-weight:800;margin-top:2px;">Sahabat Try Out CPNS</div>
            <div style="font-size:11px;color:#94A3B8;margin-top:4px;">KepmenPANRB No. 674 Tahun 2026</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.logged_user:
        u = st.session_state.logged_user
        st.success(f"👤 **{u['nama_lengkap']}**\n\nRole: `{u['role']}`")
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            st.session_state.logged_user = None
            st.session_state.active_nav = NAV_ITEMS[0]
            st.rerun()

    selected_nav = st.radio(
        "Navigasi Multi-Role UI:",
        options=NAV_ITEMS,
        index=NAV_ITEMS.index(st.session_state.active_nav),
    )
    if selected_nav != st.session_state.active_nav:
        st.session_state.active_nav = selected_nav
        st.rerun()

    st.divider()
    st.caption(
        f"📞 Bantuan & Verifikasi Admin:\n\n"
        f"Email: `{REGULASI_INFO['admin_email']}`\n\n"
        f"WA: `{REGULASI_INFO['admin_wa']}`"
    )


# ==============================================================================
# 1. UI DASHBOARD & PORTAL UMUM
# ==============================================================================
if st.session_state.active_nav == "1. UI Dashboard & Portal Umum":
    st.markdown(
        """
        <div class="hero-navy-card">
            <span class="badge-gold">SESUAI KEPUTUSAN MENTERI PANRB NOMOR 674 TAHUN 2026</span>
            <h1 style="margin:0;color:#FFFFFF;font-size:30px;">Sahabat Try Out CPNS — Simulasi CAT Berstandar BKN</h1>
            <p style="margin:10px 0 0 0;color:#CBD5E1;font-size:15px;max-width:840px;">
                Latihan terstruktur 110 Soal SKD (termasuk kisi-kisi terbaru <strong>TWK Bahasa Indonesia</strong> &
                <strong>TIU Penalaran Induktif</strong>) serta 100/80 Soal SKB dengan pengacakan soal otomatis
                dan analisis diagnostik mendalam pasca-ujian.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, cta3 = st.columns([1.4, 1, 1])
    if cta1.button("🚀 Coba Gratis: 1 Try Out 10 Soal SKD (10 Menit)", type="primary", use_container_width=True):
        launch_try_out(
            "Dashboard Utama: 1 Try Out 10 Soal SKD (10 Menit)",
            "SKD",
            10,
            10,
            "SEMUA",
        )
    if cta2.button("🔐 Login / Daftar Member", use_container_width=True):
        st.session_state.active_nav = "2. UI Login & Registrasi Member"
        st.rerun()
    if cta3.button("👑 Lihat Paket Gold SKD & SKB", use_container_width=True):
        st.session_state.active_nav = "6. UI Member Gold (SKD & SKB)"
        st.rerun()

    st.subheader("📋 Ringkasan Ketentuan Seleksi CPNS TA 2026 (KepmenPANRB No. 674 Tahun 2026)")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            """
            <div class="metric-card">
                <span style="color:#0D9488;font-weight:800;font-size:12px;">TWK • 30 SOAL (MAKS 150)</span>
                <h4 style="margin:6px 0;">Tes Wawasan Kebangsaan</h4>
                <p style="font-size:13px;color:#475569;margin:0;">
                    Nasionalisme, Integritas, Bela Negara, Empat Konsensus Kebangsaan, dan <strong>Bahasa Indonesia</strong>.
                    (Benar +5, Salah/Kosong 0).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            """
            <div class="metric-card">
                <span style="color:#4F46E5;font-weight:800;font-size:12px;">TIU • 35 SOAL (MAKS 175)</span>
                <h4 style="margin:6px 0;">Tes Intelegensia Umum</h4>
                <p style="font-size:13px;color:#475569;margin:0;">
                    Verbal (Silogisme, <strong>Penalaran Induktif</strong>, Analitis), Numerik, & Figural.
                    (Benar +5, Salah/Kosong 0).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            """
            <div class="metric-card">
                <span style="color:#F59E0B;font-weight:800;font-size:12px;">TKP • 45 SOAL (MAKS 225)</span>
                <h4 style="margin:6px 0;">Tes Karakteristik Pribadi</h4>
                <p style="font-size:13px;color:#475569;margin:0;">
                    Pelayanan Publik, Jejaring Kerja, Sosial Budaya, TIK, Profesionalisme, & Anti Radikalisme. (Skala 1–5).
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.subheader("🎯 Klasifikasi Tingkat Kesulitan Bank Soal")
    d_cols = st.columns(3)
    for idx, (lvl_name, lvl_info) in enumerate(DIFFICULTY_LEVELS.items()):
        with d_cols[idx]:
            st.markdown(
                f"""
                <div class="metric-card" style="border-top:4px solid {lvl_info['warna']};">
                    <strong style="color:{lvl_info['warna']};font-size:13px;">{lvl_name}</strong>
                    <p style="font-size:13px;color:#334155;margin:8px 0 0 0;">{lvl_info['deskripsi']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.subheader("📰 Berita & Pengumuman Resmi Terbaru")
    df_news = get_news_df()
    for _, row in df_news.iterrows():
        with st.expander(f"📌 [{row['tipe']}] {row['judul']} — ({row['created_at']})", expanded=True):
            st.write(row["konten"])


# ==============================================================================
# 2. UI LOGIN & REGISTRASI MEMBER (TANPA NIK, TANPA TPK + LUPA PASSWORD EMAIL)
# ==============================================================================
elif st.session_state.active_nav == "2. UI Login & Registrasi Member":
    st.markdown(
        """
        <div class="hero-navy-card">
            <span class="badge-gold">PORTAL AKSES PESERTA & ADMINISTRATOR</span>
            <h2 style="margin:0;color:#FFFFFF;">Masuk, Registrasi Member Baru, atau Pemulihan Kata Sandi</h2>
            <p style="margin:6px 0 0 0;color:#CBD5E1;font-size:14px;">
                Registrasi dirancang ringkas tanpa input NIK maupun Nilai TPK demi kenyamanan dan privasi peserta.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_login, tab_reg, tab_forgot = st.tabs([
        "🔑 Masuk (Login)",
        "📝 Registrasi Member Baru",
        "📧 Lupa Password (Kirim ke Email)",
    ])

    with tab_login:
        with st.form("form_login_portal"):
            login_email = st.text_input("Alamat Email Terdaftar*:", placeholder="Contoh: peserta@gmail.com")
            login_pass = st.text_input("Kata Sandi*:", type="password")
            if st.form_submit_button("Masuk ke Sistem", type="primary", use_container_width=True):
                ok, msg, user_data = authenticate_user(login_email, login_pass)
                if ok and user_data:
                    st.session_state.logged_user = user_data
                    role_nav_map = {
                        "admin": "7. UI Member Operator & Admin",
                        "operator": "7. UI Member Operator & Admin",
                        "member_gold": "6. UI Member Gold (SKD & SKB)",
                        "member_premium_skd": "4. UI Member Premium SKD",
                        "member_premium_skb": "5. UI Member Premium SKB",
                        "member_gratis": "3. UI Member Gratis",
                    }
                    st.session_state.active_nav = role_nav_map.get(user_data["role"], "3. UI Member Gratis")
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

    with tab_reg:
        paket_items = get_master_items("PAKET_KEANGGOTAAN")
        paket_opts = [p["label_item"] for p in paket_items] or [
            "Member Gratis (110 Soal • 100 Menit • Basic)",
            "Member Premium SKD (5 Try Out • 110 Soal • Intermediate)",
            "Member Premium SKB (5 Try Out • 100 Soal • Intermediate)",
            "Member Gold (10 SKD + 5 SKB • HOTS & FR)",
        ]
        waktu_items = get_master_items("MODE_WAKTU_CAT")
        waktu_opts = [w["label_item"] for w in waktu_items] or ["Reguler (100 Menit SKD / 90 Menit SKB)"]
        formasi_items = get_master_items("JENIS_FORMASI")
        formasi_opts = [f["label_item"] for f in formasi_items] or ["Formasi Umum (PG: TWK 65, TIU 80, TKP 166)"]

        st.info(
            "💳 **Informasi Pembayaran & Verifikasi Paket Berbayar (Premium SKD, Premium SKB, Gold):**

"
            "- Status awal pendaftar paket berbayar: **Menunggu Verifikasi Admin** (`idihermansyah677@gmail.com` / WA `085290324023`).
"
            "- Pembayaran melalui **Rek. BRI: `5733 0102 0163 535` An. Idi Hermansyah** atau **Rek. BSI: `1171168879` An. Idi Hermansyah**."
        )

        with st.form("form_registrasi_member"):
            r1, r2 = st.columns(2)
            reg_nama = r1.text_input("Nama Lengkap & Gelar*:", placeholder="Contoh: Rizky Pratama, S.Kom.")
            reg_email = r2.text_input("Alamat Email Aktif*:", placeholder="Contoh: rizky.cpns@gmail.com")

            r3, r4 = st.columns(2)
            reg_wa = r3.text_input("Nomor WhatsApp Aktif*:", placeholder="08xxxxxxxxxx")
            reg_pass = r4.text_input("Buat Kata Sandi (Min. 6 Karakter)*:", type="password")

            reg_paket = st.selectbox("Pilih Paket Keanggotaan*:", paket_opts)
            r5, r6 = st.columns(2)
            reg_waktu = r5.selectbox("Mode Waktu CAT (Diktum F.2 & G.3)*:", waktu_opts)
            reg_formasi = r6.selectbox("Jenis Penetapan Formasi*:", formasi_opts)

            if st.form_submit_button("✅ Daftar Sekarang", type="primary", use_container_width=True):
                ok_reg, msg_reg = register_new_member(
                    reg_nama, reg_email, reg_wa, reg_pass, reg_paket, reg_waktu, reg_formasi
                )
                if ok_reg:
                    st.success(f"✅ {msg_reg}")
                else:
                    st.error(f"❌ {msg_reg}")

    with tab_forgot:
        st.subheader("📧 Pemulihan Kata Sandi Melalui Email Terdaftar")
        st.info("Sistem akan mengirimkan **Kode Verifikasi OTP (6 Digit)** yang berlaku selama 15 menit ke alamat email akun Anda.")

        with st.form("form_request_otp_email"):
            fp_email = st.text_input("Masukkan Alamat Email Terdaftar*:", placeholder="Contoh: nama.anda@gmail.com")
            if st.form_submit_button("📨 Kirim Kode Reset ke Email User", type="primary", use_container_width=True):
                ok_otp, msg_otp, fallback_code = request_password_reset_email(fp_email)
                if ok_otp:
                    st.session_state.reset_email_target = fp_email.strip().lower()
                    st.success(f"✅ {msg_otp}")
                    if fallback_code:
                        st.info(f"🔑 **Kode Verifikasi OTP Anda:** `{fallback_code}` (Masukkan kode ini pada langkah konfirmasi di bawah).")
                else:
                    st.error(f"❌ {msg_otp}")

        st.divider()
        st.markdown("#### 🔒 Langkah 2: Konfirmasi Kode OTP & Buat Kata Sandi Baru")
        with st.form("form_confirm_reset_password"):
            c_email = st.text_input("Email Akun*:", value=st.session_state.reset_email_target)
            c_otp = st.text_input("Kode Verifikasi OTP (6 Digit)*:", placeholder="Contoh: 482910")
            c_newpass = st.text_input("Kata Sandi Baru (Min. 6 Karakter)*:", type="password")
            if st.form_submit_button("💾 Simpan Kata Sandi Baru", type="primary", use_container_width=True):
                ok_rst, msg_rst = verify_and_reset_password(c_email, c_otp, c_newpass)
                if ok_rst:
                    st.success(f"✅ {msg_rst}")
                else:
                    st.error(f"❌ {msg_rst}")


# ==============================================================================
# 3. UI MEMBER GRATIS (110 SOAL • 100 MENIT • BASIC / STANDARD)
# ==============================================================================
elif st.session_state.active_nav == "3. UI Member Gratis":
    st.markdown(
        """
        <div class="hero-navy-card">
            <span class="badge-gold">MEMBER GRATIS • TINGKAT BASIC / STANDARD (DASAR)</span>
            <h2 style="margin:0;color:#FFFFFF;">Dashboard Simulasi Dasar SKD CPNS 2026</h2>
            <p style="margin:6px 0 0 0;color:#CBD5E1;font-size:14px;">
                Paket Simulasi Penuh SKD <strong>110 Soal</strong> (30 TWK, 35 TIU, 45 TKP) dengan durasi <strong>100 Menit</strong>
                untuk melatih penguasaan dasar dan adaptasi manajemen waktu CAT BKN.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("▶️ Mulai Try Out SKD Gratis (110 Soal • 100 Menit • Basic)", type="primary"):
        launch_try_out(
            "Member Gratis — Simulasi SKD Basic (110 Soal • 100 Menit)",
            "SKD",
            110,
            100,
            "Basic / Standard (Dasar)",
        )


# ==============================================================================
# 4. UI MEMBER PREMIUM SKD (5 TRY OUT • 110 SOAL • 100 MENIT • INTERMEDIATE)
# ==============================================================================
elif st.session_state.active_nav == "4. UI Member Premium SKD":
    st.markdown(
        """
        <div class="hero-navy-card">
            <span class="badge-gold">MEMBER PREMIUM SKD • TINGKAT INTERMEDIATE (MENENGAH)</span>
            <h2 style="margin:0;color:#FFFFFF;">5 Paket Try Out Eksklusif Seleksi Kompetensi Dasar (SKD)</h2>
            <p style="margin:6px 0 0 0;color:#CBD5E1;font-size:14px;">
                Masing-masing paket terdiri dari <strong>110 Soal</strong> dengan durasi <strong>100 Menit</strong>
                (130 Menit bagi penyandang disabilitas sensorik netra) dilengkapi analisis diagnostik sub-materi.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(5)
    for i in range(1, 6):
        with cols[i - 1]:
            st.markdown(
                f"""
                <div class="metric-card">
                    <span style="color:#4F46E5;font-weight:800;font-size:11px;">PAKET SKD #{i:02d}</span>
                    <h4 style="margin:6px 0;">Try Out SKD #{i}</h4>
                    <p style="font-size:12px;color:#475569;">110 Soal • 100 Menit<br>Level: Intermediate</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Kerjakan #{i}", key=f"btn_prem_skd_{i}", type="primary", use_container_width=True):
                launch_try_out(
                    f"Premium SKD — Try Out #{i:02d} (110 Soal • Intermediate)",
                    "SKD",
                    110,
                    100,
                    "Intermediate (Menengah)",
                )


# ==============================================================================
# 5. UI MEMBER PREMIUM SKB (5 TRY OUT • 100 SOAL • 90 MENIT • INTERMEDIATE)
# ==============================================================================
elif st.session_state.active_nav == "5. UI Member Premium SKB":
    st.markdown(
        """
        <div class="hero-teal-card">
            <span class="badge-gold">MEMBER PREMIUM SKB • TINGKAT INTERMEDIATE (MENENGAH)</span>
            <h2 style="margin:0;color:#FFFFFF;">5 Paket Try Out Seleksi Kompetensi Bidang (SKB)</h2>
            <p style="margin:6px 0 0 0;color:#E2E8F0;font-size:14px;">
                Simulasi SKB berstandar CAT BKN: <strong>100 Soal</strong> (non-hitungan dominan) atau 80 Soal (dominan hitungan)
                dengan durasi <strong>90 Menit</strong> (120 Menit disabilitas sensorik netra).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(5)
    for i in range(1, 6):
        with cols[i - 1]:
            st.markdown(
                f"""
                <div class="metric-card">
                    <span style="color:#0D9488;font-weight:800;font-size:11px;">PAKET SKB #{i:02d}</span>
                    <h4 style="margin:6px 0;">Try Out SKB #{i}</h4>
                    <p style="font-size:12px;color:#475569;">100 Soal • 90 Menit<br>Level: Intermediate</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Kerjakan SKB #{i}", key=f"btn_prem_skb_{i}", type="primary", use_container_width=True):
                launch_try_out(
                    f"Premium SKB — Try Out #{i:02d} (100 Soal • Intermediate)",
                    "SKB",
                    100,
                    90,
                    "Intermediate (Menengah)",
                )


# ==============================================================================
# 6. UI MEMBER GOLD (10 TRY OUT SKD + 5 TRY OUT SKB • HOTS & FR)
# ==============================================================================
elif st.session_state.active_nav == "6. UI Member Gold (SKD & SKB)":
    st.markdown(
        """
        <div class="hero-gold-card">
            <span class="badge-gold">👑 MEMBER GOLD VIP • HOTS & FIELD REPORT (FR) TERBARU</span>
            <h2 style="margin:0;color:#FFFFFF;">Paket Bundling Terlengkap: 10 Try Out SKD + 5 Try Out SKB</h2>
            <p style="margin:6px 0 0 0;color:#F8FAFC;font-size:14px;">
                Akses penuh <strong>10 Try Out SKD HOTS & FR</strong> (110 Soal • 100 Menit) dan
                <strong>5 Try Out SKB HOTS & FR</strong> (100 Soal • 90 Menit) untuk menembus peringkat terbaik formasi.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("🔥 Jalur 1: 10 Paket Try Out SKD HOTS & FR (110 Soal • 100 Menit)")
    g_skd_cols = st.columns(5)
    for i in range(1, 11):
        with g_skd_cols[(i - 1) % 5]:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left:4px solid #F59E0B;margin-bottom:8px;">
                    <strong style="color:#B45309;font-size:12px;">GOLD SKD #{i:02d}</strong>
                    <p style="font-size:12px;color:#334155;margin:4px 0 0 0;">110 Soal • 100 Menit<br>HOTS & FR</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Mulai SKD #{i}", key=f"btn_gold_skd_{i}", use_container_width=True):
                launch_try_out(
                    f"Member Gold — SKD HOTS & FR #{i:02d} (110 Soal • 100 Menit)",
                    "SKD",
                    110,
                    100,
                    "HOTS & FR (Tinggi / Field Report)",
                )

    st.divider()
    st.subheader("🏆 Jalur 2: 5 Paket Try Out SKB HOTS & FR (100 Soal • 90 Menit)")
    g_skb_cols = st.columns(5)
    for i in range(1, 6):
        with g_skb_cols[i - 1]:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left:4px solid #0D9488;margin-bottom:8px;">
                    <strong style="color:#0F766E;font-size:12px;">GOLD SKB #{i:02d}</strong>
                    <p style="font-size:12px;color:#334155;margin:4px 0 0 0;">100 Soal • 90 Menit<br>HOTS & FR</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(f"Mulai SKB #{i}", key=f"btn_gold_skb_{i}", type="primary", use_container_width=True):
                launch_try_out(
                    f"Member Gold — SKB HOTS & FR #{i:02d} (100 Soal • 90 Menit)",
                    "SKB",
                    100,
                    90,
                    "HOTS & FR (Tinggi / Field Report)",
                )


# ==============================================================================
# 7. UI MEMBER OPERATOR & ADMIN
# ==============================================================================
elif st.session_state.active_nav == "7. UI Member Operator & Admin":
    u = st.session_state.logged_user
    if u and u.get("role") in ["admin", "operator"]:
        render_admin_operator_panel(u)
    else:
        st.warning("🔒 Akses Panel Operator & Admin memerlukan login akun Administrator / Operator.")
        with st.form("quick_admin_login"):
            adm_email = st.text_input("Email Admin / Operator*:", placeholder="idihermansyah677@gmail.com")
            adm_pass = st.text_input("Kata Sandi*:", type="password")
            if st.form_submit_button("🔓 Masuk ke Panel Admin & Operator", type="primary"):
                ok, msg, user_data = authenticate_user(adm_email, adm_pass)
                if ok and user_data and user_data["role"] in ["admin", "operator"]:
                    st.session_state.logged_user = user_data
                    st.rerun()
                else:
                    st.error("❌ Kredensial bukan akun Admin/Operator yang valid.")


# ==============================================================================
# 8. SIMULASI CAT SISTEM BKN (ACAK RANDOM)
# ==============================================================================
elif st.session_state.active_nav == "8. Simulasi CAT Sistem BKN (Acak Random)":
    render_cat_bkn_interface(st.session_state.logged_user)
