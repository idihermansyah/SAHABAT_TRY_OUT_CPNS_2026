# -*- coding: utf-8 -*-
"""
app.py
Aplikasi Utama Sahabat Try Out CPNS 2026 (Multi-Role UI).
"""
import streamlit as st
from config_regulasi import APP_NAME, APP_SUBTITLE
from ui_theme import apply_custom_theme
from cat_engine import render_cat_exam_interface
from admin_panel import render_admin_operator_workspace

st.set_page_config(page_title=APP_NAME, page_icon="🎯", layout="wide")
apply_custom_theme()

if "user_info" not in st.session_state:
    st.session_state["user_info"] = {
        "nama": "Administrator",
        "role": "Admin",
        "kode_paket_terpilih": "PKT-GOLD-VIP",
    }

with st.sidebar:
    st.markdown(f"### 🎯 {APP_NAME}")
    st.caption(APP_SUBTITLE)
    menu = st.radio(
        "Navigasi Utama",
        [
            "🏠 Beranda",
            "⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)",
            "🎯 Ruang Try Out Member",
            "🛡️ Panel Admin & Operator",
        ],
    )

if menu == "🏠 Beranda":
    st.markdown(
        f"""
        <div class="hero-card">
            <h1>{APP_NAME}</h1>
            <p>{APP_SUBTITLE}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("<div class='metric-card'><h3>110 Butir</h3><p>Simulasi SKD Lengkap (TWK, TIU, TKP)</p></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='metric-card'><h3>CAT BKN</h3><p>Antarmuka & Alur Resmi Badan Kepegawaian Negara</p></div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='metric-card'><h3>Multi-Role</h3><p>Integrasi Paket Try Out, Member & Admin</p></div>", unsafe_allow_html=True)

elif menu == "⚡ Simulasi Kilat CAT SKD (10 Soal • 10 Menit)":
    sample_kilat = [
        {"kategori": "TWK", "pertanyaan": f"Contoh soal Simulasi Kilat nomor {i} berstandar HOTS KepmenPANRB 2026.", "opsi": ["A. Opsi A", "B. Opsi B", "C. Opsi C", "D. Opsi D", "E. Opsi E"]}
        for i in range(1, 11)
    ]
    render_cat_exam_interface("Simulasi Kilat CAT SKD (10 Soal • 10 Menit)", sample_kilat, duration_minutes=10, session_prefix="kilat")

elif menu == "🎯 Ruang Try Out Member":
    user = st.session_state["user_info"]
    st.info(f"Paket Terdaftar: **{user.get('kode_paket_terpilih')}** | Role: **{user.get('role')}**")
    sample_member_exam = [
        {"kategori": "TWK" if i <= 30 else ("TIU" if i <= 65 else "TKP"), "pertanyaan": f"Contoh soal Try Out SKD nomor {i} sesuai paket member.", "opsi": ["A. Opsi A", "B. Opsi B", "C. Opsi C", "D. Opsi D", "E. Opsi E"]}
        for i in range(1, 111)
    ]
    render_cat_exam_interface("Ruang Try Out Member — SKD 110 Butir", sample_member_exam, duration_minutes=100, session_prefix="member_skd")

elif menu == "🛡️ Panel Admin & Operator":
    render_admin_operator_workspace(st.session_state["user_info"])
