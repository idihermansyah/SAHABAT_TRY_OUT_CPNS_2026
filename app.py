import streamlit as st
import pandas as pd
import plotly.express as px
import io
import json
import time
from datetime import datetime
from config_regulasi import KEPMENPANRB_2026, DIFFICULTY_LEVELS, ROLE_QUOTA_SPEC, ALL_SUB_MATERI_LIST
from database import (
    init_db, get_connection, get_randomized_exam_questions,
    register_new_user, authenticate_user, log_activity,
    save_cat_draft_db, load_cat_draft_db
)
from cat_engine import hitung_hasil_skd, hitung_hasil_skb, simpan_riwayat_ujian

# Konfigurasi Halaman Utama
st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 — Sistem CAT BKN",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inisialisasi Database Persisten (WAL Mode untuk jaringan tidak stabil)
init_db()

# ==============================================================================
# CUSTOM CSS SUPER ELEGAN & PROFESIONAL (DEEP NAVY, GOLD, GLASSMORPHISM & CAT BKN)
# ==============================================================================
if "low_bandwidth_mode" not in st.session_state:
    st.session_state.low_bandwidth_mode = False

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    letter-spacing: -0.02em;
}
.hero-banner {
    background: linear-gradient(135deg, #0A192F 0%, #112240 55%, #1E3A8A 100%);
    color: #FFFFFF;
    padding: 2rem 2.2rem;
    border-radius: 20px;
    border: 1px solid rgba(251, 191, 36, 0.35);
    box-shadow: 0 18px 36px -12px rgba(10, 25, 47, 0.45);
    margin-bottom: 1.5rem;
}
.gold-banner {
    background: linear-gradient(135deg, #0A192F 0%, #1E293B 55%, #78350F 100%);
    color: #FFFFFF;
    padding: 1.75rem 2rem;
    border-radius: 20px;
    border: 1.5px solid #F59E0B;
    box-shadow: 0 16px 32px -10px rgba(120, 53, 15, 0.35);
    margin-bottom: 1.5rem;
}
.bkn-header {
    background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
    color: #FFFFFF;
    padding: 1.25rem 1.5rem;
    border-radius: 14px;
    border-bottom: 4px solid #FBBF24;
    margin-bottom: 1rem;
}
.rekom-card {
    background: #FFFFFF;
    border-left: 5px solid #DC2626;
    border-top: 1px solid #E2E8F0;
    border-right: 1px solid #E2E8F0;
    border-bottom: 1px solid #E2E8F0;
    padding: 1rem 1.25rem;
    border-radius: 12px;
    margin-bottom: 0.75rem;
}
.rekom-card-med {
    border-left-color: #D97706;
}
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    padding: 0.9rem 1.1rem;
    border-radius: 14px;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# MANAJEMEN SESI PENGGUNA AKTIF & SIDEBAR MULTI-ROLE NAVIGATION
# ==============================================================================
if "logged_in_user" not in st.session_state:
    conn_init = get_connection()
    default_row = conn_init.execute("SELECT * FROM users WHERE email = 'rizky.gold@sahabatcpns.id'").fetchone()
    conn_init.close()
    st.session_state.logged_in_user = dict(default_row) if default_row else {
        "nik": "3201011508980001",
        "nama_lengkap": "Rizky Pratama, S.Kom",
        "email": "rizky.gold@sahabatcpns.id",
        "role_tier": "Member Gold (SKD & SKB)",
        "mode_disabilitas": "Umum (100 Menit)",
        "jenis_formasi": "Umum",
        "nilai_tpk_kdkmp": 0,
        "skor_skd_2024": 432
    }

active_user = st.session_state.logged_in_user

MENU_ROLES = [
    "1. UI Dashboard & Portal Umum",
    "2. UI Login & Registrasi Member",
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
    "7. UI Member Operator & Admin",
    "8. Simulasi CAT Sistem BKN (Acak Random)",
    "9. Skema Database ERD & Panduan Deployment"
]

if "active_menu" not in st.session_state or st.session_state.active_menu not in MENU_ROLES:
    st.session_state.active_menu = MENU_ROLES[0]

with st.sidebar:
    st.markdown("### 🏛️ Sahabat Try Out CPNS")
    st.caption("Standar KepmenPANRB No. 674 Tahun 2026")
    st.divider()

    with st.container(border=True):
        st.markdown(f"**👤 {active_user['nama_lengkap']}**")
        st.caption(f"NIK: `{active_user['nik']}`\nTier: **{active_user['role_tier']}**")

    selected_role = st.radio(
        "Navigasi Multi-Role UI:",
        MENU_ROLES,
        index=MENU_ROLES.index(st.session_state.active_menu)
    )
    st.session_state.active_menu = selected_role

    st.divider()
    st.session_state.low_bandwidth_mode = st.toggle(
        "📶 Mode Hemat Data (Jaringan Lemah)",
        value=st.session_state.low_bandwidth_mode,
        help="Menonaktifkan grafik interaktif berat agar hemat kuota & cepat diakses pada sinyal lemah."
    )
    st.info("💾 **Auto-Sync DB Aktif:** Seluruh registrasi, soal, paket, berita & hasil CAT tersimpan otomatis.")

# ==============================================================================
# 1. UI DASHBOARD & PORTAL UMUM
# ==============================================================================
if selected_role.startswith("1."):
    st.markdown("""
    <div class="hero-banner">
        <span style="background:rgba(251,191,36,0.2); color:#FCD34D; border:1px solid rgba(251,191,36,0.45); padding:4px 12px; border-radius:20px; font-size:12px; font-weight:700;">
            ✨ KEPUTUSAN MENTERI PANRB NOMOR 674 TAHUN 2026
        </span>
        <h1 style="margin-top:12px; margin-bottom:6px; font-size:2rem;">Sahabat Try Out CPNS — Platform Simulasi CAT BKN</h1>
        <p style="color:#CBD5E1; font-size:0.95rem; max-width:820px; margin-bottom:0;">
            Sistem simulasi seleksi CPNS 2026 berstandar CAT BKN dengan pengacakan soal & opsi jawaban otomatis, kalibrasi 3 tingkat kesulitan (Basic, Intermediate, HOTS & FR), serta diagnostik kecerdasan buatan pasca-ujian.
        </p>
    </div>
    """, unsafe_allow_html=True)

    conn = get_connection()
    total_soal_db = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    total_user_db = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_sess_db = conn.execute("SELECT COUNT(*) FROM exam_sessions").fetchone()[0]
    df_packages = pd.read_sql_query("SELECT * FROM packages WHERE status_paket = 'Aktif' ORDER BY id ASC", conn)
    df_news = pd.read_sql_query("SELECT * FROM news_announcements WHERE status_tayang = 'Terbit' ORDER BY id DESC", conn)
    conn.close()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Bank Soal Terkalibrasi", f"{total_soal_db} Butir", "TWK • TIU • TKP • SKB")
    m2.metric("Peserta Terdaftar", f"{total_user_db} Akun", "Multi-Role Tier")
    m3.metric("Sesi CAT Selesai", f"{total_sess_db} Sesi", "Tersimpan Permanen")
    m4.metric("Standar Ambang Batas", "65 / 80 / 166", "Maks. 550 Poin")

    if not df_news.empty:
        st.subheader("📢 Pengumuman & Berita Resmi Seleksi CPNS 2026")
        for _, nw in df_news.iterrows():
            badge_icon = "🚨" if nw["prioritas"] == "Penting" else "📰"
            with st.expander(f"{badge_icon} [{nw['jenis_konten'].upper()}] {nw['judul']} — ({nw['created_at'][:10]})", expanded=(nw["prioritas"] == "Penting")):
                st.write(nw["isi_lengkap"])
                st.caption(f"Diterbitkan oleh: {nw['penulis_email']}")

    st.subheader("📦 Katalog Paket Try Out & Tingkatan Kognitif (Live Database)")
    if not df_packages.empty:
        cols_pkg = st.columns(min(3, len(df_packages)))
        for idx_p, (_, pkg) in enumerate(df_packages.iterrows()):
            with cols_pkg[idx_p % 3]:
                with st.container(border=True):
                    harga_lbl = "GRATIS" if int(pkg["harga_rp"]) == 0 else f"Rp {int(pkg['harga_rp']):,}".replace(",", ".")
                    st.markdown(f"**{pkg['nama_paket']}**")
                    st.caption(f"Tier: `{pkg['akses_tier']}` • **{pkg['jumlah_soal']} Soal ({pkg['durasi_menit']} Menit)**")
                    st.write(pkg["deskripsi"])
                    st.markdown(f"#### {harga_lbl}")
                    if st.button("🚀 Mulai / Pilih Paket", key=f"pub_pkg_{pkg['id']}", use_container_width=True):
                        st.session_state.active_menu = "2. UI Login & Registrasi Member"
                        st.rerun()

    st.subheader("📚 Struktur Materi SKD & SKB (KepmenPANRB No. 674 Tahun 2026)")
    t_twk, t_tiu, t_tkp, t_skb_info = st.tabs([
        "TWK (30 Soal • PG 65)",
        "TIU (35 Soal • PG 80)",
        "TKP (45 Soal • PG 166)",
        "SKB (80 / 100 Soal • 90 Menit)"
    ])
    with t_twk:
        for k, v in KEPMENPANRB_2026["skd"]["komponen"]["TWK"]["sub_materi"].items():
            st.markdown(f"- **{k}:** {v}")
    with t_tiu:
        for k, v in KEPMENPANRB_2026["skd"]["komponen"]["TIU"]["sub_materi"].items():
            st.markdown(f"- **{k}:** {v}")
    with t_tkp:
        for k, v in KEPMENPANRB_2026["skd"]["komponen"]["TKP"]["sub_materi"].items():
            st.markdown(f"- **{k}:** {v}")
    with t_skb_info:
        st.info("SKB dilaksanakan 90 menit (120 menit disabilitas sensorik netra): 80 soal untuk jabatan dominan hitungan (maks. 400) atau 100 soal non-hitungan (maks. 500). Peserta SDM KDKMP/KNMP dengan TPK >= 120 memperoleh tambahan +10% dari nilai maksimal SKB.")

# ==============================================================================
# 2. UI LOGIN & REGISTRASI MEMBER (TERSIMPAN PERMANEN DENGAN SHA-256)
# ==============================================================================
elif selected_role.startswith("2."):
    st.title("🔐 Portal Autentikasi: Login & Registrasi Peserta CPNS 2026")
    st.caption("Seluruh pendaftaran akun baru dan riwayat sesi login otomatis terenkripsi SHA-256 dan tersimpan permanen ke database.")

    tab_login, tab_reg = st.tabs(["🔑 Masuk (Login Akun)", "📝 Daftar Akun Baru (Registrasi)"])

    with tab_login:
        col_l1, col_l2 = st.columns([1.3, 1])
        with col_l1:
            with st.form("form_login_cpns"):
                ident_in = st.text_input("Email atau NIK (16 Digit):", placeholder="Contoh: rizky.gold@sahabatcpns.id")
                pw_in = st.text_input("Kata Sandi:", type="password", placeholder="Default akun demo: 123456")
                if st.form_submit_button("Masuk ke Dashboard", type="primary", use_container_width=True):
                    ok, res_login = authenticate_user(ident_in, pw_in)
                    if ok:
                        st.session_state.logged_in_user = res_login
                        role_map = {
                            "Member Gratis": "3. UI Member Gratis",
                            "Member Premium SKD": "4. UI Member Premium SKD",
                            "Member Premium SKB": "5. UI Member Premium SKB",
                            "Member Gold (SKD & SKB)": "6. UI Member Gold (SKD & SKB)",
                            "Member Operator": "7. UI Member Operator & Admin",
                            "Admin Utama": "7. UI Member Operator & Admin",
                        }
                        st.session_state.active_menu = role_map.get(res_login["role_tier"], "3. UI Member Gratis")
                        st.success(f"Selamat datang kembali, {res_login['nama_lengkap']}!")
                        st.rerun()
                    else:
                        st.error(res_login)

        with col_l2:
            with st.container(border=True):
                st.markdown("#### ⚡ Login Cepat Akun Demo (1-Klik)")
                st.caption("Gunakan akun simulasi berikut untuk menguji seluruh antarmuka Multi-Role:")
                demo_accounts = [
                    ("Member Gratis", "siti.gratis@sahabatcpns.id"),
                    ("Member Premium SKD", "anisa.skd@sahabatcpns.id"),
                    ("Member Premium SKB", "dimas.skb@sahabatcpns.id"),
                    ("Member Gold (SKD & SKB)", "rizky.gold@sahabatcpns.id"),
                    ("Member Operator", "operator@sahabatcpns.id"),
                    ("Admin Utama", "admin@sahabatcpns.id"),
                ]
                for lbl_d, em_d in demo_accounts:
                    if st.button(f"Masuk sebagai {lbl_d}", key=f"quick_login_{em_d}", use_container_width=True):
                        ok_d, u_d = authenticate_user(em_d, "123456")
                        if ok_d:
                            st.session_state.logged_in_user = u_d
                            role_map = {
                                "Member Gratis": "3. UI Member Gratis",
                                "Member Premium SKD": "4. UI Member Premium SKD",
                                "Member Premium SKB": "5. UI Member Premium SKB",
                                "Member Gold (SKD & SKB)": "6. UI Member Gold (SKD & SKB)",
                                "Member Operator": "7. UI Member Operator & Admin",
                                "Admin Utama": "7. UI Member Operator & Admin",
                            }
                            st.session_state.active_menu = role_map.get(u_d["role_tier"], "3. UI Member Gratis")
                            st.rerun()

    with tab_reg:
        with st.form("form_registrasi_cpns"):
            r_c1, r_c2 = st.columns(2)
            reg_nik = r_c1.text_input("Nomor Induk Kependudukan (NIK 16 Digit)*:", max_chars=16, placeholder="320101XXXXXXXXXX")
            reg_nama = r_c2.text_input("Nama Lengkap & Gelar*:", placeholder="Contoh: Budi Santoso, S.Kom")
            reg_email = r_c1.text_input("Alamat Email Aktif*:", placeholder="budi.santoso@email.com")
            reg_hp = r_c2.text_input("Nomor WhatsApp:", placeholder="0812XXXXXXXX")
            reg_pw = r_c1.text_input("Buat Kata Sandi*:", type="password")
            reg_instansi = r_c2.text_input("Instansi / Formasi Tujuan:", value="Kementerian / Pemerintah Daerah")
            reg_tier = r_c1.selectbox("Pilih Paket Keanggotaan:", [
                "Member Gratis",
                "Member Premium SKD",
                "Member Premium SKB",
                "Member Gold (SKD & SKB)"
            ])
            reg_dis = r_c2.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", [
                "Umum (100 Menit)",
                "Disabilitas Sensorik Netra (130 Menit)"
            ])
            reg_formasi = r_c1.selectbox("Jenis Formasi:", ["Umum", "KDKMP / KNMP", "Disabilitas", "Cumlaude"])
            reg_tpk = r_c2.number_input("Nilai TPK (Khusus KDKMP/KNMP, isi 0 jika Umum):", min_value=0, max_value=200, value=0)
            reg_skd24 = st.number_input("Skor SKD Tahun Anggaran 2024 (Opsional, isi 0 jika belum ada):", min_value=0, max_value=550, value=0)

            if st.form_submit_button("💾 Daftar & Simpan Permanen ke Database", type="primary", use_container_width=True):
                if len(reg_nik.strip()) != 16 or not reg_nik.strip().isdigit():
                    st.error("NIK wajib terdiri dari tepat 16 digit angka.")
                elif not reg_nama.strip() or not reg_email.strip() or len(reg_pw) < 4:
                    st.error("Nama lengkap, email, dan kata sandi (min. 4 karakter) wajib diisi.")
                else:
                    ok_reg, msg_reg = register_new_user(
                        reg_nik, reg_nama, reg_email, reg_pw, reg_hp, reg_instansi,
                        reg_tier, reg_dis, reg_formasi, reg_tpk, reg_skd24
                    )
                    if ok_reg:
                        st.success(msg_reg)
                    else:
                        st.error(msg_reg)

# ==============================================================================
# 3. UI MEMBER GRATIS (110 SOAL • 100 MENIT • BASIC / STANDARD + MINI 10 SOAL)
# ==============================================================================
elif selected_role.startswith("3."):
    spec_gratis = ROLE_QUOTA_SPEC["Member Gratis"]
    st.title("🎓 Dashboard Member Gratis")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | NIK: `{active_user['nik']}` | {spec_gratis['deskripsi_akses']}")

    conn = get_connection()
    df_hist_free = pd.read_sql_query("SELECT * FROM exam_sessions WHERE user_nik = ? ORDER BY id DESC", conn, params=(active_user["nik"],))
    conn.close()

    g1, g2, g3, g4 = st.columns(4)
    g1.metric("Status Keanggotaan", "Member Gratis", "Level: Basic / Standard")
    g2.metric("Paket SKD Utama", "110 Soal • 100 Menit", "Tingkat Dasar")
    g3.metric("Simulasi Kilat", "10 Soal • 10 Menit", "Latihan Cepat CAT")
    g4.metric("Simulasi Selesai", f"{len(df_hist_free)} Sesi", "Tersimpan di Database")

    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        with st.container(border=True):
            st.success("✅ **TERSEDIA GRATIS — Try Out SKD Dasar #01**")
            st.write("**110 Soal • Durasi 100 Menit** (130 Menit Disabilitas Netra) dengan tingkat soal **Basic / Standard (Dasar)**.")
            if st.button("▶️ Mulai Try Out SKD 110 Soal (100 Menit)", type="primary", use_container_width=True):
                st.session_state.preset_cat_mode = "SKD (110 Soal • 100 Menit)"
                st.session_state.preset_cat_level = "Basic / Standard"
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    with col_f2:
        with st.container(border=True):
            st.info("⚡ **SIMULASI KILAT — Latihan CAT 10 Soal**")
            st.write("**10 Soal Acak • Durasi 10 Menit** (3 TWK, 3 TIU, 4 TKP) tingkat **Basic / Standard** untuk pemanasan cepat.")
            if st.button("⏱️ Mulai Simulasi 10 Soal (10 Menit)", use_container_width=True):
                st.session_state.preset_cat_mode = "Simulasi Kilat (10 Soal • 10 Menit)"
                st.session_state.preset_cat_level = "Basic / Standard"
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    with col_f3:
        with st.container(border=True):
            st.warning("🔒 **UPGRADE PAKET INTERMEDIATE & HOTS/FR**")
            st.write("Buka **5 Try Out Intermediate** (Premium) atau **10 SKD + 5 SKB HOTS & FR** (Member Gold).")
            if st.button("⭐ Lihat Paket Premium & Gold", use_container_width=True):
                st.session_state.active_menu = "2. UI Login & Registrasi Member"
                st.rerun()

    if not df_hist_free.empty:
        st.subheader("📜 Riwayat Simulasi CAT Anda (Live Database)")
        st.dataframe(df_hist_free[["id", "kategori_ujian", "skor_twk", "skor_tiu", "skor_tkp", "status_pg", "rekomendasi_ringkas", "waktu_selesai"]], use_container_width=True, hide_index=True)

# ==============================================================================
# 4. UI MEMBER PREMIUM SKD (5 TRY OUT • 110 SOAL • 100 MENIT • INTERMEDIATE)
# ==============================================================================
elif selected_role.startswith("4."):
    spec_skd = ROLE_QUOTA_SPEC["Member Premium SKD"]
    st.title("📘 Dashboard Member Premium SKD")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | {spec_skd['deskripsi_akses']}")

    conn = get_connection()
    df_skd_hist = pd.read_sql_query("SELECT * FROM exam_sessions WHERE user_nik = ? AND kategori_ujian LIKE 'SKD%' ORDER BY id DESC", conn, params=(active_user["nik"],))
    conn.close()

    # Simulasi Ketentuan Penggunaan Nilai SKD TA 2024 (Diktum F.6 KepmenPANRB 674/2026)
    with st.expander("⚖️ Kalkulator Strategi Diktum F.6: Gunakan Nilai SKD TA 2024 vs Ikut Tes SKD 2026", expanded=True):
        c_s1, c_s2, c_s3 = st.columns([1.2, 1.2, 1.6])
        skor_2024_in = c_s1.number_input("Nilai Kumulatif SKD TA 2024 Anda:", min_value=0, max_value=550, value=int(active_user.get("skor_skd_2024", 432)))
        jenjang_sama = c_s2.checkbox("NIK & Jenjang Pendidikan Sama dengan 2024", value=True)
        memenuhi_pg_26 = c_s2.checkbox("Memenuhi Ambang Batas SKD 2026", value=True)
        if jenjang_sama and memenuhi_pg_26 and skor_2024_in >= 311:
            c_s3.success(f"**Layak Menggunakan Skor SKD 2024 ({skor_2024_in} poin)!** Perhatian (Diktum F.6.b-c): Jika Anda memilih mendaftar ujian SKD 2026, maka nilai SKD 2024 otomatis gugur dan digantikan nilai baru.")
        else:
            c_s3.warning("Anda wajib mengikuti ujian SKD Tahun Anggaran 2026 karena syarat penggunaan nilai periode sebelumnya belum terpenuhi.")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Kuota Paket SKD", "5 Try Out SKD", "110 Soal • 100 Menit")
    k2.metric("Tingkat Kesulitan", "Intermediate", "Menengah (Standar 2026)")
    k3.metric("Ambang Batas TWK / TIU", "65 / 80", "Maks. 150 / 175")
    k4.metric("Ambang Batas TKP", "166 / 225", "Skor Berjenjang 1-5")

    st.subheader("🗂️ Daftar 5 Paket Try Out SKD Intermediate (110 Soal • Durasi 100 Menit)")
    cols_to5 = st.columns(5)
    for idx_to in range(1, 6):
        with cols_to5[idx_to - 1]:
            with st.container(border=True):
                st.markdown(f"**Try Out SKD #{idx_to}**")
                st.caption("110 Soal • 100 Menit\nLevel: `Intermediate`")
                if st.button(f"▶️ Mulai #{idx_to}", key=f"btn_prem_skd_{idx_to}", type="primary", use_container_width=True):
                    st.session_state.preset_cat_mode = "SKD (110 Soal • 100 Menit)"
                    st.session_state.preset_cat_level = "Intermediate"
                    st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                    st.rerun()

    if st.button("⚡ Latihan Simulasi Cepat SKD (10 Soal • 10 Menit • Intermediate)"):
        st.session_state.preset_cat_mode = "Simulasi Kilat (10 Soal • 10 Menit)"
        st.session_state.preset_cat_level = "Intermediate"
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

    if not df_skd_hist.empty:
        st.subheader("📊 Riwayat & Rekomendasi Peningkatan SKD")
        st.dataframe(df_skd_hist[["id", "skor_twk", "skor_tiu", "skor_tkp", "status_pg", "rekomendasi_ringkas", "waktu_selesai"]], use_container_width=True, hide_index=True)

# ==============================================================================
# 5. UI MEMBER PREMIUM SKB (5 TRY OUT • 100 SOAL • 90 MENIT • INTERMEDIATE)
# ==============================================================================
elif selected_role.startswith("5."):
    spec_skb = ROLE_QUOTA_SPEC["Member Premium SKB"]
    st.title("🎯 Dashboard Member Premium SKB")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | {spec_skb['deskripsi_akses']}")

    st.subheader("🗂️ Daftar 5 Paket Try Out SKB Intermediate (100 Soal • Durasi 90 Menit)")
    cols_skb5 = st.columns(5)
    for idx_sb in range(1, 6):
        with cols_skb5[idx_sb - 1]:
            with st.container(border=True):
                st.markdown(f"**Try Out SKB #{idx_sb}**")
                st.caption("100 Soal • 90 Menit\nLevel: `Intermediate`")
                if st.button(f"▶️ Mulai SKB #{idx_sb}", key=f"btn_prem_skb_{idx_sb}", type="primary", use_container_width=True):
                    st.session_state.preset_cat_mode = "SKB (100 Soal • 90 Menit)"
                    st.session_state.preset_cat_level = "Intermediate"
                    st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                    st.rerun()

    with st.container(border=True):
        st.subheader("🧮 Simulator Nilai Akhir SKB & Afirmasi SDM KDKMP / KNMP (Diktum G.4 – G.7)")
        col_b1, col_b2, col_b3 = st.columns(3)
        tipe_skb_sim = col_b1.selectbox("Karakteristik Jabatan (Diktum G.4):", [
            "Non-Hitungan Dominan (100 Soal • Maks. 500)",
            "Dominan Operasi Perhitungan (80 Soal • Maks. 400)"
        ])
        maks_skb_sim = 400 if "80 Soal" in tipe_skb_sim else 500
        skor_skb_mentah = col_b2.slider("Simulasi Skor SKB Murni Anda:", min_value=0, max_value=maks_skb_sim, value=min(415, maks_skb_sim))
        is_kdkmp = col_b3.checkbox("Peserta SDM KDKMP / KNMP", value=(active_user.get("jenis_formasi") == "KDKMP / KNMP"))
        tpk_score_sim = col_b3.number_input("Nilai Tes Potensi Kognitif (TPK):", min_value=0, max_value=200, value=int(active_user.get("nilai_tpk_kdkmp", 132)))

        bonus_afirmasi = (0.10 * maks_skb_sim) if (is_kdkmp and tpk_score_sim >= 120) else 0.0
        nilai_skb_akhir = min(float(maks_skb_sim), float(skor_skb_mentah) + bonus_afirmasi)

        m_skb1, m_skb2, m_skb3 = st.columns(3)
        m_skb1.metric("Skor SKB Murni", f"{skor_skb_mentah} / {maks_skb_sim}")
        m_skb2.metric("Tambahan Afirmasi +10%", f"+{bonus_afirmasi:.0f} poin", "Aktif (TPK ≥ 120)" if bonus_afirmasi > 0 else "Tidak Aktif")
        m_skb3.metric("Nilai Akhir SKB (Diktum G.7)", f"{nilai_skb_akhir:.0f} / {maks_skb_sim}", "Capped Maksimal")

# ==============================================================================
# 6. UI MEMBER GOLD (10 TRY OUT SKD 110 SOAL/100 MNT + 5 TRY OUT SKB 100 SOAL/90 MNT • HOTS & FR)
# ==============================================================================
elif selected_role.startswith("6."):
    spec_gold = ROLE_QUOTA_SPEC["Member Gold (SKD & SKB)"]
    st.markdown(f"""
    <div class="gold-banner">
        <span style="background:#F59E0B; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            👑 COMMAND CENTER MEMBER GOLD VIP — TINGKAT KESULITAN: HOTS & FR (FIELD REPORT)
        </span>
        <h2 style="margin-top:10px; margin-bottom:4px;">Selamat Datang, {active_user['nama_lengkap']}</h2>
        <p style="color:#FDE68A; font-size:0.9rem; margin:0;">
            {spec_gold['deskripsi_akses']}
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_g1, c_g2 = st.columns(2)
    with c_g1:
        with st.container(border=True):
            st.markdown("### 📘 Jalur 1: 10 Paket Try Out SKD HOTS & FR")
            st.write("**110 Soal • Durasi 100 Menit** (TWK Bahasa Indonesia, TIU Induktif, TKP Anti Radikalisme) tingkat soal **HOTS & FR (Tinggi)**.")
            pilih_to_gold_skd = st.selectbox("Pilih Paket SKD Gold (1–10):", [f"Try Out SKD Gold HOTS & FR #{i:02d} (110 Soal • 100 Menit)" for i in range(1, 11)])
            if st.button("▶️ Jalankan Try Out SKD HOTS & FR", type="primary", use_container_width=True):
                st.session_state.preset_cat_mode = "SKD (110 Soal • 100 Menit)"
                st.session_state.preset_cat_level = "HOTS & FR"
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    with c_g2:
        with st.container(border=True):
            st.markdown("### 🎯 Jalur 2: 5 Paket Try Out SKB HOTS & FR")
            st.write("**100 Soal • Durasi 90 Menit** (Kompetensi Bidang Spesialis + Afirmasi KDKMP/KNMP) tingkat soal **HOTS & FR (Tinggi)**.")
            pilih_to_gold_skb = st.selectbox("Pilih Paket SKB Gold (1–5):", [f"Try Out SKB Gold HOTS & FR #{i:02d} (100 Soal • 90 Menit)" for i in range(1, 6)])
            if st.button("▶️ Jalankan Try Out SKB HOTS & FR", use_container_width=True):
                st.session_state.preset_cat_mode = "SKB (100 Soal • 90 Menit)"
                st.session_state.preset_cat_level = "HOTS & FR"
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    if st.button("⚡ Simulasi Kilat Gold (10 Soal HOTS & FR • Durasi 10 Menit)", use_container_width=True):
        st.session_state.preset_cat_mode = "Simulasi Kilat (10 Soal • 10 Menit)"
        st.session_state.preset_cat_level = "HOTS & FR"
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

# ==============================================================================
# 7. UI MEMBER OPERATOR & ADMIN (BANK SOAL, MEMBER, PAKET, BERITA & PENGUMUMAN)
# ==============================================================================
elif selected_role.startswith("7."):
    st.title("🛡️ Panel Admin & Operator Terpadu")
    st.caption("Kelola Bank Soal CAT (Import/Export Excel & CSV, Filter, Edit, Ceklis Massal), Akun Member & Admin, Paket Try Out, serta Berita & Pengumuman. Seluruh perubahan langsung tersimpan permanen di database.")

    tab_soal, tab_member, tab_paket_op, tab_berita_op = st.tabs([
        "📚 Manajemen Bank Soal CAT",
        "👥 Manajemen Member & Admin",
        "📦 Manajemen Paket Try Out",
        "📰 Berita & Pengumuman"
    ])

    with tab_soal:
        st.subheader("1. Unduh Template & Unggah Soal Massal (Excel / CSV)")
        col_t1, col_t2 = st.columns([1, 2])

        with col_t1:
            conn = get_connection()
            df_export = pd.read_sql_query("""
                SELECT kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                       opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                       bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan
                FROM questions
            """, conn)
            conn.close()

            csv_buffer = df_export.head(3).to_csv(index=False).encode("utf-8")
            st.download_button(
                label="⬇️ Unduh Template CSV (.csv)",
                data=csv_buffer,
                file_name="Template_Soal_CPNS_2026.csv",
                mime="text/csv",
                use_container_width=True
            )

            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df_export.head(3).to_excel(writer, index=False, sheet_name="BankSoal2026")
            st.download_button(
                label="⬇️ Unduh Template Excel (.xlsx)",
                data=excel_buffer.getvalue(),
                file_name="Template_Soal_CPNS_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with col_t2:
            uploaded_file = st.file_uploader(
                "Unggah File Bank Soal (.xlsx atau .csv):",
                type=["xlsx", "csv"],
                key="upload_soal_file"
            )
            if uploaded_file is not None:
                try:
                    df_up = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)
                    st.dataframe(df_up.head(5), use_container_width=True)
                    if st.button("💾 Proses & Simpan Semua Soal ke Database", type="primary"):
                        conn = get_connection()
                        cur = conn.cursor()
                        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        inserted = 0
                        for _, row in df_up.iterrows():
                            cur.execute("""
                                INSERT OR REPLACE INTO questions (
                                    kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                                    opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                                    bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at
                                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """, (
                                str(row["kode_soal"]), str(row["jenis_tes"]), str(row["sub_materi"]),
                                str(row["difficulty_level"]), str(row["pertanyaan"]),
                                str(row["opsi_a"]), str(row["opsi_b"]), str(row["opsi_c"]),
                                str(row["opsi_d"]), str(row["opsi_e"]),
                                int(row["bobot_a"]), int(row["bobot_b"]), int(row["bobot_c"]),
                                int(row["bobot_d"]), int(row["bobot_e"]), str(row["pembahasan"]), now
                            ))
                            inserted += 1
                        conn.commit()
                        conn.close()
                        log_activity(active_user["email"], "UPLOAD_BANK_SOAL", f"Mengunggah {inserted} soal dari file {uploaded_file.name}")
                        st.success(f"✅ Berhasil mengimpor {inserted} butir soal ke database!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses file: {e}")

        st.divider()
        st.subheader("2. Tabel Bank Soal (Filter, Pencarian, Edit, Ceklis & Hapus)")

        f1, f2, f3 = st.columns([1, 1, 2])
        filter_tes = f1.selectbox("Filter Jenis Tes:", ["Semua", "TWK", "TIU", "TKP", "SKB"])
        filter_diff = f2.selectbox("Filter Tingkat Kesulitan:", ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"])
        search_soal = f3.text_input("🔍 Cari Kode Soal / Sub-Materi / Redaksi Pertanyaan:", placeholder="Ketik kata kunci...")

        conn = get_connection()
        df_soal = pd.read_sql_query("SELECT * FROM questions ORDER BY id DESC", conn)
        conn.close()

        if filter_tes != "Semua":
            df_soal = df_soal[df_soal["jenis_tes"] == filter_tes]
        if filter_diff != "Semua":
            df_soal = df_soal[df_soal["difficulty_level"] == filter_diff]
        if search_soal.strip():
            q_low = search_soal.lower()
            df_soal = df_soal[
                df_soal["kode_soal"].str.lower().str.contains(q_low) |
                df_soal["sub_materi"].str.lower().str.contains(q_low) |
                df_soal["pertanyaan"].str.lower().str.contains(q_low)
            ]

        ceklis_all_soal = st.checkbox("☑️ Ceklis ALL (Pilih Semua Soal Tampil)", key="check_all_soal")
        df_soal_view = df_soal[["id", "kode_soal", "jenis_tes", "sub_materi", "difficulty_level", "pertanyaan"]].copy()
        df_soal_view.insert(0, "Pilih", ceklis_all_soal)

        edited_soal_df = st.data_editor(
            df_soal_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kode_soal": st.column_config.TextColumn("Kode Soal"),
                "jenis_tes": st.column_config.SelectboxColumn("Jenis Tes", options=["TWK", "TIU", "TKP", "SKB"]),
                "difficulty_level": st.column_config.SelectboxColumn("Tingkatan", options=["Basic / Standard", "Intermediate", "HOTS & FR"]),
            },
            key="editor_bank_soal"
        )

        b_col1, b_col2, _ = st.columns([1.2, 1.2, 2])
        if b_col1.button("✏️ Simpan Perubahan Edit Tabel", use_container_width=True):
            conn = get_connection()
            cur = conn.cursor()
            for _, r in edited_soal_df.iterrows():
                cur.execute("""
                    UPDATE questions
                    SET kode_soal = ?, jenis_tes = ?, sub_materi = ?, difficulty_level = ?, pertanyaan = ?
                    WHERE id = ?
                """, (r["kode_soal"], r["jenis_tes"], r["sub_materi"], r["difficulty_level"], r["pertanyaan"], int(r["id"])))
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_BANK_SOAL", "Memperbarui data butir soal via tabel operator")
            st.success("✅ Perubahan pada tabel bank soal berhasil disimpan permanen!")
            st.rerun()

        selected_soal_ids = edited_soal_df[edited_soal_df["Pilih"] == True]["id"].tolist()
        if b_col2.button(f"🗑️ Hapus Soal Terpilih ({len(selected_soal_ids)})", type="primary", use_container_width=True, disabled=len(selected_soal_ids) == 0):
            conn = get_connection()
            cur = conn.cursor()
            cur.executemany("DELETE FROM questions WHERE id = ?", [(int(i),) for i in selected_soal_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_BANK_SOAL", f"Menghapus {len(selected_soal_ids)} butir soal")
            st.warning(f"🗑️ {len(selected_soal_ids)} butir soal berhasil dihapus dari database.")
            st.rerun()

    with tab_member:
        st.subheader("Tabel Manajemen Member (Filter, Pencarian, Edit, Ceklis & Hapus)")
        mf1, mf2, mf3 = st.columns([1, 1, 2])
        filter_role = mf1.selectbox("Filter Role / Paket:", ["Semua", "Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Member Operator", "Admin Utama"])
        filter_status = mf2.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"])
        search_member = mf3.text_input("🔍 Cari NIK / Nama Lengkap / Email Member:", placeholder="Ketik NIK atau nama...")

        conn = get_connection()
        df_members = pd.read_sql_query("SELECT * FROM users ORDER BY id DESC", conn)
        conn.close()

        if filter_role != "Semua":
            df_members = df_members[df_members["role_tier"] == filter_role]
        if filter_status != "Semua":
            df_members = df_members[df_members["status_akun"] == filter_status]
        if search_member.strip():
            m_low = search_member.lower()
            df_members = df_members[
                df_members["nik"].str.lower().str.contains(m_low) |
                df_members["nama_lengkap"].str.lower().str.contains(m_low) |
                df_members["email"].str.lower().str.contains(m_low)
            ]

        ceklis_all_member = st.checkbox("☑️ Ceklis ALL (Pilih Semua Member Tampil)", key="check_all_member")
        df_member_view = df_members[["id", "nik", "nama_lengkap", "email", "role_tier", "mode_disabilitas", "jenis_formasi", "status_akun"]].copy()
        df_member_view.insert(0, "Pilih", ceklis_all_member)

        edited_member_df = st.data_editor(
            df_member_view,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "role_tier": st.column_config.SelectboxColumn(
                    "Paket / Role Akun",
                    options=["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Member Operator", "Admin Utama"]
                ),
                "mode_disabilitas": st.column_config.SelectboxColumn(
                    "Mode Durasi CAT",
                    options=["Umum (100 Menit)", "Disabilitas Sensorik Netra (130 Menit)"]
                ),
                "status_akun": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_member"
        )

        m_btn1, m_btn2, _ = st.columns([1.2, 1.2, 2])
        if m_btn1.button("✏️ Simpan Perubahan Edit Member", use_container_width=True):
            conn = get_connection()
            cur = conn.cursor()
            for _, r in edited_member_df.iterrows():
                cur.execute("""
                    UPDATE users
                    SET nama_lengkap = ?, role_tier = ?, mode_disabilitas = ?, jenis_formasi = ?, status_akun = ?
                    WHERE id = ?
                """, (r["nama_lengkap"], r["role_tier"], r["mode_disabilitas"], r["jenis_formasi"], r["status_akun"], int(r["id"])))
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_MEMBER", "Memperbarui data/paket member via tabel operator")
            st.success("✅ Data member berhasil diperbarui permanen!")
            st.rerun()

        selected_member_ids = edited_member_df[edited_member_df["Pilih"] == True]["id"].tolist()
        if m_btn2.button(f"🗑️ Hapus Member Terpilih ({len(selected_member_ids)})", type="primary", use_container_width=True, disabled=len(selected_member_ids) == 0):
            conn = get_connection()
            cur = conn.cursor()
            cur.executemany("DELETE FROM users WHERE id = ?", [(int(i),) for i in selected_member_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_MEMBER", f"Menghapus {len(selected_member_ids)} akun member")
            st.warning(f"🗑️ {len(selected_member_ids)} akun member berhasil dihapus dari database.")
            st.rerun()

    with tab_paket_op:
        st.subheader("Manajemen Paket Try Out & Bundling (Tersimpan Permanen ke DB)")
        with st.form("form_tambah_paket"):
            p1, p2, p3 = st.columns(3)
            p_kode = p1.text_input("Kode Paket*:", placeholder="Contoh: PKT-SKD-2026-02")
            p_nama = p2.text_input("Nama Paket Try Out*:", placeholder="Contoh: Try Out Akbar SKD #20")
            p_tier = p3.selectbox("Akses Role Tier*:", ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"])
            p4, p5, p6 = st.columns(3)
            p_kat = p4.selectbox("Kategori Ujian:", ["SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"])
            p_jml = p5.number_input("Jumlah Soal:", min_value=10, max_value=200, value=110)
            p_harga = p6.number_input("Harga Paket (Rp):", min_value=0, max_value=5000000, value=99000, step=5000)
            p_desc = st.text_area("Deskripsi Singkat Paket:", placeholder="Jelaskan keunggulan paket try out ini...")
            if st.form_submit_button("💾 Simpan Paket Baru ke Database", type="primary"):
                if p_kode.strip() and p_nama.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    dur_default = 90 if "SKB" in p_kat else 100
                    conn.execute("""
                        INSERT OR REPLACE INTO packages (
                            kode_paket, nama_paket, kategori_ujian, akses_tier,
                            jumlah_soal, durasi_menit, harga_rp, deskripsi, status_paket, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                    """, (p_kode.strip(), p_nama.strip(), p_kat, p_tier, int(p_jml), dur_default, int(p_harga), p_desc.strip(), now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TAMBAH_PAKET", f"Menyimpan paket {p_kode} ({p_nama})")
                    st.success(f"✅ Paket '{p_nama}' berhasil disimpan ke database!")
                    st.rerun()
                else:
                    st.error("Kode Paket dan Nama Paket wajib diisi.")

        conn = get_connection()
        df_pkt_op = pd.read_sql_query("SELECT id, kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_soal, harga_rp, status_paket FROM packages ORDER BY id DESC", conn)
        conn.close()
        ceklis_all_pkt = st.checkbox("☑️ Ceklis ALL Paket", key="check_all_pkt")
        df_pkt_op.insert(0, "Pilih", ceklis_all_pkt)
        ed_pkt = st.data_editor(
            df_pkt_op,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "status_paket": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_paket_op"
        )
        pk_b1, pk_b2, _ = st.columns([1.2, 1.2, 2])
        if pk_b1.button("✏️ Simpan Edit Paket", use_container_width=True):
            conn = get_connection()
            for _, r in ed_pkt.iterrows():
                conn.execute("UPDATE packages SET nama_paket=?, harga_rp=?, status_paket=? WHERE id=?", (r["nama_paket"], int(r["harga_rp"]), r["status_paket"], int(r["id"])))
            conn.commit()
            conn.close()
            st.success("✅ Perubahan paket tersimpan permanen!")
            st.rerun()
        sel_pkt_ids = ed_pkt[ed_pkt["Pilih"] == True]["id"].tolist()
        if pk_b2.button(f"🗑️ Hapus Paket Terpilih ({len(sel_pkt_ids)})", type="primary", use_container_width=True, disabled=len(sel_pkt_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM packages WHERE id=?", [(int(i),) for i in sel_pkt_ids])
            conn.commit()
            conn.close()
            st.warning(f"🗑️ {len(sel_pkt_ids)} paket berhasil dihapus.")
            st.rerun()

    with tab_berita_op:
        st.subheader("Manajemen Berita & Pengumuman Resmi (Tersimpan Permanen ke DB)")
        with st.form("form_tambah_berita"):
            n1, n2, n3 = st.columns([1, 2, 1])
            n_jenis = n1.selectbox("Jenis Konten:", ["Pengumuman", "Berita"])
            n_judul = n2.text_input("Judul Berita / Pengumuman*:", placeholder="Contoh: Pengumuman Jadwal Try Out Nasional SKD 2026")
            n_prio = n3.selectbox("Prioritas Tampil:", ["Penting", "Normal"])
            n_ringkas = st.text_input("Ringkasan Singkat*:", placeholder="Ringkasan 1 kalimat untuk banner pengumuman...")
            n_isi = st.text_area("Isi Lengkap Berita / Pengumuman*:", placeholder="Tuliskan informasi lengkap untuk peserta...")
            if st.form_submit_button("📢 Terbitkan & Simpan ke Database", type="primary"):
                if n_judul.strip() and n_isi.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT INTO news_announcements (
                            jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, 'Terbit', ?)
                    """, (n_jenis, n_judul.strip(), n_ringkas.strip() or n_judul.strip(), n_isi.strip(), n_prio, active_user["email"], now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TERBIT_BERITA", f"Menerbitkan {n_jenis}: {n_judul}")
                    st.success(f"✅ {n_jenis} berhasil diterbitkan dan langsung tampil di UI Umum!")
                    st.rerun()
                else:
                    st.error("Judul dan Isi Lengkap wajib diisi.")

        conn = get_connection()
        df_news_op = pd.read_sql_query("SELECT id, jenis_konten, judul, prioritas, status_tayang, penulis_email, created_at FROM news_announcements ORDER BY id DESC", conn)
        conn.close()
        ceklis_all_news = st.checkbox("☑️ Ceklis ALL Berita/Pengumuman", key="check_all_news")
        df_news_op.insert(0, "Pilih", ceklis_all_news)
        ed_news = st.data_editor(
            df_news_op,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "status_tayang": st.column_config.SelectboxColumn("Status", options=["Terbit", "Arsip"]),
                "prioritas": st.column_config.SelectboxColumn("Prioritas", options=["Penting", "Normal"]),
            },
            key="editor_news_op"
        )
        nw_b1, nw_b2, _ = st.columns([1.2, 1.2, 2])
        if nw_b1.button("✏️ Simpan Edit Berita/Pengumuman", use_container_width=True):
            conn = get_connection()
            for _, r in ed_news.iterrows():
                conn.execute("UPDATE news_announcements SET judul=?, prioritas=?, status_tayang=? WHERE id=?", (r["judul"], r["prioritas"], r["status_tayang"], int(r["id"])))
            conn.commit()
            conn.close()
            st.success("✅ Perubahan berita/pengumuman tersimpan permanen!")
            st.rerun()
        sel_news_ids = ed_news[ed_news["Pilih"] == True]["id"].tolist()
        if nw_b2.button(f"🗑️ Hapus Konten Terpilih ({len(sel_news_ids)})", type="primary", use_container_width=True, disabled=len(sel_news_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM news_announcements WHERE id=?", [(int(i),) for i in sel_news_ids])
            conn.commit()
            conn.close()
            st.warning(f"🗑️ {len(sel_news_ids)} konten berita/pengumuman berhasil dihapus.")
            st.rerun()

# ==============================================================================
# 8. SIMULASI CAT SISTEM BKN (SOAL & OPSI ACAK RANDOM ANTI-KERJA SAMA)
# ==============================================================================
elif selected_role.startswith("8."):
    st.markdown(f"""
    <div class="bkn-header">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap;">
            <div>
                <span style="background:#FBBF24; color:#082F49; padding:2px 8px; border-radius:4px; font-weight:800; font-size:11px;">
                    COMPUTER ASSISTED TEST (CAT) — STANDAR BKN 2026
                </span>
                <h3 style="margin:6px 0 2px 0;">Simulasi Ujian CAT Anti-Kerja Sama (Soal & Opsi Diacak Otomatis)</h3>
                <span style="font-size:12px; color:#BAE6FD;">Peserta Aktif: <b>{active_user['nama_lengkap'].upper()}</b> (NIK: {active_user['nik']})</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    MODES_CAT_LIST = [
        "SKD (110 Soal • 100 Menit)",
        "Simulasi Kilat (10 Soal • 10 Menit)",
        "SKB (100 Soal • 90 Menit)",
        "SKB Hitungan (80 Soal • 90 Menit)"
    ]
    LEVELS_CAT_LIST = ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"]

    preset_mode = st.session_state.get("preset_cat_mode", MODES_CAT_LIST[0])
    preset_lvl = st.session_state.get("preset_cat_level", "Semua")

    c_top0, c_top_lvl, c_top1, c_top2, c_top3 = st.columns([1.25, 1.05, 1.25, 0.95, 1.05])
    skema_ujian_cat = c_top0.selectbox(
        "Skema & Durasi CAT:",
        MODES_CAT_LIST,
        index=MODES_CAT_LIST.index(preset_mode) if preset_mode in MODES_CAT_LIST else 0
    )
    level_ujian_cat = c_top_lvl.selectbox(
        "Tingkat Soal:",
        LEVELS_CAT_LIST,
        index=LEVELS_CAT_LIST.index(preset_lvl) if preset_lvl in LEVELS_CAT_LIST else 0
    )
    default_dis_idx = 1 if "130" in active_user.get("mode_disabilitas", "") else 0
    mode_waktu = c_top1.selectbox(
        "Mode Peserta (Diktum F.2 & G.3):",
        ["Reguler (100m SKD / 90m SKB / 10m Mini)", "Disabilitas Sensorik Netra (130m SKD / 120m SKB)"],
        index=default_dis_idx
    )

    if "Simulasi Kilat" in skema_ujian_cat:
        jenis_paket_cat = "SKD_MINI_10"
        limit_butir = 10
        durasi_detik = 10 * 60
    elif "SKB Hitungan" in skema_ujian_cat:
        jenis_paket_cat = "SKB"
        limit_butir = 80
        durasi_detik = (120 if "Disabilitas" in mode_waktu else 90) * 60
    elif "SKB" in skema_ujian_cat:
        jenis_paket_cat = "SKB"
        limit_butir = 100
        durasi_detik = (120 if "Disabilitas" in mode_waktu else 90) * 60
    else:
        jenis_paket_cat = "SKD"
        limit_butir = 110
        durasi_detik = (130 if "Disabilitas" in mode_waktu else 100) * 60

    session_key_sig = f"{skema_ujian_cat}::{level_ujian_cat}"
    if ("cat_session_seed" not in st.session_state) or (st.session_state.get("cat_mode_active") != session_key_sig):
        st.session_state.cat_mode_active = session_key_sig
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(
            jenis_paket_cat,
            st.session_state.cat_session_seed,
            limit_soal=limit_butir,
            target_difficulty=level_ujian_cat
        )
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)

    if c_top2.button("🔀 Acak Ulang Soal", use_container_width=True):
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(
            jenis_paket_cat,
            st.session_state.cat_session_seed,
            limit_soal=limit_butir,
            target_difficulty=level_ujian_cat
        )
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)
        st.rerun()

    if c_top3.button("🏁 Selesai Ujian & Simpan", type="primary", use_container_width=True):
        st.session_state.cat_finished = True

    questions = st.session_state.cat_questions
    total_q = len(questions)
    answered_q = len(st.session_state.cat_answers)
    unanswered_q = total_q - answered_q

    elapsed = int(time.time() - st.session_state.cat_start_time)
    rem = max(0, durasi_detik - elapsed)
    mins, secs = divmod(rem, 60)
    hrs, mins = divmod(mins, 60)

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Jumlah Soal Aktif", f"{total_q} Butir", f"Target Paket: {limit_butir} Soal")
    s2.metric("Sudah Dijawab (Hijau)", f"{answered_q} Soal")
    s3.metric("Belum Dijawab (Merah)", f"{unanswered_q} Soal")
    s4.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    if st.session_state.cat_finished:
        q_times = st.session_state.get("cat_question_times", {})
        if jenis_paket_cat in ("SKD", "SKD_MINI_10"):
            res = hitung_hasil_skd(questions, st.session_state.cat_answers, q_times)
            save_twk = res["proj_twk"] if res["is_sample_mode"] else res["twk"]
            save_tiu = res["proj_tiu"] if res["is_sample_mode"] else res["tiu"]
            save_tkp = res["proj_tkp"] if res["is_sample_mode"] else res["tkp"]

            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], skema_ujian_cat,
                    twk=save_twk, tiu=save_tiu, tkp=save_tkp,
                    status_pg=res["status_pg"],
                    rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                    detail_jawaban=res["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")

            if res["is_sample_mode"]:
                st.info(f"ℹ️ **Mode Kalibrasi ({total_q} Butir Soal):** Menampilkan skor mentah sekaligus proyeksi skala penuh 110 soal (550 poin) sesuai KepmenPANRB 674/2026.")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Skor Proyeksi SKD (110 Soal)", f"{res['proj_total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{save_twk} / 150", f"Mentah: {res['twk']}")
            r3.metric("TIU (PG: 80)", f"{save_tiu} / 175", f"Mentah: {res['tiu']}")
            r4.metric("TKP (PG: 166)", f"{save_tkp} / 225", f"Mentah: {res['tkp']}")
            diag_data = res
        else:
            is_afirmasi = (active_user.get("jenis_formasi") == "KDKMP / KNMP")
            tpk_val = int(active_user.get("nilai_tpk_kdkmp", 0))
            tipe_jab_kode = "HITUNGAN_80" if limit_butir == 80 else "NON_HITUNGAN_100"
            res_skb = hitung_hasil_skb(questions, st.session_state.cat_answers, tipe_jab_kode, is_kdkmp_knmp=is_afirmasi, nilai_tpk=tpk_val, question_times=q_times)
            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], skema_ujian_cat,
                    skb_murni=res_skb["skor_murni"], skb_akhir=res_skb["skor_akhir"],
                    status_pg="TERSIMPAN",
                    rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                    detail_jawaban=res_skb["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")
            r_sb1, r_sb2, r_sb3, r_sb4 = st.columns(4)
            r_sb1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r_sb2.metric("Afirmasi KDKMP/KNMP", f"+{res_skb['tambahan_afirmasi']:.0f} pts")
            r_sb3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}")
            r_sb4.metric("Status", "TERSIMPAN", f"Sesi #{sid}")
            diag_data = res_skb

        # ANALISIS DIAGNOSTIK MENDALAM & REKOMENDASI PENINGKATAN PENGETAHUAN
        st.divider()
        st.subheader("🧠 Analisis Diagnostik Mendalam & Rekomendasi Peningkatan Pengetahuan")
        tab_rek, tab_grafik, tab_lvl, tab_bhs = st.tabs([
            "🎯 Prioritas Materi yang Perlu Ditingkatkan",
            "📊 Grafik Penguasaan Sub-Materi",
            "🎚️ Analisis Tingkat Kesulitan & Kecepatan",
            "📖 Kunci Jawaban & Pembahasan Resmi"
        ])

        with tab_rek:
            rekom_items = diag_data.get("rekomendasi_list", [])
            if not rekom_items:
                st.success("🏆 **Luar Biasa!** Seluruh sub-materi yang diujikan telah mencapai tingkat penguasaan >= 80% dengan kecepatan waktu ideal.")
            else:
                st.warning(f"Ditemukan **{len(rekom_items)} bidang sub-materi** yang direkomendasikan untuk ditingkatkan berdasarkan akurasi skor dan durasi pengerjaan:")
                for rk in rekom_items:
                    card_cls = "rekom-card" if "TINGGI" in rk["prioritas"] else "rekom-card rekom-card-med"
                    st.markdown(f"""
                    <div class="{card_cls}">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <strong style="color:#0F172A; font-size:0.95rem;">📌 {rk['bidang']}</strong>
                            <span style="background:#FEE2E2; color:#991B1B; padding:2px 10px; border-radius:12px; font-size:11px; font-weight:700;">
                                {rk['prioritas']} • Penguasaan: {rk['penguasaan_persen']}% ({rk['avg_detik']} dtk/soal)
                            </span>
                        </div>
                        <p style="font-size:0.82rem; color:#475569; margin:6px 0;"><b>Indikator KepmenPANRB 674/2026:</b> {rk['fokus_peningkatan']}</p>
                        <p style="font-size:0.84rem; color:#0F2942; margin:0;"><b>Rekomendasi Belajar:</b> {rk['saran_aksi']}</p>
                    </div>
                    """, unsafe_allow_html=True)

        with tab_grafik:
            df_sub_diag = pd.DataFrame(diag_data["ringkasan_submateri"])
            if not df_sub_diag.empty:
                st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
                if not st.session_state.low_bandwidth_mode:
                    fig_diag = px.bar(
                        df_sub_diag,
                        x="Penguasaan (%)",
                        y="Sub-Materi",
                        orientation="h",
                        color="Status",
                        title="Persentase Penguasaan per Sub-Materi (%)",
                        range_x=[0, 100]
                    )
                    st.plotly_chart(fig_diag, use_container_width=True)

                    if len(df_sub_diag) >= 3:
                        fig_radar = px.line_polar(
                            df_sub_diag,
                            r="Penguasaan (%)",
                            theta="Sub-Materi",
                            line_close=True,
                            range_r=[0, 100],
                            title="Peta Radar Keseimbangan Kompetensi ASN 2026"
                        )
                        fig_radar.update_traces(fill="toself")
                        st.plotly_chart(fig_radar, use_container_width=True)

        with tab_lvl:
            lvl_rows = []
            for lvl_name, st_l in diag_data["level_stats"].items():
                if st_l["jumlah_soal"] > 0:
                    akurasi = round((st_l["skor"] / st_l["maks"]) * 100, 1)
                    avg_w = round(st_l["total_detik"] / st_l["jumlah_soal"], 1)
                    lvl_rows.append({
                        "Tingkatan Soal": lvl_name,
                        "Jumlah Butir": st_l["jumlah_soal"],
                        "Skor Diperoleh": f"{st_l['skor']} / {st_l['maks']}",
                        "Akurasi (%)": akurasi,
                        "Rata-rata Waktu (dtk/soal)": avg_w
                    })
            if lvl_rows:
                df_lvl = pd.DataFrame(lvl_rows)
                st.dataframe(df_lvl, use_container_width=True, hide_index=True)
                st.caption("Standar Ideal CAT BKN: 100 menit untuk 110 soal = maksimal 54,5 detik per butir soal. Jika akurasi pada level 'HOTS & FR' < 70%, perbanyak latihan soal penalaran analitis dan studi kasus.")

        with tab_bhs:
            for q in questions:
                ans_lbl = st.session_state.cat_answers.get(q["no"], "Tidak Dijawab")
                pts_now = int(q["options"][ans_lbl]["score"]) if (ans_lbl in q["options"]) else 0
                st.markdown(f"**No. {q['no']} [{q['jenis_tes']} — {q['sub_materi']}]** • Level: `{q['difficulty_level']}` • Skor Anda: **{pts_now}/5**")
                st.write(q["pertanyaan"])
                st.caption(f"Jawaban Anda: **{ans_lbl}** | Pembahasan Resmi: {q['pembahasan']}")
                st.divider()
    else:
        col_left, col_right = st.columns([2.2, 1])
        idx = st.session_state.cat_current_idx
        curr_q = questions[idx]

        def _catat_durasi_butir(q_no):
            dur = max(1, int(time.time() - st.session_state.get("cat_q_enter_time", time.time())))
            st.session_state.cat_question_times[q_no] = st.session_state.cat_question_times.get(q_no, 0) + dur
            st.session_state.cat_q_enter_time = time.time()

        with col_left:
            with st.container(border=True):
                st.markdown(f"**Soal No. {curr_q['no']} dari {total_q}** • `{curr_q['jenis_tes']} — {curr_q['sub_materi']}` • Level: **{curr_q['difficulty_level']}**")
                st.divider()
                st.write(curr_q["pertanyaan"])

                opts_labels = ["A", "B", "C", "D", "E"]
                opts_display = [f"{lbl}. {curr_q['options'][lbl]['text']}" for lbl in opts_labels]
                saved_ans = st.session_state.cat_answers.get(curr_q["no"])
                saved_idx = opts_labels.index(saved_ans) if saved_ans in opts_labels else None

                choice = st.radio(
                    "Pilih Jawaban Anda:",
                    opts_display,
                    index=saved_idx,
                    key=f"radio_q_{curr_q['no']}"
                )

                btn1, btn2, btn3 = st.columns([1, 1.3, 1.1])
                if btn1.button("⬅️ Sebelumnya", use_container_width=True, disabled=idx == 0):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx -= 1
                    st.rerun()

                if btn2.button("💾 Simpan dan Lanjutkan", type="primary", use_container_width=True):
                    if choice:
                        _catat_durasi_butir(curr_q["no"])
                        chosen_letter = choice.split(".")[0]
                        st.session_state.cat_answers[curr_q["no"]] = chosen_letter
                        # Auto-backup jawaban sementara ke DB (anti-putus koneksi)
                        save_cat_draft_db(active_user["nik"], json.dumps({
                            "mode": jenis_paket_cat,
                            "seed": st.session_state.cat_session_seed,
                            "answers": st.session_state.cat_answers
                        }))
                        if idx < total_q - 1:
                            st.session_state.cat_current_idx += 1
                        st.rerun()
                    else:
                        st.warning("Silakan pilih salah satu opsi A–E terlebih dahulu.")

                if btn3.button("⏭️ Lewatkan Soal Ini", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    if idx < total_q - 1:
                        st.session_state.cat_current_idx += 1
                        st.rerun()

        with col_right:
            st.markdown("#### Navigasi Nomor Soal")
            st.caption("🟩 Hijau = Sudah Dijawab | 🟥 Merah = Belum Dijawab")
            grid_cols = st.columns(5)
            for i, q_item in enumerate(questions):
                q_no = q_item["no"]
                is_ans = q_no in st.session_state.cat_answers
                label_btn = f"🟩 {q_no}" if is_ans else f"🟥 {q_no}"
                if grid_cols[i % 5].button(label_btn, key=f"nav_{q_no}", use_container_width=True):
                    _catat_durasi_butir(curr_q["no"])
                    st.session_state.cat_current_idx = i
                    st.rerun()

# ==============================================================================
# 9. SKEMA DATABASE ERD, AUDIT LOG & PANDUAN UPLOAD GITHUB/STREAMLIT
# ==============================================================================
elif selected_role.startswith("9."):
    st.title("🗄️ Arsitektur Skema Database Inti (ERD), Audit Log & Panduan Deployment")
    st.caption("Memastikan seluruh transaksi registrasi, login, bank soal, dan hasil CAT tersimpan permanen di database.")

    tab_erd_sql, tab_audit, tab_panduan = st.tabs([
        "📐 Skema SQL ERD & Tingkat Soal",
        "📜 Log Aktivitas Database (Live Audit Trail)",
        "🚀 Panduan Upload GitHub & Share Streamlit"
    ])

    with tab_erd_sql:
        col_e1, col_e2, col_e3 = st.columns(3)
        for col_box, (lvl_key, lvl_val) in zip([col_e1, col_e2, col_e3], DIFFICULTY_LEVELS.items()):
            with col_box:
                st.markdown(f"### `{lvl_val['kode']}`")
                st.write(f"**{lvl_val['label']}**")
                st.caption(lvl_val["deskripsi"])
                st.info(f"Akses Tier: {', '.join(lvl_val['akses_tier'])}")

        with open("docs/schema_erd_2026.sql", "r", encoding="utf-8") as f:
            sql_text = f.read()
        st.code(sql_text, language="sql")

    with tab_audit:
        conn = get_connection()
        df_logs = pd.read_sql_query("SELECT id, actor_email, aksi, detail, created_at FROM audit_logs ORDER BY id DESC LIMIT 100", conn)
        conn.close()
        st.dataframe(df_logs, use_container_width=True, hide_index=True)

    with tab_panduan:
        if os.path.exists("PANDUAN_UPLOAD_GITHUB_STREAMLIT.md"):
            with open("PANDUAN_UPLOAD_GITHUB_STREAMLIT.md", "r", encoding="utf-8") as f:
                st.markdown(f.read())
        else:
            st.info("Panduan tersedia di file PANDUAN_UPLOAD_GITHUB_STREAMLIT.md.")
