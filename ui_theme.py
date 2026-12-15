# -*- coding: utf-8 -*-
"""
ui_theme.py
Sistem Desain & Tipografi Enterprise untuk Sahabat Try Out CPNS 2026:
- Font Heading : Plus Jakarta Sans
- Font Body    : Inter
- Palet Warna  : Deep Navy (#0A192F), Indigo (#4F46E5), Gold (#F59E0B), Teal (#0D9488)
- Komponen UI  : Hero Banner Eksekutif, Kartu Metrik KPI, Matriks Nomor CAT BKN,
                 Lencana Status & Timer CAT Real-time.
"""

import streamlit as st


def inject_enterprise_css():
    """Menyuntikkan CSS kustom kelas enterprise ke dalam halaman Streamlit."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {
        --deep-navy: #0A192F;
        --navy-light: #112240;
        --indigo: #4F46E5;
        --indigo-hover: #4338CA;
        --gold: #F59E0B;
        --gold-soft: #FEF3C7;
        --teal: #0D9488;
        --teal-soft: #CCFBF1;
        --bg-slate: #F8FAFC;
        --border-subtle: #E2E8F0;
        --text-main: #0A192F;
        --text-muted: #475569;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-main);
    }

    h1, h2, h3, h4, .jakarta-heading {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        letter-spacing: -0.02em;
        color: var(--deep-navy);
    }

    /* Latar Belakang Aplikasi */
    .stApp {
        background-color: var(--bg-slate);
    }

    /* Sidebar Deep Navy Eksekutif */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0A192F 0%, #0F2544 100%);
        color: #F8FAFC;
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    section[data-testid="stSidebar"] * {
        color: #F1F5F9 !important;
    }
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stRadio label {
        color: #CBD5E1 !important;
        font-weight: 500;
    }

    /* Hero Banner Utama */
    .cpns-hero {
        background: linear-gradient(135deg, #0A192F 0%, #172A46 58%, #1E1B4B 100%);
        border-radius: 18px;
        padding: 2rem 2.25rem;
        color: #FFFFFF;
        position: relative;
        overflow: hidden;
        box-shadow: 0 14px 30px -10px rgba(10, 25, 47, 0.35);
        border: 1px solid rgba(79, 70, 229, 0.35);
        margin-bottom: 1.5rem;
    }
    .cpns-hero::after {
        content: "";
        position: absolute;
        top: -40%;
        right: -10%;
        width: 340px;
        height: 340px;
        background: radial-gradient(circle, rgba(245,158,11,0.22) 0%, rgba(13,148,136,0.08) 55%, transparent 75%);
        border-radius: 50%;
        pointer-events: none;
    }
    .cpns-hero-badge {
        display: inline-block;
        background: rgba(245, 158, 11, 0.18);
        border: 1px solid rgba(245, 158, 11, 0.55);
        color: #FCD34D;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.78rem;
        font-weight: 700;
        padding: 0.32rem 0.85rem;
        border-radius: 999px;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        margin-bottom: 0.75rem;
    }
    .cpns-hero-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.95rem;
        font-weight: 800;
        color: #FFFFFF !important;
        margin: 0 0 0.45rem 0;
        line-height: 1.22;
    }
    .cpns-hero-sub {
        font-size: 0.98rem;
        color: #CBD5E1;
        margin: 0;
        max-width: 780px;
        line-height: 1.55;
    }

    /* Kartu Metrik KPI */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: 14px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 4px 12px rgba(10, 25, 47, 0.04);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        height: 100%;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(10, 25, 47, 0.08);
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: var(--text-muted);
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--deep-navy);
        line-height: 1.15;
    }
    .kpi-foot {
        font-size: 0.78rem;
        margin-top: 0.4rem;
        font-weight: 500;
    }

    /* Kartu Paket Try Out */
    .pkg-card {
        background: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-top: 4px solid var(--indigo);
        border-radius: 16px;
        padding: 1.35rem;
        box-shadow: 0 6px 18px rgba(10, 25, 47, 0.05);
        margin-bottom: 1rem;
    }
    .pkg-card.gold {
        border-top-color: var(--gold);
        background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 28%);
    }
    .pkg-card.teal {
        border-top-color: var(--teal);
    }
    .pill-tag {
        display: inline-block;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.74rem;
        font-weight: 700;
    }
    .pill-indigo { background: #EEF2FF; color: #4F46E5; }
    .pill-gold   { background: #FEF3C7; color: #B45309; }
    .pill-teal   { background: #CCFBF1; color: #0F766E; }
    .pill-navy   { background: #E2E8F0; color: #0A192F; }

    /* Kotak Soal CAT BKN */
    .cat-question-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 4px solid #0A192F;
        border-left: 5px solid #4F46E5;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 6px 20px rgba(10, 25, 47, 0.06);
        margin-bottom: 1rem;
    }
    .bkn-header-bar {
        background: linear-gradient(90deg, #0A192F 0%, #172A46 100%);
        color: #FFFFFF;
        border-radius: 12px;
        padding: 0.95rem 1.35rem;
        border-bottom: 4px solid #F59E0B;
        margin-bottom: 0.85rem;
        box-shadow: 0 8px 20px rgba(10, 25, 47, 0.18);
    }
    .bkn-subbar {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 0.65rem 1rem;
        margin-bottom: 0.85rem;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 0.5rem;
        font-size: 0.84rem;
    }
    .bkn-stat-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 0.5rem 0.65rem;
        text-align: center;
        box-shadow: 0 2px 6px rgba(10, 25, 47, 0.04);
    }
    .bkn-stat-title {
        font-size: 0.70rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.03em;
        color: #475569;
    }
    .bkn-stat-num {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.25rem;
        font-weight: 800;
        color: #0A192F;
    }
    .cat-timer-box {
        background: #0A192F;
        color: #F59E0B;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.32rem;
        padding: 0.55rem 0.85rem;
        border-radius: 10px;
        text-align: center;
        border: 2px solid #F59E0B;
        letter-spacing: 0.04em;
    }
    .bkn-briefing-card {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 5px solid #0A192F;
        border-radius: 14px;
        padding: 1.6rem 1.8rem;
        box-shadow: 0 10px 25px rgba(10, 25, 47, 0.08);
        margin-bottom: 1rem;
    }
    .bkn-header-bar {
        background: linear-gradient(90deg, #0A192F 0%, #172A46 100%);
        color: #FFFFFF;
        border-radius: 14px;
        padding: 1rem 1.35rem;
        border-bottom: 4px solid #F59E0B;
        margin-bottom: 1rem;
        box-shadow: 0 8px 20px rgba(10, 25, 47, 0.18);
    }
    .bkn-stat-box {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 0.55rem 0.75rem;
        text-align: center;
    }
    .bkn-stat-title {
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
        color: #475569;
    }
    .bkn-stat-num {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.25rem;
        font-weight: 800;
        color: #0A192F;
    }
    .cat-timer-box {
        background: #0A192F;
        color: #F59E0B;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 800;
        font-size: 1.25rem;
        padding: 0.55rem 0.9rem;
        border-radius: 10px;
        text-align: center;
        border: 2px solid #F59E0B;
    }

    /* Tombol Utama Indigo */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 10px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-weight: 700 !important;
        padding: 0.55rem 1.2rem !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.28) !important;
    }
    .stButton > button[kind="secondary"] {
        border-radius: 10px !important;
        font-weight: 600 !important;
        border: 1px solid #CBD5E1 !important;
    }
    </style>
    """, unsafe_allow_html=True)


def render_hero_banner(badge: str, title: str, subtitle: str):
    """Merender Hero Banner bergaya eksekutif dengan gradien Deep Navy & Indigo."""
    st.markdown(f"""
    <div class="cpns-hero">
        <div class="cpns-hero-badge">{badge}</div>
        <h1 class="cpns-hero-title">{title}</h1>
        <p class="cpns-hero-sub">{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, foot: str, accent_color: str = "#4F46E5"):
    """Merender kartu metrik KPI modern."""
    st.markdown(f"""
    <div class="kpi-card" style="border-left: 4px solid {accent_color};">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-foot" style="color: {accent_color};">{foot}</div>
    </div>
    """, unsafe_allow_html=True)
