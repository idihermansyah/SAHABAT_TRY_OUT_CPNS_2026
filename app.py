"""
SAHABAT TRY OUT CPNS 2026 — MULTI-ROLE UI & SIMULASI CAT STANDAR BKN
Sesuai Keputusan Menteri PANRB Nomor 674 Tahun 2026
"""
import os
import sys
import time
import pandas as pd
import streamlit as st

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

from config_regulasi import ROLE_QUOTA_SPEC
from database import (
    get_connection,
    init_db,
    get_master_options,
    authenticate_user,
    register_new_user,
    request_password_reset_email,
    verify_and_reset_password,
    log_activity,
)
from ui_styles import inject_custom_css
from ui_admin_panel import render_admin_operator_panel
from ui_cat_bkn import render_cat_bkn_workspace

# 9.1 KONFIGURASI HALAMAN & AUTO-INISIALISASI DATABASE
st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 — Multi-Role CAT BKN",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Pastikan init_db() berjalan otomatis sehingga akun admin bawaan langsung terdaftar
init_db()

if "low_bandwidth_mode" not in st.session_state:
    st.session_state.low_bandwidth_mode = False

inject_custom_css()

active_user = st.session_state.get("authenticated_user", None)

# 9.2 NAVIGASI MULTI-ROLE UI (8 MENU BERSIH TANPA TAMPILAN ERD DI DALAM WEBSITE)
if active_user is None:
    menu_options = [
        "1. UI Dashboard & Portal Umum",
        "2. UI Login & Registrasi Member",
        "8. Simulasi CAT Sistem BKN (Acak Random)",
    ]
else:
    role_now = active_user["role_tier"]
    if role_now == "Member Gratis":
        menu_options = [
            "3. UI Member Gratis",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
        ]
    elif role_now == "Member Premium SKD":
        menu_options = [
            "4. UI Member Premium SKD",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
        ]
    elif role_now == "Member Premium SKB":
        menu_options = [
            "5. UI Member Premium SKB",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
        ]
    elif role_now == "Member Gold (SKD & SKB)":
        menu_options = [
            "6. UI Member Gold (SKD & SKB)",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
        ]
    else:
        menu_options = [
            "7. UI Member Operator & Admin",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
        ]

if "active_nav_menu" not in st.session_state or st.session_state.active_nav_menu not in menu_options:
    st.session_state.active_nav_menu = menu_options[0]

nav_cols = st.columns([3.0, 1.1, 0.9] if active_user is not None else [3.6, 1.1])
with nav_cols[0]:
    st.session_state.active_nav_menu = st.radio(
        "Navigasi:",
        menu_options,
        index=menu_options.index(st.session_state.active_nav_menu),
        horizontal=True,
        label_visibility="collapsed",
    )

with nav_cols[1]:
    st.session_state.low_bandwidth_mode = st.toggle(
        "📶 Hemat Kuota",
        value=st.session_state.low_bandwidth_mode,
        help="Aktifkan mode ringan agar tetap stabil pada sinyal 3G / jaringan kurang stabil.",
    )

if active_user is not None:
    with nav_cols[2]:
        if st.button("🚪 Keluar", use_container_width=True):
            log_activity(active_user["email"], "LOGOUT", "Pengguna keluar dari sesi")
            st.session_state.pop("authenticated_user", None)
            st.session_state.pop("cat_session_seed", None)
            st.session_state.pop("active_nav_menu", None)
            st.rerun()

selected_role = st.session_state.active_nav_menu

# ==============================================================================
# 1. UI DASHBOARD & PORTAL UMUM
# ==============================================================================
if selected_role == "1. UI Dashboard & Portal Umum":
    st.markdown("""
    <div class="glass-topbar" style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
        <div style="display:flex; align-items:center; gap:10px;">
            <div style="width:38px; height:38px; border-radius:10px; background:#0A192F; color:#FBBF24; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:16px;">SC</div>
            <div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:800; font-size:17px; color:#0A192F;">Sahabat<span style="color:#4F46E5;">CPNS</span></div>
                <div style="font-size:11px; color:#64748B; font-weight:600;">Try Out CAT Berstandar BKN • TA 2026</div>
            </div>
        </div>
        <div style="display:flex; gap:12px; align-items:center; font-size:12px; font-weight:600; color:#475569;">
            <span>✨ KepmenPANRB No. 674 Tahun 2026</span>
            <span style="background:#EEF2FF; color:#4338CA; padding:4px 10px; border-radius:999px; font-weight:700;">145.000+ Pejuang NIP</span>
        </div>
    </div>

    <div class="hero-banner">
        <span style="background:rgba(251,191,36,0.18); border:1px solid rgba(251,191,36,0.45); color:#FCD34D; padding:5px 14px; border-radius:999px; font-weight:700; font-size:11px;">
            ✨ SESUAI KEPMENPANRB NO. 674 TAHUN 2026
        </span>
        <h1 style="margin:14px 0 8px 0; font-size:2.1rem; line-height:1.2;">
            Wujudkan Impian Jadi <span style="color:#FBBF24;">ASN Berkualitas</span> Bersama Sahabat CPNS
        </h1>
        <p style="margin:0 0 18px 0; color:#CBD5E1; font-size:0.96rem; max-width:780px; line-height:1.6;">
            Simulasi CAT 110 Soal SKD (termasuk materi terbaru <b style="color:#FFFFFF;">TWK Bahasa Indonesia</b> & <b style="color:#FFFFFF;">TIU Penalaran Induktif</b>) serta SKB 80/100 soal berstandar BKN Tahun Anggaran 2026.
        </p>
        <div style="display:flex; flex-wrap:wrap; gap:16px; border-top:1px solid rgba(255,255,255,0.14); padding-top:14px; font-size:12px;">
            <div><strong style="font-size:18px; color:#FFFFFF;">145.000+</strong><br><span style="color:#94A3B8;">Pejuang NIP Aktif</span></div>
            <div style="border-left:1px solid rgba(255,255,255,0.15); padding-left:16px;"><strong style="font-size:18px; color:#34D399;">89,4%</strong><br><span style="color:#94A3B8;">Lulus Passing Grade</span></div>
            <div style="border-left:1px solid rgba(255,255,255,0.15); padding-left:16px;"><strong style="font-size:18px; color:#FBBF24;">4.9 / 5.0</strong><br><span style="color:#94A3B8;">Rating Kepuasan</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    cta1, cta2, _ = st.columns([1.3, 1.2, 2.0])
    if cta1.button("🚀 Coba 1 Try Out Gratis (10 Soal SKD)", type="primary", use_container_width=True):
        st.session_state.preset_cat_mode = "Simulasi Kilat (10 Soal • 10 Menit)"
        st.session_state.active_nav_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()
    if cta2.button("🔐 Daftar / Masuk Akun Member", use_container_width=True):
        st.session_state.active_nav_menu = "2. UI Login & Registrasi Member"
        st.rerun()

    st.write("")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown("""
        <div class="kpi-modern" style="border-top:4px solid #10B981;">
            <span style="background:#ECFDF5; color:#047857; padding:3px 9px; border-radius:8px; font-size:11px; font-weight:800;">TWK • 30 SOAL (PG: 65)</span>
            <p style="font-size:12.5px; color:#475569; margin-top:10px; line-height:1.5;">
                Nasionalisme, Integritas, Bela Negara, Empat Konsensus Kebangsaan, dan <b>Bahasa Indonesia</b>. (Benar +5, Salah/Kosong 0).
            </p>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown("""
        <div class="kpi-modern" style="border-top:4px solid #4F46E5;">
            <span style="background:#EEF2FF; color:#4338CA; padding:3px 9px; border-radius:8px; font-size:11px; font-weight:800;">TIU • 35 SOAL (PG: 80)</span>
            <p style="font-size:12.5px; color:#475569; margin-top:10px; line-height:1.5;">
                Verbal (Silogisme, <b>Penalaran Induktif</b>, Analitis), Numerik (Berhitung, Deret, Kuantitatif, Cerita), & Figural.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown("""
        <div class="kpi-modern" style="border-top:4px solid #F59E0B;">
            <span style="background:#FFFBEB; color:#B45309; padding:3px 9px; border-radius:8px; font-size:11px; font-weight:800;">TKP • 45 SOAL (PG: 166)</span>
            <p style="font-size:12.5px; color:#475569; margin-top:10px; line-height:1.5;">
                Pelayanan Publik, Jejaring Kerja, Sosial Budaya, TIK, Profesionalisme, dan Anti Radikalisme. (Skala 1–5, Kosong 0).
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    conn = get_connection()
    df_news = pd.read_sql_query(
        "SELECT jenis_konten, judul, ringkasan, isi_lengkap, prioritas, created_at FROM news_announcements WHERE status_tayang='Terbit' ORDER BY id DESC LIMIT 4",
        conn,
    )
    df_pkgs = pd.read_sql_query(
        "SELECT * FROM packages WHERE status_paket='Aktif' ORDER BY harga_rp ASC",
        conn,
    )
    conn.close()

    if not df_news.empty:
        st.subheader("📢 Pengumuman & Informasi Resmi CPNS TA 2026")
        n_cols = st.columns(min(2, len(df_news)))
        for idx, row in df_news.iterrows():
            with n_cols[idx % len(n_cols)]:
                with st.container(border=True):
                    badge = "🔴 PENTING" if row["prioritas"] == "Penting" else "📰 BERITA"
                    st.caption(f"{badge} • {row['jenis_konten']} • {row['created_at'][:10]}")
                    st.markdown(f"**{row['judul']}**")
                    st.write(row["ringkasan"])
                    with st.expander("Baca Selengkapnya"):
                        st.write(row["isi_lengkap"])

    st.divider()
    st.subheader("💎 Pilihan Paket Belajar & Simulasi CAT CPNS 2026")
    p_cols = st.columns(len(df_pkgs)) if not df_pkgs.empty else st.columns(1)
    for idx, p in df_pkgs.iterrows():
        with p_cols[idx]:
            tier_str = str(p.get("akses_tier", ""))
            is_gold = "Gold" in tier_str
            is_skb_pkg = "SKB" in tier_str and not is_gold
            css_cls = "pkg-card pkg-card-gold" if is_gold else ("pkg-card pkg-card-skb" if is_skb_pkg else "pkg-card")
            badge_color = "#D97706" if is_gold else ("#0D9488" if is_skb_pkg else "#4F46E5")
            harga_val = int(p.get("harga_rp", 0) or 0)
            harga_txt = "GRATIS" if harga_val == 0 else f"Rp {harga_val:,}".replace(",", ".")
            jml_to = int(p.get("jumlah_tryout", 1) or 1)
            jml_soal_p = int(p.get("jumlah_soal", 110) or 110)
            dur_p = int(p.get("durasi_menit", 100) or 100)
            desk_txt = p.get("deskripsi_singkat") or f"{jml_to}x Try Out • {jml_soal_p} Soal • {dur_p} Menit"
            st.markdown(f"""
            <div class="{css_cls}">
                <span style="font-size:11px; font-weight:800; color:{badge_color};">{tier_str.upper()}</span>
                <h4 style="margin:6px 0; color:#0A192F;">{p.get('nama_paket', 'Paket Try Out')}</h4>
                <h2 style="margin:6px 0; color:#0A192F;">{harga_txt}</h2>
                <div style="margin:6px 0 8px 0;">
                    <span style="background:#EEF2FF; color:#4F46E5; padding:3px 9px; border-radius:8px; font-size:11px; font-weight:700;">
                        📦 {jml_to}x Try Out • {jml_soal_p} Soal • {dur_p} Menit
                    </span>
                </div>
                <p style="font-size:12px; color:#475569;">{desk_txt}</p>
            </div>
            """, unsafe_allow_html=True)

# ==============================================================================
# 2. UI LOGIN & REGISTRASI MEMBER (TANPA NIK & TANPA NILAI TPK)
# ==============================================================================
elif selected_role == "2. UI Login & Registrasi Member":
    st.title("🔐 Portal Autentikasi, Pendaftaran & Pemulihan Akun")
    st.caption("Seluruh akun & riwayat simulasi tersimpan permanen dengan enkripsi SHA-256.")

    tab_login, tab_reg, tab_forgot = st.tabs([
        "🔑 Masuk (Login)",
        "📝 Daftar Akun Baru (Registrasi)",
        "📧 Lupa Password (Kirim ke Email)",
    ])

    with tab_login:
        with st.form("form_login_member"):
            st.subheader("Masuk ke Ruang Belajar / Admin")
            l_email = st.text_input("Alamat Email:", placeholder="Masukkan alamat email terdaftar Anda...")
            l_pass = st.text_input("Kata Sandi:", type="password", placeholder="Masukkan kata sandi Anda...")
            if st.form_submit_button("Masuk Sekarang", type="primary", use_container_width=True):
                user_obj, msg = authenticate_user(l_email, l_pass)
                if user_obj:
                    st.session_state.authenticated_user = user_obj
                    st.success(f"✅ {msg} Mengarahkan ke ruang kerja {user_obj['role_tier']}...")
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")
        st.caption("Lupa kata sandi? Klik tab **📧 Lupa Password (Kirim ke Email)** di sebelah kanan untuk menerima kode reset melalui email.")

    with tab_reg:
        st.subheader("Formulir Pendaftaran Peserta Baru")
        st.info("🔒 Demi kenyamanan dan privasi Anda, pendaftaran tidak memerlukan pengisian NIK KTP. Sistem akan membuatkan Kode ID Peserta secara otomatis.")

        opsi_paket_induk = get_master_options(
            "PAKET_KEANGGOTAAN",
            ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"],
        )
        opsi_waktu_induk = get_master_options(
            "MODE_WAKTU_CAT",
            ["Reguler (100m SKD / 90m SKB)", "Disabilitas Netra (130m SKD / 120m SKB)"],
        )
        opsi_formasi_induk = get_master_options(
            "JENIS_FORMASI",
            ["Umum", "KDKMP / KNMP"],
        )

        with st.form("form_registrasi_user"):
            r1, r2 = st.columns(2)
            reg_nama = r1.text_input("Nama Lengkap & Gelar*:", placeholder="Contoh: Rina Marlina, S.Pd.")
            reg_email = r2.text_input("Alamat Email Aktif*:", placeholder="Contoh: rina.marlina@gmail.com")

            r3, r4 = st.columns(2)
            reg_pass = r3.text_input("Kata Sandi (Min. 6 Karakter)*:", type="password")
            reg_hp = r4.text_input("Nomor WhatsApp Aktif:", placeholder="0812xxxxxxxx")

            r5, r6 = st.columns(2)
            reg_instansi = r5.text_input("Instansi / Formasi Tujuan:", value="Kementerian / Pemerintah Daerah")
            reg_tier = r6.selectbox("Pilih Paket Keanggotaan:", opsi_paket_induk)

            st.markdown("""
            <div style="background:#FFFBEB; border:1px solid #F59E0B; border-left:5px solid #D97706; border-radius:12px; padding:12px 16px; margin:8px 0 12px 0; font-size:12.5px; color:#0A192F;">
                <strong>💳 Ketentuan Aktivasi Paket Berbayar (Premium SKD, Premium SKB, & Gold):</strong><br>
                • Khusus registrasi <b>Member Premium SKD</b>, <b>Member Premium SKB</b>, dan <b>Member Gold (SKD & SKB)</b> akan berstatus <b>Menunggu Verifikasi Admin</b> (<code>idihermansyah677@gmail.com</code> / <b>WA 085290324023</b>).<br>
                • Pembayaran resmi melalui <b>Rekening BRI: <code>5733 0102 0163 535</code> An. Idi Hermansyah</b> atau <b>BSI: <code>1171168879</code> An. Idi Hermansyah</b>.<br>
                • Setelah transfer, kirim bukti pembayaran ke <b>WA 085290324023</b> agar Admin mengaktifkan akun Anda.
            </div>
            """, unsafe_allow_html=True)

            r7, r8 = st.columns(2)
            reg_dis = r7.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", opsi_waktu_induk)
            reg_formasi = r8.selectbox("Jenis Penetapan Formasi:", opsi_formasi_induk)

            reg_skd24 = st.number_input("Skor SKD TA 2024 Sebelumnya (Opsional, isi 0 jika belum ada):", min_value=0, max_value=550, value=0)

            if st.form_submit_button("✅ Daftar Akun Sekarang", type="primary", use_container_width=True):
                ok, res_msg = register_new_user(
                    reg_nama,
                    reg_email,
                    reg_pass,
                    reg_hp,
                    reg_instansi,
                    reg_tier,
                    reg_dis,
                    reg_formasi,
                    reg_skd24,
                )
                if ok:
                    st.success(f"🎉 {res_msg}")
                else:
                    st.error(f"⚠️ {res_msg}")

    with tab_forgot:
        st.subheader("📧 Pemulihan Kata Sandi Melalui Email Terdaftar")
        st.info("Sistem akan mengirimkan **Kode Verifikasi OTP (6 Digit)** yang berlaku selama 15 menit ke alamat email akun Anda.")

        with st.form("form_request_otp_email"):
            fp_email = st.text_input("Masukkan Alamat Email Terdaftar*:", placeholder="Contoh: nama.anda@gmail.com")
            with st.expander("⚙️ Konfigurasi Gateway Email Pengirim (Opsional untuk Admin / Server)"):
                fp_smtp_sender = st.text_input("Email Pengirim SMTP:", value="idihermansyah677@gmail.com")
                fp_smtp_pass = st.text_input("App Password Gmail / SMTP:", type="password", placeholder="Kosongkan jika menggunakan mode standar")
            if st.form_submit_button("📨 Kirim Kode Reset ke Email User", type="primary", use_container_width=True):
                ok_otp, msg_otp, fallback_code = request_password_reset_email(fp_email, fp_smtp_sender, fp_smtp_pass)
                if ok_otp:
                    st.session_state.reset_email_target = fp_email.strip().lower()
                    st.success(f"✅ {msg_otp}")
                    if fallback_code:
                        st.warning(f"🔑 **Kode Verifikasi OTP Anda:** `{fallback_code}` (Gunakan kode ini pada formulir konfirmasi di bawah).")
                else:
                    st.error(f"❌ {msg_otp}")

        st.divider()
        st.markdown("#### 🔒 Langkah 2: Konfirmasi Kode OTP & Buat Kata Sandi Baru")
        with st.form("form_confirm_new_password"):
            c_email = st.text_input("Alamat Email Akun*:", value=st.session_state.get("reset_email_target", ""))
            c_otp = st.text_input("Kode Verifikasi OTP (6 Digit dari Email)*:", placeholder="Contoh: 482910")
            c_new_pass = st.text_input("Kata Sandi Baru (Min. 6 Karakter)*:", type="password")
            c_conf_pass = st.text_input("Ulangi Kata Sandi Baru*:", type="password")
            if st.form_submit_button("✅ Simpan Kata Sandi Baru", type="primary", use_container_width=True):
                if c_new_pass != c_conf_pass:
                    st.error("⚠️ Konfirmasi kata sandi baru tidak cocok.")
                else:
                    ok_rst, msg_rst = verify_and_reset_password(c_email, c_otp, c_new_pass)
                    if ok_rst:
                        st.session_state.pop("reset_email_target", None)
                        st.success(f"🎉 {msg_rst}")
                    else:
                        st.error(f"❌ {msg_rst}")

# ==============================================================================
# 3-6. DASHBOARD KHUSUS MEMBER (GRATIS, PREMIUM SKD, PREMIUM SKB, GOLD)
# ==============================================================================
elif selected_role in (
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
):
    tier_name = active_user["role_tier"]
    spec = ROLE_QUOTA_SPEC.get(tier_name, ROLE_QUOTA_SPEC["Member Gratis"])
    banner_cls = "gold-vip-banner" if "Gold" in tier_name else ("teal-skb-banner" if "SKB" in tier_name else "hero-banner")

    st.markdown(f"""
    <div class="{banner_cls}">
        <span style="background:#FBBF24; color:#0A192F; padding:4px 12px; border-radius:999px; font-weight:800; font-size:11px;">
            {tier_name.upper()} • LEVEL SOAL: {spec['level_utama'].upper()}
        </span>
        <h2 style="margin:10px 0 4px 0; font-size:1.75rem;">Halo, {active_user['nama_lengkap']}! 👋</h2>
        <p style="margin:0; font-size:0.92rem; color:#E2E8F0;">{spec['deskripsi_akses']}</p>
    </div>
    """, unsafe_allow_html=True)

    q_cols = st.columns(3)
    if spec["paket_skd_jumlah"] > 0:
        with q_cols[0]:
            with st.container(border=True):
                st.markdown(f"#### 📘 Try Out SKD ({spec['paket_skd_jumlah']} Paket)")
                st.write(f"**{spec['paket_skd_soal']} Soal • {spec['paket_skd_menit']} Menit**")
                st.caption(f"Tingkat Soal: `{spec['level_utama']}`")
                if st.button("🚀 Mulai Try Out SKD (110 Soal)", type="primary", use_container_width=True):
                    st.session_state.preset_cat_mode = "SKD (110 Soal • 100 Menit)"
                    st.session_state.preset_cat_level = spec["level_utama"]
                    st.session_state.active_nav_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                    st.rerun()

    if spec["paket_skb_jumlah"] > 0:
        with q_cols[1]:
            with st.container(border=True):
                st.markdown(f"#### 📗 Try Out SKB ({spec['paket_skb_jumlah']} Paket)")
                st.write(f"**{spec['paket_skb_soal']} Soal • {spec['paket_skb_menit']} Menit**")
                st.caption(f"Tingkat Soal: `{spec['level_utama']}`")
                if st.button("🚀 Mulai Try Out SKB (100 Soal)", type="primary", use_container_width=True):
                    st.session_state.preset_cat_mode = "SKB (100 Soal • 90 Menit)"
                    st.session_state.preset_cat_level = spec["level_utama"]
                    st.session_state.active_nav_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                    st.rerun()

    with q_cols[2]:
        with st.container(border=True):
            st.markdown("#### ⚡ Simulasi Kilat CAT")
            st.write("**10 Soal • 10 Menit**")
            st.caption("Kalibrasi cepat TWK, TIU, TKP")
            if st.button("⏱️ Mulai Simulasi 10 Soal", use_container_width=True):
                st.session_state.preset_cat_mode = "Simulasi Kilat (10 Soal • 10 Menit)"
                st.session_state.preset_cat_level = spec["level_utama"]
                st.session_state.active_nav_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    conn_m = get_connection()
    df_member_pkgs = pd.read_sql_query(
        "SELECT kode_paket, nama_paket, kategori_ujian, jumlah_tryout, jumlah_soal, durasi_menit, deskripsi_singkat FROM packages WHERE status_paket='Aktif' AND akses_tier=?",
        conn_m,
        params=(tier_name,),
    )
    conn_m.close()
    if not df_member_pkgs.empty:
        st.subheader(f"📦 Daftar Paket Try Out Aktif untuk {tier_name}")
        st.dataframe(df_member_pkgs, use_container_width=True, hide_index=True)

    st.divider()
    c_eval1, c_eval2 = st.columns(2)
    with c_eval1:
        with st.container(border=True):
            st.markdown("#### 📊 Evaluator Ketentuan SKD TA 2024 vs 2026 (Diktum F.6)")
            skor24 = active_user.get("skor_skd_2024", 0)
            st.write(f"Skor SKD TA 2024 Tersimpan: **{skor24} poin**")
            if skor24 >= 311:
                st.success("✅ Memenuhi ambang batas kumulatif minimal (311). Anda dapat memilih menggunakan nilai SKD 2024 atau mengikuti tes SKD 2026.")
            else:
                st.info("ℹ️ Belum ada skor SKD 2024 yang memenuhi syarat. Disarankan mengikuti seleksi SKD TA 2026.")

    with c_eval2:
        with st.container(border=True):
            st.markdown("#### 🏅 Ketentuan Afirmasi SKB KDKMP / KNMP (Diktum G.6)")
            formasi_usr = active_user.get("jenis_formasi", "Umum")
            st.write(f"Jenis Penetapan Formasi Terdaftar: **{formasi_usr}**")
            if "KDKMP" in formasi_usr or "KNMP" in formasi_usr:
                st.success("✅ Terdaftar pada formasi SDM KDKMP / KNMP: berhak mendapat tambahan afirmasi **+10% dari nilai maksimal SKB** (+50 poin pada skala 500).")
            else:
                st.caption("Tambahan +10% berlaku bagi pelamar dengan Jenis Penetapan Formasi SDM KDKMP / KNMP.")

    st.divider()
    st.subheader("📜 Riwayat Hasil Simulasi CAT Anda (Tersimpan Permanen di Database)")
    conn = get_connection()
    try:
        df_hist = pd.read_sql_query(
            "SELECT id, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb_akhir, status_pg, rekomendasi_ringkas, waktu_selesai FROM exam_sessions WHERE user_nik = ? ORDER BY id DESC",
            conn,
            params=(active_user["nik"],),
        )
    except Exception:
        df_hist = pd.DataFrame()
    finally:
        conn.close()
    if df_hist.empty:
        st.info("Belum ada riwayat ujian CAT. Silakan mulai simulasi pertama Anda!")
    else:
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

# ==============================================================================
# 7. UI MEMBER OPERATOR & ADMIN
# ==============================================================================
elif selected_role == "7. UI Member Operator & Admin":
    render_admin_operator_panel(active_user, APP_ROOT)

# ==============================================================================
# 8. SIMULASI CAT SISTEM BKN (ACAK RANDOM ANTI-KERJA SAMA & DIAGNOSTIK)
# ==============================================================================
elif selected_role == "8. Simulasi CAT Sistem BKN (Acak Random)":
    render_cat_bkn_workspace(active_user)
