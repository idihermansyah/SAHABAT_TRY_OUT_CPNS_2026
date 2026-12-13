import streamlit as st
import pandas as pd
import plotly.express as px
import io
import json
import time
from datetime import datetime
from config_regulasi import KEPMENPANRB_2026, DIFFICULTY_LEVELS, ALL_SUB_MATERI_LIST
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
# CUSTOM CSS SUPER ELEGAN, RESPONSIF & OPTIMASI JARINGAN LEMAH
# ==============================================================================
st.markdown("""
<style>
    html, body, [class*="css"] {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Inter, sans-serif;
    }
    .hero-banner {
        background: linear-gradient(135deg, #0A192F 0%, #172A45 65%, #1E3A8A 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        border-bottom: 4px solid #F59E0B;
        box-shadow: 0 8px 20px -5px rgba(10, 25, 47, 0.22);
        margin-bottom: 1.2rem;
    }
    .gold-banner {
        background: linear-gradient(135deg, #0A192F 0%, #291D0A 60%, #78350F 100%);
        padding: 1.8rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        border: 1px solid #F59E0B;
        box-shadow: 0 10px 24px -5px rgba(120, 53, 15, 0.30);
        margin-bottom: 1.2rem;
    }
    .bkn-header {
        background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
        color: white;
        padding: 0.9rem 1.3rem;
        border-radius: 10px;
        border-bottom: 4px solid #FBBF24;
        margin-bottom: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# MANAJEMEN SESI AUTENTIKASI PENGGUNA (TERHUBUNG LANGSUNG KE DATABASE)
# ==============================================================================
if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

ROLE_MENU_LIST = [
    "1. UI Umum (Landing Page & Kisi-Kisi)",
    "2. UI Login & Registrasi Member",
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)",
    "7. UI Member Operator (CRUD & Upload)",
    "8. Simulasi CAT Sistem BKN (Acak Random)",
    "9. Skema Database ERD & Audit Log"
]

ROLE_TO_MENU_MAP = {
    "Member Gratis": "3. UI Member Gratis",
    "Member Premium SKD": "4. UI Member Premium SKD",
    "Member Premium SKB": "5. UI Member Premium SKB",
    "Member Gold (SKD & SKB)": "6. UI Member Gold (SKD & SKB)",
    "Member Operator": "7. UI Member Operator (CRUD & Upload)",
    "Admin Utama": "7. UI Member Operator (CRUD & Upload)",
}

with st.sidebar:
    st.markdown("### 🏛️ Sahabat Try Out CPNS")
    st.caption("Standar KepmenPANRB No. 674 Tahun 2026")

    # Mode Hemat Kuota / Jaringan Kurang Stabil
    low_bandwidth_mode = st.toggle(
        "📶 Mode Jaringan Kurang Stabil (Hemat Data)",
        value=False,
        help="Menggunakan tabel ringan tanpa grafik berat agar tetap cepat diakses di daerah sinyal 3G/lemah, serta mengaktifkan auto-backup jawaban CAT."
    )
    st.divider()

    # Status Login Aktif di Sidebar
    if st.session_state.logged_in_user:
        u = st.session_state.logged_in_user
        st.success(f"👤 **{u['nama_lengkap']}**\nNIK: `{u['nik']}`\nPaket: **{u['role_tier']}**")
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            log_activity(u["email"], "LOGOUT", "Pengguna keluar dari sesi aplikasi")
            st.session_state.logged_in_user = None
            st.session_state.active_menu = "2. UI Login & Registrasi Member"
            st.rerun()
    else:
        st.warning("🔓 **Mode Pratinjau (Belum Login)**\nMasuk atau daftar di menu **2. UI Login & Registrasi** agar progres tersimpan ke akun Anda.")

    st.divider()
    default_menu = st.session_state.get("active_menu", ROLE_MENU_LIST[0])
    default_idx = ROLE_MENU_LIST.index(default_menu) if default_menu in ROLE_MENU_LIST else 0

    selected_role = st.selectbox(
        "Navigasi Antarmuka Pengguna (UI):",
        ROLE_MENU_LIST,
        index=default_idx
    )
    st.session_state.active_menu = selected_role

    st.divider()
    st.info(
        "**Ketentuan KepmenPANRB 674/2026:**\n"
        "- **SKD:** 110 Soal (TWK 30, TIU 35, TKP 45)\n"
        "- **Durasi SKD:** 100 Menit (Umum) / 130 Menit (Disabilitas Netra)\n"
        "- **SKB:** 80 Soal (Hitungan) / 100 Soal (Non-Hitungan)\n"
        "- **Durasi SKB:** 90 Menit (Umum) / 120 Menit (Disabilitas Netra)"
    )

# Helper identitas peserta aktif (menggunakan akun login jika tersedia, atau fallback demo)
active_user = st.session_state.logged_in_user or {
    "nik": "3201011508980001",
    "nama_lengkap": "Rizky Pratama, S.Kom (Mode Demo)",
    "email": "rizky.gold@sahabatcpns.id",
    "role_tier": "Member Gold (SKD & SKB)",
    "mode_disabilitas": "Umum (100 Menit)",
    "jenis_formasi": "Umum",
    "nilai_tpk_kdkmp": 132,
    "skor_skd_2024": 432,
    "instansi_tujuan": "Kementerian Keuangan"
}

# ==============================================================================
# 1. UI UMUM (LANDING PAGE & MATRIKS KISI-KISI 2026)
# ==============================================================================
if selected_role.startswith("1."):
    st.markdown("""
    <div class="hero-banner">
        <span style="background:#F59E0B; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            RESMI SESUAI KEPMENPANRB NOMOR 674 TAHUN 2026
        </span>
        <h1 style="margin-top:12px; margin-bottom:8px; font-size:2rem;">
            Platform Simulasi CAT BKN Terpercaya untuk Calon ASN 2026
        </h1>
        <p style="color:#CBD5E1; font-size:0.95rem; max-width:820px;">
            Dilengkapi autentikasi akun peserta persisten, pengacakan butir soal dan opsi jawaban otomatis (Anti-Kerja Sama),
            pemetaan sub-materi terbaru <b>TWK Bahasa Indonesia</b>, <b>TIU Penalaran Induktif</b>, serta kalkulator afirmasi <b>+10% SDM KDKMP/KNMP</b>.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_cta1, c_cta2, _ = st.columns([1.2, 1.2, 2])
    if c_cta1.button("🔐 Masuk / Daftar Akun Baru", type="primary", use_container_width=True):
        st.session_state.active_menu = "2. UI Login & Registrasi Member"
        st.rerun()
    if c_cta2.button("🖥️ Coba Simulasi CAT BKN", use_container_width=True):
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

    conn = get_connection()
    total_users_db = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    total_soal_db = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    total_paket_db = conn.execute("SELECT COUNT(*) FROM packages WHERE status_paket='Aktif'").fetchone()[0]
    df_news_public = pd.read_sql_query("SELECT * FROM news_announcements WHERE status_tayang='Terbit' ORDER BY id DESC LIMIT 5", conn)
    df_packages_public = pd.read_sql_query("SELECT * FROM packages WHERE status_paket='Aktif' ORDER BY harga_rp ASC", conn)
    conn.close()

    # Tampilkan Pengumuman Penting dari Database (Jika Ada)
    for _, ann in df_news_public[df_news_public["prioritas"] == "Penting"].iterrows():
        st.info(f"📢 **{ann['jenis_konten'].upper()}: {ann['judul']}** — {ann['ringkasan']}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Peserta & Admin (Live DB)", f"{total_users_db} Akun", "Tersimpan Permanen")
    c2.metric("Tingkat Kelulusan PG", "89,4%", "+4,2% vs 2024")
    c3.metric("Bank Soal Aktif (Live DB)", f"{total_soal_db} Butir", "Basic • Inter • HOTS")
    c4.metric("Paket Try Out Aktif", f"{total_paket_db} Paket", "Standar CAT BKN")

    st.subheader("📚 Struktur Materi SKD, Paket & Berita Resmi (Live Database)")
    tab_kisi, tab_level, tab_paket, tab_berita = st.tabs([
        "Kisi-Kisi SKD & SKB 2026",
        "3 Tingkatan Kesulitan Soal",
        "Katalog Paket Try Out (Live DB)",
        "Berita & Pengumuman Terbaru"
    ])

    with tab_kisi:
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            twk_info = KEPMENPANRB_2026["skd"]["komponen"]["TWK"]
            st.markdown(f"#### 🇮🇩 TWK ({twk_info['jumlah_soal']} Soal • Maks. {twk_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(twk_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {twk_info['ambang_batas_umum']} | Benar = 5, Salah/Kosong = 0.")

        with col_b:
            tiu_info = KEPMENPANRB_2026["skd"]["komponen"]["TIU"]
            st.markdown(f"#### 🧠 TIU ({tiu_info['jumlah_soal']} Soal • Maks. {tiu_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(tiu_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {tiu_info['ambang_batas_umum']} | Benar = 5, Salah/Kosong = 0.")

        with col_c:
            tkp_info = KEPMENPANRB_2026["skd"]["komponen"]["TKP"]
            st.markdown(f"#### 🤝 TKP ({tkp_info['jumlah_soal']} Soal • Maks. {tkp_info['nilai_maksimal']})")
            for idx, (sub, desc) in enumerate(tkp_info["sub_materi"].items(), 1):
                st.markdown(f"**{idx}. {sub}:** {desc}")
            st.caption(f"Ambang Batas Umum: {tkp_info['ambang_batas_umum']} | Skor 1 s.d. 5, Tidak Menjawab = 0.")

    with tab_level:
        l1, l2, l3 = st.columns(3)
        with l1:
            d1 = DIFFICULTY_LEVELS["Basic / Standard"]
            st.success(f"**1. {d1['label']}**")
            st.write(d1["deskripsi"])
        with l2:
            d2 = DIFFICULTY_LEVELS["Intermediate"]
            st.warning(f"**2. {d2['label']}**")
            st.write(d2["deskripsi"])
        with l3:
            d3 = DIFFICULTY_LEVELS["HOTS & FR"]
            st.error(f"**3. {d3['label']}**")
            st.write(d3["deskripsi"])

    with tab_paket:
        if not df_packages_public.empty:
            cols_pkt = st.columns(min(4, len(df_packages_public)))
            for idx_p, (_, p_row) in enumerate(df_packages_public.iterrows()):
                with cols_pkt[idx_p % len(cols_pkt)]:
                    with st.container(border=True):
                        harga_txt = "GRATIS" if int(p_row["harga_rp"]) == 0 else f"Rp {int(p_row['harga_rp']):,}".replace(",", ".")
                        st.markdown(f"**{p_row['nama_paket']}**")
                        st.caption(f"Tier: `{p_row['akses_tier']}` • {p_row['jumlah_soal']} Soal ({p_row['durasi_menit']} mnt)")
                        st.markdown(f"### {harga_txt}")
                        st.write(p_row["deskripsi"])
        else:
            st.info("Belum ada paket aktif.")

    with tab_berita:
        if not df_news_public.empty:
            for _, n_row in df_news_public.iterrows():
                with st.container(border=True):
                    st.markdown(f"**[{n_row['jenis_konten']}] {n_row['judul']}** • *{n_row['created_at']}*")
                    st.write(n_row["isi_lengkap"])
        else:
            st.info("Belum ada berita atau pengumuman yang diterbitkan.")

# ==============================================================================
# 2. UI LOGIN & REGISTRASI MEMBER (TERSIMPAN PERMANEN KE DATABASE SQLITE)
# ==============================================================================
elif selected_role.startswith("2."):
    st.title("🔐 Autentikasi & Pendaftaran Peserta CPNS 2026")
    st.caption("Seluruh data pendaftaran dan aktivitas masuk tersimpan secara permanen di database sistem (`users` & `audit_logs`).")

    tab_login, tab_reg, tab_demo = st.tabs([
        "🔑 Masuk (Login Akun)",
        "📝 Registrasi Peserta Baru",
        "⚡ Akun Uji Coba Cepat (1-Klik)"
    ])

    with tab_login:
        with st.form("form_login_member"):
            st.subheader("Masuk ke Dashboard Belajar & CAT BKN")
            l_ident = st.text_input("Email atau NIK (16 Digit)*:", placeholder="Contoh: rizky.gold@sahabatcpns.id")
            l_pass = st.text_input("Kata Sandi*:", type="password", placeholder="Masukkan kata sandi Anda (default demo: 123456)")
            submit_login = st.form_submit_button("🔓 Masuk ke Sistem", type="primary", use_container_width=True)

            if submit_login:
                if not l_ident.strip() or not l_pass.strip():
                    st.error("Mohon isi Email/NIK dan Kata Sandi.")
                else:
                    ok, res = authenticate_user(l_ident, l_pass)
                    if ok:
                        st.session_state.logged_in_user = res
                        target_menu = ROLE_TO_MENU_MAP.get(res["role_tier"], "3. UI Member Gratis")
                        st.session_state.active_menu = target_menu
                        st.success(f"Selamat datang kembali, **{res['nama_lengkap']}** ({res['role_tier']})!")
                        st.rerun()
                    else:
                        st.error(res)

    with tab_reg:
        with st.form("form_registrasi_member"):
            st.subheader("Formulir Pendaftaran Calon ASN 2026")
            r1, r2 = st.columns(2)
            reg_nik = r1.text_input("NIK (16 Digit KTP)*:", max_chars=16, placeholder="Contoh: 3201011508980009")
            reg_nama = r2.text_input("Nama Lengkap & Gelar*:", placeholder="Contoh: Budi Santoso, S.Kom")

            r3, r4 = st.columns(2)
            reg_email = r3.text_input("Alamat Email Aktif*:", placeholder="budi.cpns2026@email.com")
            reg_hp = r4.text_input("Nomor WhatsApp / HP:", placeholder="0812xxxxxxxx")

            r5, r6 = st.columns(2)
            reg_pass = r5.text_input("Buat Kata Sandi*:", type="password")
            reg_instansi = r6.text_input("Instansi / Formasi Tujuan:", value="Kementerian / Pemerintah Daerah")

            r7, r8, r9 = st.columns(3)
            reg_tier = r7.selectbox("Pilih Paket Keanggotaan:", [
                "Member Gratis",
                "Member Premium SKD",
                "Member Premium SKB",
                "Member Gold (SKD & SKB)"
            ])
            reg_dis = r8.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", [
                "Umum (100 Menit)",
                "Disabilitas Sensorik Netra (130 Menit)"
            ])
            reg_formasi = r9.selectbox("Jenis Penetapan Formasi:", [
                "Umum",
                "Disabilitas",
                "KDKMP / KNMP"
            ])

            r10, r11 = st.columns(2)
            reg_tpk = r10.number_input("Nilai TPK (Khusus Pelamar KDKMP/KNMP, Syarat Afirmasi ≥ 120):", min_value=0, max_value=200, value=0)
            reg_skd24 = r11.number_input("Skor SKD TA 2024 (Opsional - Diktum F.6):", min_value=0, max_value=550, value=0)

            submit_reg = st.form_submit_button("✅ Daftar & Simpan Akun ke Database", type="primary", use_container_width=True)
            if submit_reg:
                if len(reg_nik.strip()) < 8 or not reg_nama.strip() or not reg_email.strip() or len(reg_pass.strip()) < 4:
                    st.error("Pastikan NIK, Nama Lengkap, Email, dan Kata Sandi (minimal 4 karakter) telah diisi dengan benar.")
                else:
                    ok, msg = register_new_user(
                        reg_nik, reg_nama, reg_email, reg_pass, reg_hp, reg_instansi,
                        reg_tier, reg_dis, reg_formasi, reg_tpk, reg_skd24
                    )
                    if ok:
                        st.success(msg)
                    else:
                        st.error(msg)

    with tab_demo:
        st.info("Klik salah satu akun di bawah ini untuk langsung masuk menggunakan data asli dari database SQLite (Kata sandi default: `123456`):")
        conn = get_connection()
        df_demo_users = pd.read_sql_query("SELECT nik, nama_lengkap, email, role_tier, mode_disabilitas, jenis_formasi FROM users LIMIT 6", conn)
        conn.close()
        for _, row_u in df_demo_users.iterrows():
            c_d1, c_d2 = st.columns([3, 1])
            c_d1.markdown(f"**{row_u['nama_lengkap']}** (`{row_u['role_tier']}`) — Email: `{row_u['email']}` | Formasi: `{row_u['jenis_formasi']}`")
            if c_d2.button(f"Masuk sebagai {row_u['role_tier'].split()[1]}", key=f"quick_{row_u['nik']}", use_container_width=True):
                ok, res = authenticate_user(row_u["email"], "123456")
                if ok:
                    st.session_state.logged_in_user = res
                    st.session_state.active_menu = ROLE_TO_MENU_MAP.get(res["role_tier"], "3. UI Member Gratis")
                    st.rerun()

# ==============================================================================
# 3. UI MEMBER GRATIS (FREEMIUM DASHBOARD)
# ==============================================================================
elif selected_role.startswith("3."):
    st.title("🎓 Dashboard Member Gratis")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | NIK: `{active_user['nik']}` | Mode Waktu: `{active_user['mode_disabilitas']}`")

    conn = get_connection()
    df_hist_free = pd.read_sql_query("SELECT * FROM exam_sessions WHERE user_nik = ? ORDER BY id DESC", conn, params=(active_user["nik"],))
    conn.close()

    g1, g2, g3 = st.columns(3)
    g1.metric("Status Keanggotaan", "Member Gratis", "Akses Soal Basic / Standard")
    g2.metric("Simulasi Selesai", f"{len(df_hist_free)} Sesi", "Tersimpan di Database")
    g3.metric("Skor Terbaik", f"{int(df_hist_free['skor_twk'].max() + df_hist_free['skor_tiu'].max() + df_hist_free['skor_tkp'].max()) if not df_hist_free.empty else 0} / 550")

    col_f1, col_f2 = st.columns(2)
    with col_f1:
        with st.container(border=True):
            st.success("✅ **TERSEDIA GRATIS — Try Out Nasional SKD Dasar #01**")
            st.write("Simulasi pengenalan CAT BKN 110 soal (TWK 30, TIU 35, TKP 45) lengkap dengan timer otomatis & pengacakan soal.")
            if st.button("▶️ Mulai Simulasi CAT Gratis", type="primary", use_container_width=True):
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    with col_f2:
        with st.container(border=True):
            st.warning("🔒 **PAKET PREMIUM & GOLD — 35+ Try Out HOTS & FR + SKB**")
            st.write("Buka seluruh bank soal Intermediate & HOTS/FR 2026, pembahasan lengkap, serta modul SKB Formasi.")
            if st.button("⭐ Upgrade ke Member Gold / Premium", use_container_width=True):
                st.session_state.active_menu = "2. UI Login & Registrasi Member"
                st.rerun()

    if not df_hist_free.empty:
        st.subheader("📜 Riwayat Simulasi CAT Anda (Live Database)")
        st.dataframe(df_hist_free[["id", "kategori_ujian", "skor_twk", "skor_tiu", "skor_tkp", "status_pg", "rekomendasi_ringkas", "waktu_selesai"]], use_container_width=True, hide_index=True)

# ==============================================================================
# 4. UI MEMBER PREMIUM SKD (FOKUS TWK, TIU, TKP + EVALUASI SKD 2024)
# ==============================================================================
elif selected_role.startswith("4."):
    st.title("📘 Dashboard Member Premium SKD")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | Target: Lulus Passing Grade & Peringkat 3x Formasi (Diktum F.6.e)")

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
    k1.metric("Total Sesi SKD", f"{len(df_skd_hist)} Try Out")
    k2.metric("Ambang Batas TWK", "65 / 150", "30 Butir Soal")
    k3.metric("Ambang Batas TIU", "80 / 175", "35 Butir Soal")
    k4.metric("Ambang Batas TKP", "166 / 225", "45 Butir Soal")

    if st.button("🚀 Mulai Simulasi CAT SKD HOTS 2026 (110 Soal Acak)", type="primary"):
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

    if not df_skd_hist.empty:
        st.subheader("📊 Riwayat & Rekomendasi Peningkatan SKD")
        st.dataframe(df_skd_hist[["id", "skor_twk", "skor_tiu", "skor_tkp", "status_pg", "rekomendasi_ringkas", "waktu_selesai"]], use_container_width=True, hide_index=True)

# ==============================================================================
# 5. UI MEMBER PREMIUM SKB (80/100 SOAL + AFIRMASI +10% SDM KDKMP & KNMP)
# ==============================================================================
elif selected_role.startswith("5."):
    st.title("🎯 Dashboard Member Premium SKB")
    st.caption(f"Peserta: **{active_user['nama_lengkap']}** | Instansi Tujuan: **{active_user.get('instansi_tujuan', 'Instansi Pusat')}**")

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

    if st.button("🖥️ Mulai Simulasi CAT SKB BKN (Acak Random)", type="primary"):
        st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
        st.rerun()

# ==============================================================================
# 6. UI MEMBER GOLD (ALL-IN-ONE VIP: SKD + SKB + LIVE MENTORING)
# ==============================================================================
elif selected_role.startswith("6."):
    st.markdown(f"""
    <div class="gold-banner">
        <span style="background:#F59E0B; color:#0A192F; padding:4px 12px; border-radius:20px; font-size:12px; font-weight:800;">
            👑 COMMAND CENTER MEMBER GOLD VIP (ALL-IN-ONE SKD & SKB)
        </span>
        <h2 style="margin-top:10px; margin-bottom:4px;">Selamat Datang, {active_user['nama_lengkap']}</h2>
        <p style="color:#FDE68A; font-size:0.9rem; margin:0;">
            Akses VIP penuh untuk seluruh 35 Paket Try Out SKD, 15 Paket SKB Formasi, E-Book Prediksi 2026, serta Live Mentoring Zoom.
        </p>
    </div>
    """, unsafe_allow_html=True)

    c_g1, c_g2 = st.columns(2)
    with c_g1:
        with st.container(border=True):
            st.markdown("### 📘 Jalur 1: Seleksi Kompetensi Dasar (SKD)")
            st.write("Latihan 110 Soal (TWK Bahasa Indonesia, TIU Induktif, TKP Anti Radikalisme) + Diagnostik Kelemahan.")
            if st.button("▶️ Jalankan Try Out SKD VIP", type="primary", use_container_width=True):
                st.session_state.active_menu = "8. Simulasi CAT Sistem BKN (Acak Random)"
                st.rerun()

    with c_g2:
        with st.container(border=True):
            st.markdown("### 🎯 Jalur 2: Seleksi Kompetensi Bidang (SKB)")
            st.write("Simulasi SKB 80/100 Soal + Kalkulator Integrasi Nilai Akhir (40% SKD + 60% SKB) & Afirmasi KDKMP/KNMP.")
            if st.button("▶️ Jalankan Try Out SKB VIP", use_container_width=True):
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

    c_top0, c_top1, c_top2, c_top3 = st.columns([1.1, 1.2, 1.1, 1])
    jenis_paket_cat = c_top0.selectbox("Jenis Ujian:", ["SKD", "SKB"])
    default_dis_idx = 1 if "130" in active_user.get("mode_disabilitas", "") else 0
    mode_waktu = c_top1.selectbox(
        "Mode Waktu (Diktum F.2 & G.3):",
        ["Umum (100 Menit SKD / 90 Menit SKB)", "Disabilitas Sensorik Netra (130 Menit SKD / 120 Menit SKB)"],
        index=default_dis_idx
    )

    if jenis_paket_cat == "SKD":
        durasi_detik = (130 if "130" in mode_waktu else 100) * 60
    else:
        durasi_detik = (120 if "120" in mode_waktu else 90) * 60

    if ("cat_session_seed" not in st.session_state) or (st.session_state.get("cat_mode_active") != jenis_paket_cat):
        st.session_state.cat_mode_active = jenis_paket_cat
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)

    if c_top2.button("🔀 Acak Ulang Soal & Opsi", use_container_width=True):
        st.session_state.cat_session_seed = int(time.time())
        st.session_state.cat_questions = get_randomized_exam_questions(jenis_paket_cat, st.session_state.cat_session_seed)
        st.session_state.cat_current_idx = 0
        st.session_state.cat_answers = {}
        st.session_state.cat_question_times = {}
        st.session_state.cat_q_enter_time = time.time()
        st.session_state.cat_start_time = time.time()
        st.session_state.cat_finished = False
        st.session_state.pop("saved_cat_session_id", None)
        st.rerun()

    if c_top3.button("🏁 Selesai Ujian & Simpan Skor", type="primary", use_container_width=True):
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
    s1.metric("Jumlah Soal", f"{total_q} Butir")
    s2.metric("Sudah Dijawab (Hijau)", f"{answered_q} Soal")
    s3.metric("Belum Dijawab (Merah)", f"{unanswered_q} Soal")
    s4.metric("Sisa Waktu CAT", f"{hrs:02d}:{mins:02d}:{secs:02d}")

    if st.session_state.cat_finished:
        q_times = st.session_state.get("cat_question_times", {})
        if jenis_paket_cat == "SKD":
            res = hitung_hasil_skd(questions, st.session_state.cat_answers, q_times)
            save_twk = res["proj_twk"] if res["is_sample_mode"] else res["twk"]
            save_tiu = res["proj_tiu"] if res["is_sample_mode"] else res["tiu"]
            save_tkp = res["proj_tkp"] if res["is_sample_mode"] else res["tkp"]

            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKD 2026",
                    twk=save_twk, tiu=save_tiu, tkp=save_tkp,
                    status_pg=res["status_pg"],
                    rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                    detail_jawaban=res["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKD SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")

            if res["is_sample_mode"]:
                st.info(f"ℹ️ **Mode Kalibrasi Sampel ({total_q} Soal):** Menampilkan skor mentah sekaligus proyeksi skala penuh 110 soal (550 poin) sesuai KepmenPANRB 674/2026.")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Skor Proyeksi SKD (110 Soal)", f"{res['proj_total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{save_twk} / 150", f"Mentah: {res['twk']}")
            r3.metric("TIU (PG: 80)", f"{save_tiu} / 175", f"Mentah: {res['tiu']}")
            r4.metric("TKP (PG: 166)", f"{save_tkp} / 225", f"Mentah: {res['tkp']}")
            diag_data = res
        else:
            is_afirmasi = (active_user.get("jenis_formasi") == "KDKMP / KNMP")
            tpk_val = int(active_user.get("nilai_tpk_kdkmp", 0))
            res_skb = hitung_hasil_skb(questions, st.session_state.cat_answers, "NON_HITUNGAN_100", is_kdkmp_knmp=is_afirmasi, nilai_tpk=tpk_val, question_times=q_times)
            if "saved_cat_session_id" not in st.session_state:
                st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                    active_user["nik"], "SKB 2026",
                    skb_murni=res_skb["skor_murni"], skb_akhir=res_skb["skor_akhir"],
                    status_pg="TERSIMPAN",
                    rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                    detail_jawaban=res_skb["detail_jawaban"]
                )
            sid = st.session_state.saved_cat_session_id
            st.success(f"🎉 **UJIAN SKB SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")

            r1, r2, r3 = st.columns(3)
            r1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r2.metric("Afirmasi KDKMP/KNMP (+10%)", f"+{res_skb['tambahan_afirmasi']:.0f} pts", "TPK ≥ 120" if res_skb["tambahan_afirmasi"] > 0 else "Tidak Aktif")
            r3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}", "Capped Maksimal")
            diag_data = res_skb

        st.divider()
        st.subheader("🔬 Analisis Diagnostik Mendalam, Akurat & Rekomendasi Peningkatan Pengetahuan")
        tab_rek, tab_sub, tab_lvl, tab_bhs = st.tabs([
            "🎯 Rekomendasi Materi yang Perlu Ditingkatkan",
            "📊 Grafik Radar & Peta Penguasaan Sub-Materi",
            "🧠 Evaluasi Tingkat Kesulitan & Manajemen Waktu",
            "📖 Bedah Kunci Jawaban & Pembahasan Per Soal"
        ])

        with tab_rek:
            rek_list = diag_data["rekomendasi_list"]
            if not rek_list:
                st.balloons()
                st.success("🌟 **Luar Biasa!** Penguasaan Anda pada seluruh sub-materi uji sudah mencapai ≥ 80% dengan manajemen waktu optimal. Pertahankan konsistensi Anda!")
            else:
                st.warning(f"Ditemukan **{len(rek_list)} bidang kompetensi** yang memerlukan penguatan pemahaman & strategi pengerjaan berdasarkan hasil ujian Anda:")
                for item in rek_list:
                    with st.container(border=True):
                        c_rk1, c_rk2 = st.columns([3, 1])
                        c_rk1.markdown(f"#### 📌 {item['bidang']}")
                        c_rk2.markdown(f"**Prioritas: `{item['prioritas']}`**\nPenguasaan: **{item['penguasaan_persen']}%** ({item['avg_detik']} dtk/soal)")
                        st.markdown(f"**Indikator Kompetensi Resmi (KepmenPANRB 674/2026):** {item['fokus_peningkatan']}")
                        st.info(f"💡 **Rekomendasi Peningkatan Pengetahuan:** {item['saran_aksi']}")

        with tab_sub:
            df_sub_diag = pd.DataFrame(diag_data["ringkasan_submateri"])
            if low_bandwidth_mode:
                st.info("📶 Mode Jaringan Kurang Stabil aktif: Menampilkan tabel ringkas hemat data.")
                st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
            else:
                col_s1, col_s2 = st.columns([1.15, 1])
                with col_s1:
                    st.dataframe(df_sub_diag, use_container_width=True, hide_index=True)
                with col_s2:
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
