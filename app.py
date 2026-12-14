"""
SAHABAT TRY OUT CPNS 2026 — MULTI-ROLE UI (KEPMENPANRB NOMOR 674 TAHUN 2026)
Desain Elegan & Profesional: Plus Jakarta Sans & Inter | Deep Navy #0A192F | Indigo #4F46E5 | Gold #F59E0B | Teal #0D9488
"""
import os
import sys
import json
import time
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

from config_regulasi import (
    REGULASI_INFO, SKD_CONFIG, SKB_CONFIG, DIFFICULTY_LEVELS, ROLE_QUOTA_SPEC
)
from database import (
    get_connection, init_database, authenticate_user, register_new_user,
    get_randomized_exam_questions, save_cat_draft_db, simpan_riwayat_ujian,
    log_activity, get_master_options
)
from cat_engine import hitung_hasil_skd, hitung_hasil_skb

# ------------------------------------------------------------------------------
# 6.1 KONFIGURASI HALAMAN & INISIALISASI DATABASE PERMANEN
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Sahabat Try Out CPNS 2026 — Simulasi CAT BKN",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

init_database()

# ------------------------------------------------------------------------------
# 6.2 CUSTOM CSS PROFESIONAL (PLUS JAKARTA SANS & INTER)
# ------------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3, h4, .font-display {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
.glass-topbar {
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 12px 18px;
    margin-bottom: 14px;
    box-shadow: 0 4px 16px rgba(10, 25, 47, 0.04);
}
.hero-banner {
    background: linear-gradient(135deg, #0A192F 0%, #112240 55%, #312E81 100%);
    color: #FFFFFF;
    padding: 28px 32px;
    border-radius: 22px;
    border: 1px solid rgba(79, 70, 229, 0.35);
    box-shadow: 0 12px 30px rgba(10, 25, 47, 0.14);
    margin-bottom: 18px;
}
.gold-vip-banner {
    background: linear-gradient(135deg, #0A192F 0%, #1E293B 55%, #78350F 100%);
    color: #FFFFFF;
    padding: 26px 30px;
    border-radius: 22px;
    border: 1px solid rgba(245, 158, 11, 0.45);
    box-shadow: 0 12px 30px rgba(120, 53, 15, 0.18);
    margin-bottom: 18px;
}
.teal-skb-banner {
    background: linear-gradient(135deg, #0A192F 0%, #134E4A 60%, #0D9488 100%);
    color: #FFFFFF;
    padding: 26px 30px;
    border-radius: 22px;
    border: 1px solid rgba(13, 148, 136, 0.45);
    box-shadow: 0 12px 30px rgba(13, 148, 136, 0.16);
    margin-bottom: 18px;
}
.kpi-modern {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 16px;
    padding: 16px 18px;
    box-shadow: 0 2px 10px rgba(15, 23, 42, 0.03);
}
.pkg-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-top: 4px solid #4F46E5;
    border-radius: 18px;
    padding: 18px;
    min-height: 215px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
}
.pkg-card-gold {
    border-top: 4px solid #F59E0B;
    background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 45%);
}
.pkg-card-skb {
    border-top: 4px solid #0D9488;
}
.bkn-header {
    background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
    color: #FFFFFF;
    padding: 16px 22px;
    border-radius: 16px;
    border-bottom: 4px solid #F59E0B;
    margin-bottom: 14px;
}
.bkn-question-bar {
    background: #F1F5F9;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 10px 14px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
}
.rekom-card {
    background: #FFF1F2;
    border: 1px solid #FECDD3;
    border-left: 5px solid #E11D48;
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}
.rekom-card-med {
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-left: 5px solid #D97706;
}
</style>
""", unsafe_allow_html=True)

if "low_bandwidth_mode" not in st.session_state:
    st.session_state.low_bandwidth_mode = False

active_user = st.session_state.get("authenticated_user", None)

# ==============================================================================
# 6.3 NAVIGASI MULTI-ROLE UI (9 ALUR TERSTRUKTUR TERMASUK ERD & DEPLOYMENT)
# ==============================================================================
if active_user is None:
    menu_options = [
        "1. UI Dashboard & Portal Umum",
        "2. UI Login & Registrasi Member",
        "8. Simulasi CAT Sistem BKN (Acak Random)",
        "9. Skema Database ERD & Panduan Deployment"
    ]
else:
    role_now = active_user["role_tier"]
    if role_now == "Member Gratis":
        menu_options = [
            "3. UI Member Gratis",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
            "9. Skema Database ERD & Panduan Deployment"
        ]
    elif role_now == "Member Premium SKD":
        menu_options = [
            "4. UI Member Premium SKD",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
            "9. Skema Database ERD & Panduan Deployment"
        ]
    elif role_now == "Member Premium SKB":
        menu_options = [
            "5. UI Member Premium SKB",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
            "9. Skema Database ERD & Panduan Deployment"
        ]
    elif role_now == "Member Gold (SKD & SKB)":
        menu_options = [
            "6. UI Member Gold (SKD & SKB)",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
            "9. Skema Database ERD & Panduan Deployment"
        ]
    else:
        menu_options = [
            "7. UI Member Operator & Admin",
            "8. Simulasi CAT Sistem BKN (Acak Random)",
            "9. Skema Database ERD & Panduan Deployment"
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
        label_visibility="collapsed"
    )

with nav_cols[1]:
    st.session_state.low_bandwidth_mode = st.toggle(
        "📶 Hemat Kuota",
        value=st.session_state.low_bandwidth_mode,
        help="Aktifkan mode ringan agar tetap stabil pada sinyal 3G / jaringan kurang stabil."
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
        conn
    )
    df_pkgs = pd.read_sql_query(
        "SELECT * FROM packages WHERE status_paket='Aktif' ORDER BY harga_rp ASC",
        conn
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
            desk_txt = p.get("deskripsi_singkat") or p.get("deskripsi") or f"{jml_to}x Try Out • {jml_soal_p} Soal • {dur_p} Menit"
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
# 2. UI LOGIN & REGISTRASI MEMBER (TANPA NIK & TANPA NILAI TPK DEMI KENYAMANAN USER)
# ==============================================================================
elif selected_role == "2. UI Login & Registrasi Member":
    st.title("🔐 Portal Autentikasi & Pendaftaran Peserta")
    st.caption("Seluruh akun & riwayat simulasi tersimpan permanen dengan enkripsi SHA-256.")

    tab_login, tab_reg = st.tabs(["🔑 Masuk (Login)", "📝 Daftar Akun Baru (Registrasi)"])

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

    with tab_reg:
        st.subheader("Formulir Pendaftaran Peserta Baru")
        st.info("🔒 Demi kenyamanan dan privasi Anda, pendaftaran tidak memerlukan pengisian NIK KTP. Sistem akan membuatkan Kode ID Peserta secara otomatis.")

        opsi_paket_induk = get_master_options("PAKET_KEANGGOTAAN", [
            "Member Gratis",
            "Member Premium SKD",
            "Member Premium SKB",
            "Member Gold (SKD & SKB)"
        ])
        opsi_waktu_induk = get_master_options("MODE_WAKTU_CAT", [
            "Reguler (100m SKD / 90m SKB)",
            "Disabilitas Netra (130m SKD / 120m SKB)"
        ])
        opsi_formasi_induk = get_master_options("JENIS_FORMASI", [
            "Umum",
            "KDKMP / KNMP"
        ])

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
                    reg_nama, reg_email, reg_pass, reg_hp, reg_instansi,
                    reg_tier, reg_dis, reg_formasi, reg_skd24
                )
                if ok:
                    st.success(f"🎉 {res_msg}")
                else:
                    st.error(f"⚠️ {res_msg}")

# ==============================================================================
# 3-6. DASHBOARD KHUSUS MEMBER (GRATIS, PREMIUM SKD, PREMIUM SKB, GOLD)
# ==============================================================================
elif selected_role in (
    "3. UI Member Gratis",
    "4. UI Member Premium SKD",
    "5. UI Member Premium SKB",
    "6. UI Member Gold (SKD & SKB)"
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

    # Tampilkan Daftar Paket Aktif dari Database sesuai Tier Member
    conn_m = get_connection()
    df_member_pkgs = pd.read_sql_query(
        "SELECT kode_paket, nama_paket, kategori_ujian, jumlah_tryout, jumlah_soal, durasi_menit, deskripsi_singkat FROM packages WHERE status_paket='Aktif' AND akses_tier=?",
        conn_m, params=(tier_name,)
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
            conn, params=(active_user["nik"],)
        )
    except Exception:
        df_all_sess = pd.read_sql_query("SELECT * FROM exam_sessions ORDER BY id DESC", conn)
        if "user_nik" in df_all_sess.columns:
            df_hist = df_all_sess[df_all_sess["user_nik"] == active_user["nik"]]
        else:
            df_hist = pd.DataFrame()
    finally:
        conn.close()
    if df_hist.empty:
        st.info("Belum ada riwayat ujian CAT. Silakan mulai simulasi pertama Anda!")
    else:
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

# ==============================================================================
# 7. UI MEMBER OPERATOR & ADMIN (BANK SOAL, MEMBER, PAKET, DATA INDUK, BERITA)
# ==============================================================================
elif selected_role == "7. UI Member Operator & Admin":
    st.title("🛡️ Panel Kendali Admin & Member Operator")
    st.caption(f"Operator Aktif: **{active_user['nama_lengkap']}** ({active_user['email']}) • Seluruh perubahan tersimpan otomatis ke database.")

    tab_soal_op, tab_member_op, tab_paket_op, tab_induk_op, tab_berita_op = st.tabs([
        "📚 Bank Soal (Excel/CSV & CRUD)",
        "👥 Manajemen Member & Admin",
        "📦 Pengaturan Paket Try Out",
        "🗂️ Pengaturan Data Induk Sistem",
        "📢 Berita & Pengumuman"
    ])

    # --- TAB 1: BANK SOAL ---
    with tab_soal_op:
        st.subheader("Template & Unggah Massal Bank Soal (Excel / CSV)")
        dl1, dl2, up_col = st.columns([1, 1, 2])
        p_xlsx = os.path.join(APP_ROOT, "Template_Soal_CPNS_2026.xlsx")
        p_csv = os.path.join(APP_ROOT, "Template_Soal_CPNS_2026.csv")
        if os.path.exists(p_xlsx):
            with open(p_xlsx, "rb") as fx:
                dl1.download_button("📥 Unduh Template Excel (.xlsx)", fx, file_name="Template_Soal_CPNS_2026.xlsx", use_container_width=True)
        if os.path.exists(p_csv):
            with open(p_csv, "rb") as fc:
                dl2.download_button("📥 Unduh Template CSV (.csv)", fc, file_name="Template_Soal_CPNS_2026.csv", use_container_width=True)

        uploaded_file = up_col.file_uploader("Unggah File Soal (.xlsx atau .csv):", type=["xlsx", "csv"])
        if uploaded_file is not None:
            if st.button("🚀 Proses & Simpan Soal ke Database", type="primary"):
                try:
                    df_up = pd.read_excel(uploaded_file) if uploaded_file.name.endswith(".xlsx") else pd.read_csv(uploaded_file)
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    inserted = 0
                    for _, r in df_up.iterrows():
                        j_tes_up = str(r["jenis_tes"]).strip().upper()
                        b_list = [int(r["bobot_a"]), int(r["bobot_b"]), int(r["bobot_c"]), int(r["bobot_d"]), int(r["bobot_e"])]
                        if j_tes_up == "TKP" and sorted(b_list) != [1, 2, 3, 4, 5]:
                            raise ValueError(f"Soal TKP '{r['kode_soal']}' wajib memiliki bobot berjenjang tepat 1, 2, 3, 4, dan 5 (ditemukan: {b_list}).")
                        conn.execute("""
                            INSERT OR REPLACE INTO questions (
                                kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan,
                                opsi_a, opsi_b, opsi_c, opsi_d, opsi_e,
                                bobot_a, bobot_b, bobot_c, bobot_d, bobot_e,
                                pembahasan, status_soal, created_by, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Terbit', ?, ?)
                        """, (
                            str(r["kode_soal"]), str(r["jenis_tes"]), str(r["sub_materi"]), str(r["difficulty_level"]),
                            str(r["pertanyaan"]), str(r["opsi_a"]), str(r["opsi_b"]), str(r["opsi_c"]),
                            str(r["opsi_d"]), str(r["opsi_e"]), int(r["bobot_a"]), int(r["bobot_b"]),
                            int(r["bobot_c"]), int(r["bobot_d"]), int(r["bobot_e"]), str(r["pembahasan"]),
                            active_user["email"], now
                        ))
                        inserted += 1
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "IMPORT_SOAL", f"Mengunggah {inserted} soal dari {uploaded_file.name}")
                    st.success(f"✅ Berhasil menyimpan {inserted} butir soal ke database!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memproses file: {e}")

        st.divider()
        conn = get_connection()
        df_q = pd.read_sql_query("SELECT id, kode_soal, jenis_tes, sub_materi, difficulty_level, pertanyaan, status_soal FROM questions ORDER BY id DESC", conn)
        conn.close()

        qf1, qf2, qf3 = st.columns([1, 1.2, 1.8])
        flt_tes = qf1.selectbox("Filter Jenis Tes:", ["Semua", "TWK", "TIU", "TKP", "SKB"])
        flt_lvl = qf2.selectbox("Filter Tingkat Kesulitan:", ["Semua", "Basic / Standard", "Intermediate", "HOTS & FR"])
        src_q = qf3.text_input("🔎 Cari Kode / Sub-Materi / Teks Soal:", placeholder="Ketik kata kunci soal...")

        if flt_tes != "Semua":
            df_q = df_q[df_q["jenis_tes"] == flt_tes]
        if flt_lvl != "Semua":
            df_q = df_q[df_q["difficulty_level"] == flt_lvl]
        if src_q.strip():
            s_low = src_q.lower()
            df_q = df_q[
                df_q["kode_soal"].str.lower().str.contains(s_low) |
                df_q["sub_materi"].str.lower().str.contains(s_low) |
                df_q["pertanyaan"].str.lower().str.contains(s_low)
            ]

        ceklis_all_q = st.checkbox("☑️ Ceklis ALL Bank Soal", key="check_all_q")
        df_q.insert(0, "Pilih", ceklis_all_q)
        ed_q = st.data_editor(
            df_q,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "difficulty_level": st.column_config.SelectboxColumn("Level", options=["Basic / Standard", "Intermediate", "HOTS & FR"]),
                "status_soal": st.column_config.SelectboxColumn("Status", options=["Terbit", "Draft"]),
            },
            key="editor_bank_soal"
        )
        qb1, qb2, _ = st.columns([1.2, 1.2, 2])
        if qb1.button("✏️ Simpan Edit Bank Soal", use_container_width=True):
            conn = get_connection()
            for _, r in ed_q.iterrows():
                conn.execute(
                    "UPDATE questions SET sub_materi=?, difficulty_level=?, pertanyaan=?, status_soal=? WHERE id=?",
                    (r["sub_materi"], r["difficulty_level"], r["pertanyaan"], r["status_soal"], int(r["id"]))
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_SOAL", "Memperbarui data bank soal via tabel")
            st.success("✅ Perubahan bank soal tersimpan ke database!")
            st.rerun()
        sel_q_ids = ed_q[ed_q["Pilih"] == True]["id"].tolist()
        if qb2.button(f"🗑️ Hapus Soal Terpilih ({len(sel_q_ids)})", type="primary", use_container_width=True, disabled=len(sel_q_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM questions WHERE id=?", [(int(i),) for i in sel_q_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_SOAL", f"Menghapus {len(sel_q_ids)} butir soal")
            st.warning(f"🗑️ {len(sel_q_ids)} soal berhasil dihapus.")
            st.rerun()

    # --- TAB 2: MANAJEMEN MEMBER ---
    with tab_member_op:
        st.subheader("Manajemen Data Member, Operator & Admin Utama")
        st.info("💳 Info Konfirmasi Pembayaran Resmi: **BRI `5733 0102 0163 535` An. Idi Hermansyah** / **BSI `1171168879` An. Idi Hermansyah** (Konfirmasi WA `085290324023`).")
        conn = get_connection()
        df_m = pd.read_sql_query("SELECT id, nik, nama_lengkap, email, no_hp, role_tier, jenis_formasi, status_akun, created_at FROM users ORDER BY id DESC", conn)
        conn.close()

        opsi_paket_all = get_master_options("PAKET_KEANGGOTAAN", ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"])
        opsi_role_all = opsi_paket_all + ["Member Operator", "Admin Utama"]

        mf1, mf2, mf3 = st.columns([1.2, 1.1, 1.7])
        flt_m_role = mf1.selectbox("Filter Role Member:", ["Semua"] + opsi_role_all)
        flt_m_stat = mf2.selectbox("Filter Status Akun:", ["Semua", "Menunggu Verifikasi", "Aktif", "Nonaktif"])
        src_m = mf3.text_input("🔎 Cari Nama / Email / ID Peserta:", placeholder="Ketik nama atau email member...")

        if flt_m_role != "Semua":
            df_m = df_m[df_m["role_tier"] == flt_m_role]
        if flt_m_stat != "Semua":
            df_m = df_m[df_m["status_akun"] == flt_m_stat]
        if src_m.strip():
            m_low = src_m.lower()
            df_m = df_m[
                df_m["nama_lengkap"].str.lower().str.contains(m_low) |
                df_m["email"].str.lower().str.contains(m_low) |
                df_m["nik"].str.lower().str.contains(m_low)
            ]

        ceklis_all_m = st.checkbox("☑️ Ceklis ALL Member", key="check_all_m")
        df_m.insert(0, "Pilih", ceklis_all_m)
        ed_m = st.data_editor(
            df_m,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "nik": st.column_config.TextColumn("ID Peserta", disabled=True),
                "role_tier": st.column_config.SelectboxColumn("Role Tier", options=opsi_role_all),
                "status_akun": st.column_config.SelectboxColumn("Status", options=["Menunggu Verifikasi", "Aktif", "Nonaktif"]),
            },
            key="editor_member_op"
        )
        mb1, mb2, _ = st.columns([1.2, 1.2, 2])
        if mb1.button("✏️ Simpan Edit Member", use_container_width=True):
            conn = get_connection()
            for _, r in ed_m.iterrows():
                conn.execute(
                    "UPDATE users SET nama_lengkap=?, role_tier=?, status_akun=? WHERE id=?",
                    (r["nama_lengkap"], r["role_tier"], r["status_akun"], int(r["id"]))
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_MEMBER", "Memperbarui data role/status member")
            st.success("✅ Perubahan data member tersimpan permanen!")
            st.rerun()
        sel_m_ids = ed_m[ed_m["Pilih"] == True]["id"].tolist()
        if mb2.button(f"🗑️ Hapus Member Terpilih ({len(sel_m_ids)})", type="primary", use_container_width=True, disabled=len(sel_m_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM users WHERE id=? AND email != 'idihermansyah677@gmail.com'", [(int(i),) for i in sel_m_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_MEMBER", f"Menghapus {len(sel_m_ids)} akun member")
            st.warning(f"🗑️ {len(sel_m_ids)} member terpilih berhasil dihapus (Akun Admin Utama dilindungi).")
            st.rerun()

    # --- TAB 3: PENGATURAN PAKET ---
    with tab_paket_op:
        st.subheader("Input & Pengaturan Paket Try Out (Tersimpan Permanen ke DB)")
        opsi_tier_paket = get_master_options("PAKET_KEANGGOTAAN", ["Member Gratis", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"])
        with st.form("form_tambah_paket"):
            p1, p2, p3 = st.columns(3)
            p_kode = p1.text_input("Kode Paket*:", placeholder="Contoh: PKT-GOLD-2026B")
            p_nama = p2.text_input("Nama Paket*:", placeholder="Contoh: Paket Intensif SKD & SKB Batch 2")
            p_tier = p3.selectbox("Role Tier Akses*:", opsi_tier_paket)
            p4, p5, p6, p7 = st.columns(4)
            p_kat = p4.selectbox("Kategori Ujian:", ["SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"])
            p_jml_to = p5.number_input("Jumlah Try Out (Paket):", min_value=1, max_value=100, value=5)
            p_soal = p6.number_input("Jumlah Soal / Sesi:", min_value=10, max_value=110, value=110)
            p_dur = p7.number_input("Durasi (Menit):", min_value=10, max_value=130, value=100)
            p_harga = st.number_input("Harga Paket (Rp):", min_value=0, value=149000, step=5000)
            p_desk = st.text_input("Deskripsi Singkat Paket*:", placeholder="Keterangan fasilitas & kuota try out...")
            if st.form_submit_button("➕ Simpan Paket Baru ke Database", type="primary"):
                if p_kode.strip() and p_nama.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT OR REPLACE INTO packages (
                            kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout, jumlah_soal,
                            durasi_menit, harga_rp, deskripsi_singkat, status_paket, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                    """, (p_kode.strip(), p_nama.strip(), p_kat, p_tier, int(p_jml_to), int(p_soal), int(p_dur), int(p_harga), p_desk.strip() or p_nama.strip(), now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TAMBAH_PAKET", f"Menambah paket {p_kode} ({p_nama} • {p_jml_to}x Try Out)")
                    st.success("✅ Paket baru berhasil disimpan dan tampil di Portal Umum!")
                    st.rerun()
                else:
                    st.error("Kode Paket dan Nama Paket wajib diisi.")

        st.divider()
        conn = get_connection()
        df_pkg_op = pd.read_sql_query(
            "SELECT id, kode_paket, nama_paket, kategori_ujian, akses_tier, jumlah_tryout, jumlah_soal, durasi_menit, harga_rp, status_paket FROM packages ORDER BY id DESC",
            conn
        )
        conn.close()

        pf1, pf2, pf3, pf4 = st.columns([1.2, 1.1, 1.0, 1.7])
        flt_p_tier = pf1.selectbox("Filter Role Tier:", ["Semua"] + opsi_tier_paket, key="flt_p_tier")
        flt_p_kat = pf2.selectbox("Filter Kategori:", ["Semua", "SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"], key="flt_p_kat")
        flt_p_stat = pf3.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"], key="flt_p_stat")
        src_p = pf4.text_input("🔎 Cari Kode / Nama Paket:", placeholder="Ketik kode atau nama paket...", key="src_p")

        if flt_p_tier != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["akses_tier"] == flt_p_tier]
        if flt_p_kat != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["kategori_ujian"] == flt_p_kat]
        if flt_p_stat != "Semua":
            df_pkg_op = df_pkg_op[df_pkg_op["status_paket"] == flt_p_stat]
        if src_p.strip():
            p_low = src_p.lower()
            df_pkg_op = df_pkg_op[
                df_pkg_op["kode_paket"].str.lower().str.contains(p_low) |
                df_pkg_op["nama_paket"].str.lower().str.contains(p_low)
            ]

        ceklis_all_pkg = st.checkbox("☑️ Ceklis ALL Paket Try Out", key="check_all_pkg")
        df_pkg_op.insert(0, "Pilih", ceklis_all_pkg)
        ed_pkg = st.data_editor(
            df_pkg_op,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kode_paket": st.column_config.TextColumn("Kode Paket", disabled=True),
                "kategori_ujian": st.column_config.SelectboxColumn("Kategori", options=["SKD", "SKB_80", "SKB_100", "BUNDLING_GOLD"]),
                "akses_tier": st.column_config.SelectboxColumn("Role Tier", options=opsi_tier_paket),
                "jumlah_tryout": st.column_config.NumberColumn("Jml Try Out", min_value=1, max_value=100),
                "jumlah_soal": st.column_config.NumberColumn("Soal", min_value=10, max_value=110),
                "durasi_menit": st.column_config.NumberColumn("Menit", min_value=10, max_value=130),
                "harga_rp": st.column_config.NumberColumn("Harga (Rp)", min_value=0),
                "status_paket": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_paket_op"
        )
        pk_b1, pk_b2, _ = st.columns([1.2, 1.2, 2])
        if pk_b1.button("✏️ Simpan Edit Paket", use_container_width=True):
            conn = get_connection()
            for _, r in ed_pkg.iterrows():
                conn.execute(
                    "UPDATE packages SET nama_paket=?, kategori_ujian=?, akses_tier=?, jumlah_tryout=?, jumlah_soal=?, durasi_menit=?, harga_rp=?, status_paket=? WHERE id=?",
                    (r["nama_paket"], r["kategori_ujian"], r["akses_tier"], int(r["jumlah_tryout"]), int(r["jumlah_soal"]), int(r["durasi_menit"]), int(r["harga_rp"]), r["status_paket"], int(r["id"]))
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_PAKET", "Memperbarui pengaturan paket Try Out via tabel")
            st.success("✅ Perubahan pengaturan paket tersimpan permanen!")
            st.rerun()
        sel_pkg_ids = ed_pkg[ed_pkg["Pilih"] == True]["id"].tolist()
        if pk_b2.button(f"🗑️ Hapus Paket Terpilih ({len(sel_pkg_ids)})", type="primary", use_container_width=True, disabled=len(sel_pkg_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM packages WHERE id=?", [(int(i),) for i in sel_pkg_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_PAKET", f"Menghapus {len(sel_pkg_ids)} paket Try Out")
            st.warning(f"🗑️ {len(sel_pkg_ids)} paket Try Out berhasil dihapus.")
            st.rerun()

    # --- TAB 4: PENGATURAN DATA INDUK SISTEM (TERINTEGRASI KE SELURUH SISTEM) ---
    with tab_induk_op:
        st.subheader("🗂️ Pengaturan Data Induk Terintegrasi (Paket Keanggotaan, Mode Waktu CAT & Jenis Formasi)")
        st.caption("Perubahan pada Data Induk otomatis tersinkronisasi ke Formulir Registrasi, Manajemen Member, Pengaturan Paket, dan Simulasi CAT BKN.")

        KATEGORI_INDUK_MAP = {
            "PAKET_KEANGGOTAAN": "Pilih Paket Keanggotaan (Role Tier)",
            "MODE_WAKTU_CAT": "Mode Waktu CAT (Diktum F.2 & G.3)",
            "JENIS_FORMASI": "Jenis Penetapan Formasi"
        }

        with st.form("form_tambah_data_induk"):
            di1, di2, di3, di4 = st.columns([1.3, 1.0, 1.5, 0.9])
            di_kat = di1.selectbox(
                "Kategori Data Induk*:",
                list(KATEGORI_INDUK_MAP.keys()),
                format_func=lambda k: KATEGORI_INDUK_MAP[k]
            )
            di_kode = di2.text_input("Kode Item*:", placeholder="Contoh: FORMASI-KHUSUS")
            di_nama = di3.text_input("Nama Pilihan Tampil*:", placeholder="Contoh: Putra/Putri Kalimantan")
            di_val = di4.number_input("Parameter Angka:", min_value=0, max_value=500, value=0, help="Durasi menit atau kuota/afirmasi (%)")
            di_ket = st.text_input("Keterangan / Dasar Regulasi:", placeholder="Catatan regulasi atau deskripsi singkat...")
            if st.form_submit_button("➕ Simpan ke Data Induk Sistem", type="primary"):
                if di_kode.strip() and di_nama.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT OR REPLACE INTO master_settings (
                            kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif, created_at
                        ) VALUES (?, ?, ?, ?, ?, 'Aktif', ?)
                    """, (di_kat, di_kode.strip().upper(), di_nama.strip(), int(di_val), di_ket.strip(), now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TAMBAH_DATA_INDUK", f"Menambah {di_kat}: {di_nama}")
                    st.success(f"✅ Data induk '{di_nama}' berhasil disimpan dan langsung aktif di seluruh sistem!")
                    st.rerun()
                else:
                    st.error("Kode Item dan Nama Pilihan wajib diisi.")

        st.divider()
        conn = get_connection()
        df_induk = pd.read_sql_query(
            "SELECT id, kategori_induk, kode_item, nama_item, nilai_numerik, keterangan, status_aktif FROM master_settings ORDER BY kategori_induk ASC, id ASC",
            conn
        )
        conn.close()

        inf1, inf2, inf3 = st.columns([1.4, 1.0, 1.6])
        flt_in_kat = inf1.selectbox(
            "Filter Kategori Induk:",
            ["Semua"] + list(KATEGORI_INDUK_MAP.keys()),
            format_func=lambda k: "Semua Kategori Induk" if k == "Semua" else KATEGORI_INDUK_MAP[k],
            key="flt_in_kat"
        )
        flt_in_stat = inf2.selectbox("Filter Status:", ["Semua", "Aktif", "Nonaktif"], key="flt_in_stat")
        src_in = inf3.text_input("🔎 Cari Kode / Nama Data Induk:", placeholder="Ketik kata kunci data induk...", key="src_in")

        if flt_in_kat != "Semua":
            df_induk = df_induk[df_induk["kategori_induk"] == flt_in_kat]
        if flt_in_stat != "Semua":
            df_induk = df_induk[df_induk["status_aktif"] == flt_in_stat]
        if src_in.strip():
            in_low = src_in.lower()
            df_induk = df_induk[
                df_induk["kode_item"].str.lower().str.contains(in_low) |
                df_induk["nama_item"].str.lower().str.contains(in_low) |
                df_induk["keterangan"].str.lower().str.contains(in_low)
            ]

        ceklis_all_in = st.checkbox("☑️ Ceklis ALL Data Induk", key="check_all_in")
        df_induk.insert(0, "Pilih", ceklis_all_in)
        ed_induk = st.data_editor(
            df_induk,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Pilih": st.column_config.CheckboxColumn("Pilih", default=False),
                "id": st.column_config.NumberColumn("ID", disabled=True),
                "kategori_induk": st.column_config.SelectboxColumn("Kategori Induk", options=list(KATEGORI_INDUK_MAP.keys())),
                "kode_item": st.column_config.TextColumn("Kode Item", disabled=True),
                "nama_item": st.column_config.TextColumn("Nama Pilihan"),
                "nilai_numerik": st.column_config.NumberColumn("Parameter", min_value=0, max_value=500),
                "keterangan": st.column_config.TextColumn("Keterangan"),
                "status_aktif": st.column_config.SelectboxColumn("Status", options=["Aktif", "Nonaktif"]),
            },
            key="editor_data_induk"
        )
        in_b1, in_b2, _ = st.columns([1.3, 1.3, 1.8])
        if in_b1.button("✏️ Simpan Edit Data Induk", use_container_width=True):
            conn = get_connection()
            for _, r in ed_induk.iterrows():
                conn.execute(
                    "UPDATE master_settings SET kategori_induk=?, nama_item=?, nilai_numerik=?, keterangan=?, status_aktif=? WHERE id=?",
                    (r["kategori_induk"], r["nama_item"], int(r["nilai_numerik"]), r["keterangan"], r["status_aktif"], int(r["id"]))
                )
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "EDIT_DATA_INDUK", "Memperbarui Data Induk Sistem")
            st.success("✅ Perubahan Data Induk tersimpan & langsung terintegrasi ke seluruh form sistem!")
            st.rerun()
        sel_in_ids = ed_induk[ed_induk["Pilih"] == True]["id"].tolist()
        if in_b2.button(f"🗑️ Hapus Data Induk ({len(sel_in_ids)})", type="primary", use_container_width=True, disabled=len(sel_in_ids) == 0):
            conn = get_connection()
            conn.executemany("DELETE FROM master_settings WHERE id=?", [(int(i),) for i in sel_in_ids])
            conn.commit()
            conn.close()
            log_activity(active_user["email"], "HAPUS_DATA_INDUK", f"Menghapus {len(sel_in_ids)} item Data Induk")
            st.warning(f"🗑️ {len(sel_in_ids)} item Data Induk berhasil dihapus.")
            st.rerun()

    # --- TAB 5: BERITA & PENGUMUMAN ---
    with tab_berita_op:
        st.subheader("Publikasi Berita & Pengumuman Resmi CPNS 2026")
        with st.form("form_tambah_berita"):
            b1, b2, b3 = st.columns([1, 2, 1])
            b_jenis = b1.selectbox("Jenis Konten:", ["Pengumuman", "Berita"])
            b_judul = b2.text_input("Judul Berita / Pengumuman*:", placeholder="Contoh: Jadwal Simulasi Akbar SKD Nasional 2026")
            b_prio = b3.selectbox("Prioritas:", ["Penting", "Normal"])
            b_ringkas = st.text_input("Ringkasan Singkat*:", placeholder="Tampil di kartu depan Portal Umum...")
            b_isi = st.text_area("Isi Lengkap Berita / Pengumuman*:", height=90)
            if st.form_submit_button("📢 Terbitkan ke Portal Umum", type="primary"):
                if b_judul.strip() and b_isi.strip():
                    conn = get_connection()
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                        INSERT INTO news_announcements (
                            jenis_konten, judul, ringkasan, isi_lengkap, prioritas, penulis_email, status_tayang, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, 'Terbit', ?)
                    """, (b_jenis, b_judul.strip(), b_ringkas.strip() or b_judul.strip(), b_isi.strip(), b_prio, active_user["email"], now))
                    conn.commit()
                    conn.close()
                    log_activity(active_user["email"], "TERBIT_BERITA", f"Menerbitkan {b_jenis}: {b_judul}")
                    st.success("✅ Berita/Pengumuman berhasil diterbitkan dan tersimpan di database!")
                    st.rerun()
                else:
                    st.error("Judul dan Isi Lengkap wajib diisi.")

        st.divider()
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
# 8. SIMULASI CAT SISTEM BKN (ACAK RANDOM ANTI-KERJA SAMA & DIAGNOSTIK)
# ==============================================================================
elif selected_role == "8. Simulasi CAT Sistem BKN (Acak Random)":
    peserta_nama = active_user["nama_lengkap"].upper() if active_user else "PESERTA UJI COBA TAMU"
    peserta_nik = active_user["nik"] if active_user else "GUEST-TRIAL"
    st.markdown(f"""
    <div class="bkn-header">
        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
            <div style="display:flex; align-items:center; gap:12px;">
                <div style="width:44px; height:44px; border-radius:10px; background:#FFFFFF; color:#082F49; display:flex; flex-direction:column; align-items:center; justify-content:center; font-weight:800; border:2px solid #FBBF24;">
                    <span style="font-size:9px; color:#D97706; line-height:1;">CAT</span>
                    <span style="font-size:13px; line-height:1.1;">BKN</span>
                </div>
                <div>
                    <span style="background:#FBBF24; color:#082F49; padding:2px 8px; border-radius:4px; font-weight:800; font-size:10px;">
                        COMPUTER ASSISTED TEST (CAT) — STANDAR BKN TA 2026
                    </span>
                    <h3 style="margin:4px 0 2px 0; font-size:1.15rem;">Simulasi Ujian CAT Anti-Kerja Sama (Soal & Opsi Diacak Otomatis)</h3>
                    <span style="font-size:12px; color:#BAE6FD;">Peserta Aktif: <b>{peserta_nama}</b> (ID: {peserta_nik})</span>
                </div>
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
    default_dis_idx = 1 if (active_user and "130" in active_user.get("mode_disabilitas", "")) else 0
    opsi_waktu_cat_sys = get_master_options("MODE_WAKTU_CAT", [
        "Reguler (100m SKD / 90m SKB)",
        "Disabilitas Netra (130m SKD / 120m SKB)"
    ])
    if default_dis_idx >= len(opsi_waktu_cat_sys):
        default_dis_idx = 0
    mode_waktu = c_top1.selectbox(
        "Mode Peserta (Diktum F.2 & G.3):",
        opsi_waktu_cat_sys,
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
                if active_user:
                    st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                        active_user["nik"], skema_ujian_cat,
                        twk=save_twk, tiu=save_tiu, tkp=save_tkp,
                        status_pg=res["status_pg"],
                        rekomendasi_ringkas=res["ringkasan_rekomendasi"],
                        detail_jawaban=res["detail_jawaban"]
                    )
                else:
                    st.session_state.saved_cat_session_id = "TRIAL-TAMU"
            sid = st.session_state.saved_cat_session_id
            if active_user:
                st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid} • {res['status_pg']})!**")
            else:
                st.info(f"ℹ️ **{skema_ujian_cat.upper()} SELESAI (Mode Uji Coba Tamu • {res['status_pg']})!** Login/Daftar akun agar riwayat hasil ujian tersimpan permanen.")

            if res["is_sample_mode"]:
                st.info(f"ℹ️ **Mode Kalibrasi ({total_q} Butir Soal):** Menampilkan skor mentah sekaligus proyeksi skala penuh 110 soal (550 poin) sesuai KepmenPANRB 674/2026.")

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Skor Proyeksi SKD (110 Soal)", f"{res['proj_total']} / 550", res["status_pg"])
            r2.metric("TWK (PG: 65)", f"{save_twk} / 150", f"Mentah: {res['twk']}")
            r3.metric("TIU (PG: 80)", f"{save_tiu} / 175", f"Mentah: {res['tiu']}")
            r4.metric("TKP (PG: 166)", f"{save_tkp} / 225", f"Mentah: {res['tkp']}")
            diag_data = res
        else:
            is_afirmasi = (active_user is not None and ("KDKMP" in active_user.get("jenis_formasi", "") or "KNMP" in active_user.get("jenis_formasi", "")))
            tpk_val = 120 if is_afirmasi else 0
            tipe_jab_kode = "HITUNGAN_80" if limit_butir == 80 else "NON_HITUNGAN_100"
            res_skb = hitung_hasil_skb(questions, st.session_state.cat_answers, tipe_jab_kode, is_kdkmp_knmp=is_afirmasi, nilai_tpk=tpk_val, question_times=q_times)
            if "saved_cat_session_id" not in st.session_state:
                if active_user:
                    st.session_state.saved_cat_session_id = simpan_riwayat_ujian(
                        active_user["nik"], skema_ujian_cat,
                        skb_murni=res_skb["skor_murni"], skb_akhir=res_skb["skor_akhir"],
                        status_pg="TERSIMPAN",
                        rekomendasi_ringkas=res_skb["ringkasan_rekomendasi"],
                        detail_jawaban=res_skb["detail_jawaban"]
                    )
                else:
                    st.session_state.saved_cat_session_id = "TRIAL-TAMU"
            sid = st.session_state.saved_cat_session_id
            if active_user:
                st.success(f"🎉 **{skema_ujian_cat.upper()} SELESAI & TERSIMPAN PERMANEN KE DB (Sesi #{sid})!**")
            else:
                st.info(f"ℹ️ **{skema_ujian_cat.upper()} SELESAI (Mode Uji Coba Tamu)!** Login/Daftar akun agar riwayat tersimpan permanen.")
            r_sb1, r_sb2, r_sb3, r_sb4 = st.columns(4)
            r_sb1.metric("Skor SKB Murni", f"{res_skb['skor_murni']} / {res_skb['nilai_maks']}")
            r_sb2.metric("Afirmasi KDKMP/KNMP", f"+{res_skb['tambahan_afirmasi']:.0f} pts")
            r_sb3.metric("Nilai Akhir SKB", f"{res_skb['skor_akhir']:.0f} / {res_skb['nilai_maks']}")
            r_sb4.metric("Status", "TERSIMPAN", f"Sesi #{sid}")
            diag_data = res_skb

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
                st.caption("Standar Ideal CAT BKN: 100 menit untuk 110 soal = maksimal 54,5 detik per butir soal.")

        with tab_bhs:
            for q in questions:
                ans_lbl = st.session_state.cat_answers.get(q["no"], "Tidak Dijawab")
                pts_now = int(q["options"][ans_lbl]["score"]) if (ans_lbl in q["options"]) else 0
                st.markdown(f"**No. {q['no']} [{q['jenis_tes']} — {q['sub_materi']}]** • Level: `{q['difficulty_level']}` • Skor Anda: **{pts_now}/5**")
                st.write(q["pertanyaan"])
                if q["jenis_tes"] == "TKP":
                    sorted_opts = sorted(q["options"].items(), key=lambda x: x[1]["score"], reverse=True)
                    rincian_tkp = " | ".join([f"**{lbl}** (Bobot {opt['score']})" for lbl, opt in sorted_opts])
                    best_lbl, best_opt = sorted_opts[0]
                    st.info(
                        f"🎯 **Pemetaan Bobot TKP (Skala 5–4–3–2–1 | Kosong = 0):** {rincian_tkp}\n\n"
                        f"🏆 **Analisis Jawaban Tertinggi (Skor 5 — Opsi {best_lbl}):** {best_opt['text']}"
                    )
                st.caption(f"Jawaban Anda: **{ans_lbl}** (Skor: {pts_now}) | Pembahasan Resmi: {q['pembahasan']}")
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
                bobot_info = "Bobot: Skala 1, 2, 3, 4, 5 | Kosong = 0" if curr_q["jenis_tes"] == "TKP" else "Bobot: Benar = 5 | Salah / Kosong = 0"
                st.markdown(f"""
                <div class="bkn-question-bar">
                    <div>
                        <span style="background:#0C4A6E; color:#FFFFFF; padding:4px 10px; border-radius:6px; font-weight:700; font-size:12px;">Soal No. {curr_q['no']} / {total_q}</span>
                        <span style="background:#DCFCE7; color:#166534; padding:4px 9px; border-radius:6px; font-weight:800; font-size:11px; margin-left:6px;">{curr_q['difficulty_level'].upper()}</span>
                        <span style="font-weight:700; color:#1E293B; font-size:12.5px; margin-left:8px;">{curr_q['jenis_tes']} — {curr_q['sub_materi']}</span>
                    </div>
                    <span style="font-size:11px; font-weight:600; color:#64748B;">{bobot_info}</span>
                </div>
                """, unsafe_allow_html=True)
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
                        if active_user:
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
# 9. SKEMA DATABASE ERD & PANDUAN DEPLOYMENT (GITHUB, STREAMLIT & HOSTINGER)
# ==============================================================================
elif selected_role == "9. Skema Database ERD & Panduan Deployment":
    st.title("🗄️ Skema Database Inti (ERD) & Arsitektur Deployment")
    st.caption("Dokumentasi arsitektur relasional SQLite WAL persisten dan struktur 4 folder output siap produksi.")

    tab_erd, tab_deploy = st.tabs([
        "📐 Entity Relationship Diagram (8 Tabel Inti)",
        "🚀 Panduan Upload GitHub, Streamlit Cloud & Hostinger"
    ])

    with tab_erd:
        st.markdown("""
        ```text
        +-----------------------------------+       +---------------------------------------+
        |              users                |       |           master_settings             |
        +-----------------------------------+       +---------------------------------------+
        | PK id (INTEGER)                   |       | PK id (INTEGER)                       |
        | UQ nik (Kode Peserta Otomatis)    |       |    kategori_induk (PAKET/WAKTU/FORMASI)|
        |    nama_lengkap, email, no_hp     |       | UQ kode_item, nama_item               |
        |    password_hash (SHA-256)        |       |    nilai_numerik, keterangan          |
        |    role_tier, mode_disabilitas    |       |    status_aktif                       |
        |    jenis_formasi, status_akun     |       +---------------------------------------+
        |    skor_skd_2024, draft_cat_json  |
        +-----------------+-----------------+       +---------------------------------------+
                          | 1                       |               packages                |
                          |                         +---------------------------------------+
                          | N                       | PK id (INTEGER)                       |
        +-----------------v-----------------+       | UQ kode_paket, nama_paket             |
        |          exam_sessions            |       |    kategori_ujian, akses_tier         |
        +-----------------------------------+       |    jumlah_tryout, jumlah_soal         |
        | PK id (INTEGER)                   |       |    durasi_menit, harga_rp             |
        | FK user_nik -> users.nik          |       |    deskripsi_singkat, status_paket    |
        |    jenis_ujian, waktu_selesai     |       +---------------------------------------+
        |    skor_twk, skor_tiu, skor_tkp   |
        |    skor_skb_murni, skor_skb_akhir |       +---------------------------------------+
        |    status_pg, rekomendasi_ringkas |       |              questions                |
        +-----------------+-----------------+       +---------------------------------------+
                          | 1                       | PK id (INTEGER)                       |
                          |                         | UQ kode_soal, jenis_tes, sub_materi   |
                          | N                       |    difficulty_level (Basic/Int/HOTS)  |
        +-----------------v-----------------+       |    pertanyaan, opsi_a..opsi_e         |
        |       exam_session_answers        |       |    bobot_a..bobot_e, pembahasan       |
        +-----------------------------------+       |    status_soal, created_by            |
        | PK id (INTEGER)                   |       +---------------------------------------+
        | FK session_id -> exam_sessions.id |
        | FK kode_soal -> questions.kode    |       +-------------------+-------------------+
        |    jawaban_user, skor_diperoleh   |       | news_announcements|    audit_logs     |
        |    durasi_detik                   |       +-------------------+-------------------+
        +-----------------------------------+
        ```
        """)
        conn_erd = get_connection()
        stats_tables = []
        for tbl_name in ["users", "packages", "questions", "master_settings", "news_announcements", "exam_sessions", "exam_session_answers", "audit_logs"]:
            cnt = conn_erd.execute(f"SELECT COUNT(*) FROM {tbl_name}").fetchone()[0]
            stats_tables.append({"Nama Tabel": tbl_name, "Jumlah Record Tersimpan": cnt, "Mode Persistensi": "SQLite WAL (Permanen)"})
        conn_erd.close()
        st.dataframe(pd.DataFrame(stats_tables), use_container_width=True, hide_index=True)

    with tab_deploy:
        d1, d2 = st.columns(2)
        with d1:
            with st.container(border=True):
                st.markdown("#### 🐙 Folder `01_Siap_Upload_Github_Streamlit`")
                st.write("Upload seluruh isi folder ini langsung ke **root repositori GitHub** tanpa folder pembungkus tambahan:")
                st.markdown("""
                - `app.py` (Aplikasi utama multi-role)
                - `config_regulasi.py` (KepmenPANRB 674/2026)
                - `database.py` (SQLite WAL & Pengacak soal)
                - `cat_engine.py` (Penilaian & Diagnostik)
                - `requirements.txt` & `.streamlit/config.toml`
                - `Template_Soal_CPNS_2026.xlsx` & `.csv`
                """)
        with d2:
            with st.container(border=True):
                st.markdown("#### 🌐 Folder `02`, `03`, dan `04` (Hostinger & Update Aman)")
                st.markdown("""
                - **`02_Update_Sistem_Tanpa_Ganggu_Data`**: Berisi `migrate_safe.py` untuk backup otomatis & penambahan kolom baru tanpa menghapus data peserta/soal.
                - **`03_Siap_Upload_Hostinger`**: Berisi aplikasi lengkap + `Dockerfile`, `docker-compose.yml`, dan `nginx_hostinger.conf`.
                - **`04_Update_Sistem_Hostinger_Tanpa_Ganggu_Data`**: Berisi `safe_update_hostinger.sh` untuk update VPS Hostinger dengan volume `data_persistent/` tetap aman.
                """)
