# -*- coding: utf-8 -*-
"""
app.py
Aplikasi Utama Sahabat Try Out CPNS 2026 - Multi-Role UI
Navigasi Bersih 7 Menu Utama (tanpa kotak pembeda setelah login, tanpa menu 9,
tanpa menu Member Gratis, dan tanpa panel konfigurasi email di UI):
1. UI Dashboard & Portal Umum (1 Try Out 10 Soal SKD langsung bisa dicoba)
2. UI Login & Registrasi Member (Tanpa NIK, Tanpa TPK, + Lupa Password Email OTP)
3. UI Member Premium SKD (5 Try Out • 110 Soal • 100 Menit • Intermediate)
4. UI Member Premium SKB (5 Try Out • 100 Soal • 90 Menit • Intermediate)
5. UI Member Gold (SKD & SKB) (10 Try Out SKD + 5 Try Out SKB • HOTS & FR)
6. UI Member Operator & Admin (CRUD Lengkap + Data Induk Terintegrasi)
7. Simulasi CAT Sistem BKN (Acak Random + Analisis Mendalam)
"""

import pandas as pd
import streamlit as st

from config_regulasi import (
    APP_NAME,
    DEFAULT_ADMIN_EMAIL,
    ADMIN_WA_CONTACT,
    REKENING_PEMBAYARAN,
)
from database import (
    init_db,
    get_connection,
    authenticate_user,
    register_member,
    request_password_reset_email,
    verify_and_reset_password,
    get_master_items,
    get_available_registration_packages,
)
from ui_styles import inject_custom_css
from ui_cat_bkn import render_cat_bkn_interface, start_cat_session
from ui_admin_panel import render_admin_operator_panel

st.set_page_config(
    page_title=APP_NAME,
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Pastikan database & akun Admin Utama langsung aktif otomatis saat aplikasi berjalan
init_db()
inject_custom_css()

if "current_user" not in st.session_state:
    st.session_state.current_user = None
if "active_nav" not in st.session_state:
    st.session_state.active_nav = "1. UI Dashboard & Portal Umum"
if "otp_preview_code" not in st.session_state:
    st.session_state.otp_preview_code = None
if "otp_target_email" not in st.session_state:
    st.session_state.otp_target_email = ""

NAV_OPTIONS = [
    "1. UI Dashboard & Portal Umum",
    "2. UI Login & Registrasi Member",
    "3. UI Member Premium SKD",
    "4. UI Member Premium SKB",
    "5. UI Member Gold (SKD & SKB)",
    "6. UI Member Operator & Admin",
    "7. Simulasi CAT Sistem BKN (Acak Random)"
]

# Sidebar Navigasi Multi-Role UI (Tampilan konsisten sebelum & sesudah login)
with st.sidebar:
    st.markdown(f"""
    <div style="background:#0A192F; padding:16px; border-radius:14px; border-bottom:4px solid #F59E0B; margin-bottom:14px;">
        <h3 style="color:#FFFFFF; margin:0; font-size:1.1rem;">🏆 {APP_NAME}</h3>
        <p style="color:#CBD5E1; font-size:11px; margin:4px 0 0 0;">KepmenPANRB No. 674 Tahun 2026</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.current_user
    if u:
        if st.button("🚪 Keluar (Logout)", use_container_width=True):
            st.session_state.current_user = None
            st.session_state.active_nav = "1. UI Dashboard & Portal Umum"
            st.rerun()

    selected_nav = st.radio(
        "Navigasi Multi-Role UI:",
        NAV_OPTIONS,
        index=NAV_OPTIONS.index(st.session_state.active_nav) if st.session_state.active_nav in NAV_OPTIONS else 0
    )
    if selected_nav != st.session_state.active_nav:
        st.session_state.active_nav = selected_nav
        st.rerun()

    st.markdown("---")
    st.caption(f"Verifikasi Admin:\n\n📧 {DEFAULT_ADMIN_EMAIL}\n\n📱 WA {ADMIN_WA_CONTACT}")


def _go_to_exam(title: str, jenis: str, n_soal: int, durasi: int, diff: str):
    u_cur = st.session_state.get("current_user")
    formasi_u = u_cur.get("jenis_formasi", "Umum") if u_cur else "Umum"
    is_disab = False
    if u_cur and ("Disabilitas" in u_cur.get("mode_waktu_cat", "") or "130" in u_cur.get("mode_waktu_cat", "")):
        is_disab = True
    if is_disab and n_soal in (80, 100, 110):
        durasi = 130 if jenis == "SKD" else 120
    start_cat_session(title, jenis, n_soal, durasi, diff, formasi_u)
    st.session_state.active_nav = "7. Simulasi CAT Sistem BKN (Acak Random)"
    st.rerun()


def _render_user_history_section(user_email: str, jenis_filter: str = None):
    """Menampilkan riwayat hasil try out pribadi peserta dari database SQLite."""
    conn = get_connection()
    if jenis_filter:
        df_h = pd.read_sql_query(
            "SELECT nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb, skor_total, status_kelulusan, waktu_selesai FROM riwayat_ujian WHERE LOWER(user_email)=LOWER(?) AND jenis_ujian=? ORDER BY id DESC LIMIT 10",
            conn, params=[user_email, jenis_filter]
        )
    else:
        df_h = pd.read_sql_query(
            "SELECT nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_skb, skor_total, status_kelulusan, waktu_selesai FROM riwayat_ujian WHERE LOWER(user_email)=LOWER(?) ORDER BY id DESC LIMIT 10",
            conn, params=[user_email]
        )
    conn.close()
    st.markdown("#### 📈 Riwayat Hasil & Progres Skor Anda")
    if df_h.empty:
        st.caption("Belum ada riwayat pengerjaan ujian pada akun ini. Klik salah satu paket di atas untuk memulai.")
    else:
        st.dataframe(df_h, use_container_width=True, hide_index=True)


# ==============================================================================
# ROUTING ANTARMUKA MULTI-ROLE UI
# ==============================================================================
nav = st.session_state.active_nav

# 1. UI DASHBOARD & PORTAL UMUM
if nav == "1. UI Dashboard & Portal Umum":
    st.markdown("""
    <div class="glass-topbar">
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="width:42px; height:42px; border-radius:12px; background:#0A192F; color:#FBBF24; display:flex; align-items:center; justify-content:center; font-size:20px; font-weight:800;">🏆</div>
            <div>
                <div class="font-display" style="font-size:1.18rem; color:#0A192F; line-height:1.1;">Sahabat<span style="color:#4F46E5;">CPNS</span></div>
                <div style="font-size:11px; font-weight:600; color:#64748B;">Try Out CAT Berstandar BKN • TA 2026</div>
            </div>
        </div>
        <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span class="badge-indigo">✨ KepmenPANRB No. 674 Tahun 2026</span>
            <span class="badge-emerald">● Sistem CAT Aktif</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    hero_col1, hero_col2 = st.columns([1.35, 1], gap="large")
    with hero_col1:
        st.markdown("""
        <div class="hero-split-wrap">
            <span class="badge-indigo">✨ Sesuai KepmenPANRB No. 674 Tahun 2026</span>
            <h1 class="font-display" style="font-size:2.05rem; color:#0A192F; line-height:1.18; margin:12px 0;">
                Wujudkan Impian Jadi <span class="hero-gradient-text">ASN Berkualitas</span> Bersama Sahabat CPNS
            </h1>
            <p style="color:#475569; font-size:0.95rem; line-height:1.65; margin-bottom:16px;">
                Simulasi CAT 110 Soal SKD (termasuk materi terbaru <strong>TWK Bahasa Indonesia</strong> &amp; <strong>TIU Penalaran Induktif</strong>) serta SKB 80/100 soal berstandar BKN Tahun Anggaran 2026 dengan pengacakan soal otomatis.
            </p>
            <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; padding-top:14px; border-top:1px solid #E2E8F0;">
                <div>
                    <div class="font-display" style="font-size:1.35rem; color:#0A192F;">145.000+</div>
                    <div style="font-size:11px; color:#64748B; font-weight:500;">Pejuang NIP Aktif</div>
                </div>
                <div>
                    <div class="font-display" style="font-size:1.35rem; color:#4F46E5;">89,4%</div>
                    <div style="font-size:11px; color:#64748B; font-weight:500;">Lulus Passing Grade</div>
                </div>
                <div>
                    <div class="font-display" style="font-size:1.35rem; color:#F59E0B;">4.9/5.0</div>
                    <div style="font-size:11px; color:#64748B; font-weight:500;">Rating Kepuasan</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c_cta1, c_cta2 = st.columns(2)
        with c_cta1:
            if st.button("▶️ Coba 1 Try Out (10 Soal SKD)", type="primary", use_container_width=True):
                _go_to_exam("Simulasi Kilat Dashboard — 1 Try Out SKD (10 Soal • 10 Menit)", "SKD", 10, 10, "SEMUA")
        with c_cta2:
            if st.button("🔐 Masuk / Daftar Paket Member", use_container_width=True):
                st.session_state.active_nav = "2. UI Login & Registrasi Member"
                st.rerun()

    with hero_col2:
        st.markdown("""
        <div class="pro-card" style="padding:24px; border-radius:24px;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; padding-bottom:14px; border-bottom:1px solid #F1F5F9;">
                <div>
                    <span class="badge-emerald">LULUS PASSING GRADE</span>
                    <h4 style="margin:8px 0 0 0; color:#0A192F; font-size:1rem;">Hasil Try Out Nasional #14</h4>
                </div>
                <div style="text-align:right;">
                    <span style="font-size:11px; color:#94A3B8;">Total Skor SKD</span>
                    <div class="font-display" style="font-size:1.65rem; color:#4F46E5; line-height:1.1;">438</div>
                </div>
            </div>
            <div style="margin:16px 0;">
                <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:600;">
                    <span>TWK (Ambang Batas: 65)</span>
                    <span style="color:#059669;">115 / 150</span>
                </div>
                <div class="pg-track"><div class="pg-fill-emerald" style="width:76%;"></div></div>
                <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:600;">
                    <span>TIU (Ambang Batas: 80)</span>
                    <span style="color:#4F46E5;">135 / 175</span>
                </div>
                <div class="pg-track"><div class="pg-fill-indigo" style="width:77%;"></div></div>
                <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:600;">
                    <span>TKP (Ambang Batas: 166)</span>
                    <span style="color:#D97706;">188 / 225</span>
                </div>
                <div class="pg-track"><div class="pg-fill-gold" style="width:83%;"></div></div>
            </div>
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:14px; padding:12px 14px; display:flex; align-items:center; justify-content:space-between;">
                <div style="display:flex; align-items:center; gap:10px;">
                    <div style="width:34px; height:34px; border-radius:10px; background:#FEF3C7; color:#D97706; display:flex; align-items:center; justify-content:center; font-weight:800;">🏅</div>
                    <div>
                        <div style="font-size:12px; font-weight:700; color:#0A192F;">Peringkat Nasional</div>
                        <div style="font-size:11px; color:#64748B;">Top 2% dari 24.810 Peserta</div>
                    </div>
                </div>
                <span class="font-display" style="font-size:0.95rem; color:#0A192F;">#412</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("📋 Struktur Materi & Pembobotan Resmi KepmenPANRB Nomor 674 Tahun 2026")
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-emerald">TWK • 30 SOAL (MAKS 150)</span>
            <h4 style="margin-top:8px;">Tes Wawasan Kebangsaan</h4>
            <p style="font-size:13px; color:#475569;">Nasionalisme, Integritas, Bela Negara, Empat Konsensus Kebangsaan, dan <strong>Bahasa Indonesia</strong>. (Benar +5, Salah/Kosong 0).</p>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-indigo">TIU • 35 SOAL (MAKS 175)</span>
            <h4 style="margin-top:8px;">Tes Intelegensia Umum</h4>
            <p style="font-size:13px; color:#475569;">Verbal (Silogisme, <strong>Penalaran Induktif</strong>, Analitis), Numerik (Berhitung, Deret, Perbandingan Kuantitatif, Cerita), &amp; Figural.</p>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown("""
        <div class="pro-card">
            <span class="badge-gold">TKP • 45 SOAL (MAKS 225)</span>
            <h4 style="margin-top:8px;">Tes Karakteristik Pribadi</h4>
            <p style="font-size:13px; color:#475569;">Pelayanan Publik, Jejaring Kerja, Sosial Budaya, TIK, Profesionalisme, &amp; <strong>Anti Radikalisme</strong>. (Skala 1–5, Tidak Menjawab 0).</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("📦 Katalog Paket Try Out CPNS 2026 Resmi (Terintegrasi Data Induk Admin)")
    conn = get_connection()
    df_paket_portal = pd.read_sql_query(
        "SELECT kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level, jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, deskripsi FROM paket_tryout WHERE status_aktif='Aktif' ORDER BY id ASC",
        conn
    )
    conn.close()

    if not df_paket_portal.empty:
        cols_pk = st.columns(3)
        for idx_p, pk_row in df_paket_portal.iterrows():
            with cols_pk[idx_p % 3]:
                harga_txt = "GRATIS (Uji Coba)" if int(pk_row["harga_rp"]) == 0 else f"Rp {int(pk_row['harga_rp']):,}".replace(",", ".")
                is_gold = "Gold" in pk_row["role_akses"]
                card_cls = "gold-vip-card" if is_gold else "pro-card"
                badge_cls = "badge-gold" if is_gold else ("badge-teal" if pk_row["kategori_ujian"] == "SKB" else "badge-indigo")
                price_color = "#FBBF24" if is_gold else ("#0D9488" if pk_row["kategori_ujian"] == "SKB" else "#4F46E5")
                st.markdown(f"""
                <div class="{card_cls}">
                    <span class="{badge_cls}">{pk_row['role_akses']} • {pk_row['kategori_ujian']}</span>
                    <h4 style="margin-top:10px; margin-bottom:4px;">{pk_row['nama_paket']}</h4>
                    <div class="font-display" style="font-size:1.4rem; color:{price_color}; margin-bottom:8px;">{harga_txt}</div>
                    <p style="font-size:12.5px; line-height:1.55; margin-bottom:4px;">
                        • <strong>{pk_row['jumlah_simulasi']} Paket Simulasi</strong> ({pk_row['jumlah_soal']} Soal • {pk_row['durasi_menit']} Menit)<br>
                        • Tingkat Soal: <strong>{pk_row['difficulty_level']}</strong><br>
                        • {pk_row['deskripsi']}
                    </p>
                </div>
                """, unsafe_allow_html=True)
                if int(pk_row["harga_rp"]) == 0:
                    if st.button(f"▶️ Mulai {pk_row['kode_paket']}", key=f"portal_pk_{pk_row['kode_paket']}", use_container_width=True):
                        _go_to_exam(pk_row["nama_paket"], pk_row["kategori_ujian"], int(pk_row["jumlah_soal"]), int(pk_row["durasi_menit"]), "SEMUA")
                else:
                    if st.button(f"📝 Daftar {pk_row['role_akses']}", key=f"portal_reg_{pk_row['kode_paket']}", type="primary" if is_gold else "secondary", use_container_width=True):
                        st.session_state.active_nav = "2. UI Login & Registrasi Member"
                        st.rerun()

        st.info(
            f"💳 **Informasi Aktivasi Paket Berbayar:** Pembayaran melalui **{REKENING_PEMBAYARAN}** • "
            f"Konfirmasi verifikasi admin ke **{DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}**."
        )

    st.subheader("🎯 Kalibrasi Kognitif Bank Soal (3 Tingkatan Kesulitan)")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown("""
        <div class="pro-card" style="border-left:4px solid #10B981;">
            <span class="badge-emerald">BASIC / STANDARD</span>
            <h4 style="margin-top:8px;">Dasar / Mudah</h4>
            <p style="font-size:12.5px; color:#475569;">Menguji fakta fundamental, definisi langsung, aritmatika sederhana, dan pilihan situasional lugas untuk melatih kecepatan timer CAT 100 menit / 110 soal.</p>
        </div>
        """, unsafe_allow_html=True)
    with d2:
        st.markdown("""
        <div class="pro-card" style="border-left:4px solid #F59E0B;">
            <span class="badge-gold">INTERMEDIATE</span>
            <h4 style="margin-top:8px;">Menengah / Sedang</h4>
            <p style="font-size:12.5px; color:#475569;">Menggabungkan 2–3 konsep sekaligus, penalaran logika atau pola figural multi-langkah, serta perbedaan halus antar-opsi TKP (skala skor 1–5).</p>
        </div>
        """, unsafe_allow_html=True)
    with d3:
        st.markdown("""
        <div class="pro-card" style="border-left:4px solid #E11D48;">
            <span class="badge-indigo">HOTS &amp; FR</span>
            <h4 style="margin-top:8px;">Tinggi / Field Report</h4>
            <p style="font-size:12.5px; color:#475569;">Higher-Order Thinking Skills &amp; soal gaya <em>Field Report</em> (FR) ujian terkini yang menuntut analisis mendalam, sintesis multi-aturan, dan ketelitian tinggi.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("📰 Berita & Pengumuman Terbaru")
    conn = get_connection()
    df_news = pd.read_sql_query(
        "SELECT tipe, judul, ringkasan, isi_lengkap, created_at FROM berita_pengumuman WHERE status_publish='Terbit' ORDER BY id DESC LIMIT 5",
        conn
    )
    conn.close()
    for _, n in df_news.iterrows():
        with st.expander(f"[{n['tipe']}] {n['judul']} ({n['created_at']})"):
            st.write(n["isi_lengkap"])

# 2. UI LOGIN & REGISTRASI MEMBER (TANPA NIK, TANPA TPK, + LUPA PASSWORD EMAIL OTP)
elif nav == "2. UI Login & Registrasi Member":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-indigo">PORTAL AUTENTIKASI TERPADU</span>
        <h1>2. UI Login, Registrasi & Lupa Password Member</h1>
        <p>Registrasi praktis tanpa NIK & tanpa input nilai TPK. Dilengkapi fasilitas Lupa Password yang dikirim langsung ke email pengguna.</p>
    </div>
    """, unsafe_allow_html=True)

    t_login, t_reg, t_lupa = st.tabs([
        "🔑 Masuk (Login)",
        "📝 Registrasi Member Baru (Tanpa NIK)",
        "📧 Lupa Password (Kirim ke Email User)"
    ])

    with t_login:
        with st.form("form_login_portal"):
            lg_email = st.text_input("Alamat Email")
            lg_pass  = st.text_input("Kata Sandi", type="password")
            if st.form_submit_button("Masuk ke Sistem", type="primary"):
                user_obj, msg = authenticate_user(lg_email, lg_pass)
                if msg == "OK" and user_obj:
                    st.session_state.current_user = user_obj
                    role_map = {
                        "Admin": "6. UI Member Operator & Admin",
                        "Operator": "6. UI Member Operator & Admin",
                        "Member Premium SKD": "3. UI Member Premium SKD",
                        "Member Premium SKB": "4. UI Member Premium SKB",
                        "Member Gold (SKD & SKB)": "5. UI Member Gold (SKD & SKB)",
                    }
                    st.session_state.active_nav = role_map.get(user_obj["role"], "1. UI Dashboard & Portal Umum")
                    st.rerun()
                else:
                    st.error(msg)

    with t_reg:
        st.info(
            "💳 **Informasi Pembayaran & Verifikasi Paket Berbayar:**\n\n"
            f"• Pembayaran Melalui **{REKENING_PEMBAYARAN}**\n\n"
            f"• Status awal paket berbayar: **Menunggu verifikasi admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT})**"
        )
        df_paket_admin = get_available_registration_packages()
        df_waktu_induk = get_master_items("MODE_WAKTU_CAT")
        df_formasi_induk = get_master_items("JENIS_FORMASI")

        waktu_opts = (
            df_waktu_induk["label_item"].tolist()
            if not df_waktu_induk.empty
            else ["Reguler (100 Menit SKD / 90 Menit SKB)"]
        )
        formasi_opts = (
            df_formasi_induk["label_item"].tolist()
            if not df_formasi_induk.empty
            else ["Formasi Umum (PG: TWK 65, TIU 80, TKP 166)"]
        )

        paket_records = df_paket_admin.to_dict("records") if not df_paket_admin.empty else []
        paket_display_map = {}
        for rec in paket_records:
            hrg_fmt = f"Rp {int(rec['harga_rp']):,}".replace(",", ".")
            label_opt = (
                f"{rec['nama_paket']} — {hrg_fmt} "
                f"({rec['jumlah_simulasi']}x Simulasi • {rec['jumlah_soal']} Soal • {rec['difficulty_level']})"
            )
            paket_display_map[label_opt] = rec

        if not paket_display_map:
            paket_display_map["Member Premium SKD — Rp 99.000"] = {
                "kode_paket": "PKT-PREM-SKD",
                "nama_paket": "Member Premium SKD",
                "role_akses": "Member Premium SKD",
                "harga_rp": 99000,
                "jumlah_simulasi": 5,
                "jumlah_soal": 110,
                "durasi_menit": 100,
                "difficulty_level": "Intermediate (Menengah)",
                "deskripsi": "Paket standar Member Premium SKD."
            }

        rg_paket_label = st.selectbox(
            "Pilih Paket Keanggotaan (Terintegrasi Real-Time dari Pengaturan Paket Try Out Admin):",
            list(paket_display_map.keys()),
            key="reg_pilih_paket_admin_sync"
        )
        chosen_pkg = paket_display_map[rg_paket_label]
        hrg_preview = f"Rp {int(chosen_pkg['harga_rp']):,}".replace(",", ".")
        st.caption(
            f"📌 **Rincian Paket Terpilih (`{chosen_pkg['kode_paket']}`):** Hak Akses **{chosen_pkg['role_akses']}** • "
            f"Biaya **{hrg_preview}** • {chosen_pkg.get('deskripsi', '')}"
        )

        with st.form("form_registrasi_tanpa_nik"):
            rg_nama = st.text_input("Nama Lengkap & Gelar")
            rg_email = st.text_input("Alamat Email Aktif")
            rg_wa = st.text_input("Nomor WhatsApp Aktif (untuk konfirmasi verifikasi)")
            rg_pass = st.text_input("Buat Kata Sandi (Minimal 6 karakter)", type="password")
            rc1, rc2 = st.columns(2)
            rg_waktu = rc1.selectbox("Mode Waktu CAT (Diktum F.2 & G.3):", waktu_opts)
            rg_formasi = rc2.selectbox("Jenis Penetapan Formasi:", formasi_opts)

            if st.form_submit_button("✅ Daftar Akun Sekarang", type="primary"):
                rg_role = chosen_pkg["role_akses"]
                rg_kode_pk = chosen_pkg["kode_paket"]
                rg_nama_pk = chosen_pkg["nama_paket"]
                hrg_tagihan = f"Rp {int(chosen_pkg['harga_rp']):,}".replace(",", ".")

                ok, info_msg = register_member(
                    rg_nama, rg_email, rg_wa, rg_pass, rg_role, rg_waktu, rg_formasi,
                    kode_paket=rg_kode_pk, nama_paket=rg_nama_pk
                )
                if ok:
                    st.warning(
                        f"⏳ Registrasi **{rg_nama_pk}** (`{rg_kode_pk}` • Hak Akses: **{rg_role}**) berhasil dicatat dengan status **{info_msg}**.\n\n"
                        f"Silakan lakukan transfer sebesar **{hrg_tagihan}** ke **{REKENING_PEMBAYARAN}** dan konfirmasi ke **{DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT}**."
                    )
                else:
                    st.error(info_msg)

    with t_lupa:
        st.write("Masukkan email terdaftar Anda untuk menerima kode verifikasi OTP pengaturan ulang kata sandi.")
        with st.form("form_kirim_otp_email"):
            fp_email = st.text_input("Email Terdaftar Anda", value=st.session_state.get("otp_target_email", ""))
            if st.form_submit_button("📨 Kirim Kode Reset ke Email User", type="primary"):
                ok, msg_otp, fallback_code = request_password_reset_email(fp_email)
                if ok:
                    st.session_state.otp_target_email = fp_email.strip()
                    st.session_state.otp_preview_code = fallback_code
                    st.success(msg_otp)
                    if fallback_code:
                        st.info(f"🔑 **Kode Verifikasi OTP Anda:** `{fallback_code}` (salin kode ini ke kolom verifikasi di bawah).")
                else:
                    st.error(msg_otp)

        with st.form("form_verifikasi_otp_baru"):
            v_email = st.text_input("Konfirmasi Email", value=st.session_state.get("otp_target_email", ""))
            v_otp   = st.text_input("Masukkan 6 Digit Kode OTP", value=st.session_state.get("otp_preview_code") or "")
            v_new_p = st.text_input("Kata Sandi Baru (Minimal 6 karakter)", type="password")
            if st.form_submit_button("🔒 Simpan Kata Sandi Baru"):
                ok_r, msg_r = verify_and_reset_password(v_email, v_otp, v_new_p)
                if ok_r:
                    st.session_state.otp_preview_code = None
                    st.success(msg_r)
                else:
                    st.error(msg_r)

# 3. UI MEMBER PREMIUM SKD
elif nav == "3. UI Member Premium SKD":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-indigo">MEMBER PREMIUM SKD • INTERMEDIATE (MENENGAH)</span>
        <h1>3. UI Member Premium SKD (5 Paket Try Out • 110 Soal • 100 Menit)</h1>
        <p>Dilengkapi 5 Paket Try Out SKD 110 Soal (Durasi 100 Menit) tingkat Intermediate (Menengah) + Analisis Mendalam.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Premium SKD", "Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(
            f"🔒 Paket ini khusus **Member Premium SKD** atau **Member Gold**. "
            f"Silakan daftar/login dan lakukan verifikasi ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT})."
        )
    else:
        for i in range(1, 6):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**Try Out Premium SKD #{i:02d}** — 110 Soal (30 TWK, 35 TIU, 45 TKP) • 100 Menit • *Intermediate (Menengah)*")
            if c2.button(f"▶️ Kerjakan SKD #{i:02d}", key=f"btn_prem_skd_{i}", type="primary", use_container_width=True):
                _go_to_exam(f"Try Out Premium SKD #{i:02d} (Intermediate)", "SKD", 110, 100, "Intermediate (Menengah)")
        st.markdown("---")
        _render_user_history_section(u["email"], "SKD")

# 4. UI MEMBER PREMIUM SKB
elif nav == "4. UI Member Premium SKB":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-teal">MEMBER PREMIUM SKB • INTERMEDIATE (MENENGAH)</span>
        <h1>4. UI Member Premium SKB (5 Paket Try Out • 100 Soal • 90 Menit)</h1>
        <p>Simulasi Seleksi Kompetensi Bidang 100 Soal (Durasi 90 Menit) tingkat Intermediate (Menengah) sesuai Diktum G KepmenPANRB 674/2026.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Premium SKB", "Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(
            f"🔒 Paket ini khusus **Member Premium SKB** atau **Member Gold**. "
            f"Silakan daftar/login dan lakukan verifikasi ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT})."
        )
    else:
        for i in range(1, 6):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**Try Out Premium SKB #{i:02d}** — 100 Soal Kompetensi Bidang • 90 Menit • *Intermediate (Menengah)*")
            if c2.button(f"▶️ Kerjakan SKB #{i:02d}", key=f"btn_prem_skb_{i}", type="primary", use_container_width=True):
                _go_to_exam(f"Try Out Premium SKB #{i:02d} (Intermediate)", "SKB", 100, 90, "Intermediate (Menengah)")
        st.markdown("---")
        _render_user_history_section(u["email"], "SKB")

# 5. UI MEMBER GOLD (SKD & SKB)
elif nav == "5. UI Member Gold (SKD & SKB)":
    st.markdown("""
    <div class="hero-navy">
        <span class="badge-gold">MEMBER GOLD VIP • HOTS & FIELD REPORT (FR)</span>
        <h1>5. UI Member Gold (10 Try Out SKD + 5 Try Out SKB • HOTS & FR)</h1>
        <p>Akses penuh 10 Paket Try Out SKD (110 Soal • 100 Menit) dan 5 Paket Try Out SKB (100 Soal • 90 Menit) tingkat HOTS & FR.</p>
    </div>
    """, unsafe_allow_html=True)

    u = st.session_state.get("current_user")
    if not u or u.get("role") not in ["Member Gold (SKD & SKB)", "Admin", "Operator"]:
        st.warning(
            f"🔒 Paket VIP ini khusus **Member Gold (SKD & SKB)**. "
            f"Silakan registrasi dan konfirmasi pembayaran ke Admin ({DEFAULT_ADMIN_EMAIL} / WA {ADMIN_WA_CONTACT})."
        )
    else:
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.subheader("🏆 10 Try Out SKD — HOTS & FR (110 Soal • 100 Menit)")
            for i in range(1, 11):
                if st.button(f"🔥 Mulai SKD Gold HOTS & FR #{i:02d} (110 Soal)", key=f"gold_skd_{i}", use_container_width=True):
                    _go_to_exam(f"Try Out Gold VIP SKD HOTS & FR #{i:02d}", "SKD", 110, 100, "HOTS & FR (Tinggi / Field Report)")
        with col_g2:
            st.subheader("🎖️ 5 Try Out SKB — HOTS & FR (100 Soal • 90 Menit)")
            for i in range(1, 6):
                if st.button(f"⚡ Mulai SKB Gold HOTS & FR #{i:02d} (100 Soal)", key=f"gold_skb_{i}", use_container_width=True):
                    _go_to_exam(f"Try Out Gold VIP SKB HOTS & FR #{i:02d}", "SKB", 100, 90, "HOTS & FR (Tinggi / Field Report)")
        st.markdown("---")
        _render_user_history_section(u["email"])

# 6. UI MEMBER OPERATOR & ADMIN
elif nav == "6. UI Member Operator & Admin":
    render_admin_operator_panel()

# 7. SIMULASI CAT SISTEM BKN (ACAK RANDOM)
elif nav == "7. Simulasi CAT Sistem BKN (Acak Random)":
    render_cat_bkn_interface()
