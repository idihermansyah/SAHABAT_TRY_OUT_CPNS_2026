# -*- coding: utf-8 -*-
"""
ui_styles.py
Gaya Visual Elegan & Profesional (Identik dengan Pratinjau Landing Page & CAT BKN):
Tipografi : Plus Jakarta Sans & Inter
Palet     : Deep Navy (#0A192F), Indigo (#4F46E5), Gold (#F59E0B), Teal (#0D9488)
Dioptimalkan ringan (CSS murni tanpa aset berat) agar lancar pada jaringan tidak stabil.
"""

import streamlit as st


def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    /* Tipografi Utama: Inter untuk Body, Form, Tabel, & Tombol */
    html, body, [class*="css"], .stMarkdown, .stText, p, label, input, select, textarea, button, td, th {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        color: #1E293B;
        letter-spacing: -0.01em;
    }

    /* Tipografi Display: Plus Jakarta Sans untuk Seluruh Heading & Metrik Utama */
    h1, h2, h3, h4, .font-display, .brand-title, [data-testid="stMetricValue"], [data-testid="stHeadingWithActionElements"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        font-weight: 800 !important;
        letter-spacing: -0.025em !important;
    }

    .stApp {
        background: linear-gradient(180deg, #F8FAFC 0%, #EEF2FF 30%, #F8FAFC 100%);
    }

    /* Glass Navbar Atas */
    .glass-topbar {
        background: rgba(255, 255, 255, 0.92);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(226, 232, 240, 0.9);
        border-radius: 18px;
        padding: 14px 22px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        box-shadow: 0 4px 20px -4px rgba(10, 25, 47, 0.06);
        margin-bottom: 18px;
    }

    /* Hero Banner Deep Navy (#0A192F) + Indigo (#4F46E5) + Gold (#F59E0B) */
    .hero-navy {
        background: linear-gradient(135deg, #0A192F 0%, #172A45 55%, #4F46E5 100%);
        color: #FFFFFF;
        padding: 28px 32px;
        border-radius: 22px;
        border-left: 6px solid #F59E0B;
        box-shadow: 0 14px 30px -6px rgba(10, 25, 47, 0.25);
        margin-bottom: 20px;
    }
    .hero-navy h1 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #FFFFFF !important;
        margin: 8px 0 8px 0;
        font-size: 1.75rem;
        line-height: 1.2;
    }
    .hero-navy p {
        color: #CBD5E1 !important;
        margin: 0;
        font-size: 0.94rem;
        line-height: 1.6;
    }

    /* Hero Split Section ala Landing Page Modern */
    .hero-split-wrap {
        background: linear-gradient(135deg, #F8FAFC 0%, #EEF2FF 55%, #FFFFFF 100%);
        border: 1px solid #E2E8F0;
        border-radius: 24px;
        padding: 28px;
        box-shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08);
        margin-bottom: 20px;
    }
    .hero-gradient-text {
        background: linear-gradient(90deg, #4F46E5, #2563EB);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Kartu Metrik, Mockup Hasil & Paket */
    .pro-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 20px;
        padding: 20px 22px;
        box-shadow: 0 6px 20px -4px rgba(15, 23, 42, 0.05);
        margin-bottom: 14px;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .gold-vip-card {
        background: linear-gradient(145deg, #0A192F 0%, #112240 65%, #451A03 100%);
        color: #FFFFFF !important;
        border: 2px solid #F59E0B;
        border-radius: 20px;
        padding: 20px 22px;
        box-shadow: 0 14px 28px -6px rgba(10, 25, 47, 0.35);
        margin-bottom: 14px;
    }
    .gold-vip-card h4, .gold-vip-card p, .gold-vip-card li, .gold-vip-card strong {
        color: #F8FAFC !important;
    }

    /* Progress Bar SKD Mockup */
    .pg-track {
        width: 100%;
        height: 9px;
        background: #F1F5F9;
        border-radius: 999px;
        overflow: hidden;
        margin-top: 4px;
        margin-bottom: 10px;
    }
    .pg-fill-emerald { height: 100%; background: #10B981; border-radius: 999px; }
    .pg-fill-indigo  { height: 100%; background: #4F46E5; border-radius: 999px; }
    .pg-fill-gold    { height: 100%; background: #F59E0B; border-radius: 999px; }

    /* Badges */
    .badge-indigo {
        background: #EEF2FF;
        color: #4F46E5 !important;
        border: 1px solid #C7D2FE;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        display: inline-block;
    }
    .badge-gold {
        background: #FEF3C7;
        color: #B45309 !important;
        border: 1px solid #FDE68A;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 800;
        display: inline-block;
    }
    .badge-teal {
        background: #CCFBF1;
        color: #0F766E !important;
        border: 1px solid #99F6E4;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        display: inline-block;
    }
    .badge-emerald {
        background: #ECFDF5;
        color: #047857 !important;
        border: 1px solid #A7F3D0;
        padding: 4px 11px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        display: inline-block;
    }

    /* Header Khusus Layar CAT BKN */
    .bkn-header {
        background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
        color: #FFFFFF;
        padding: 16px 22px;
        border-radius: 14px;
        border-bottom: 4px solid #F59E0B;
        box-shadow: 0 8px 20px -4px rgba(8, 47, 73, 0.35);
        margin-bottom: 14px;
    }
    .bkn-header h3, .bkn-header div, .bkn-header strong {
        color: #FFFFFF !important;
    }
    .bkn-question-box {
        background: #FFFFFF;
        border: 1.5px solid #CBD5E1;
        border-radius: 14px;
        padding: 22px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }

    /* Tombol Utama */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%);
        border: none;
        color: #FFFFFF !important;
        font-weight: 600;
        border-radius: 12px;
        padding: 0.55rem 1rem;
        box-shadow: 0 6px 16px -3px rgba(79, 70, 229, 0.35);
    }
    div.stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #4338CA 0%, #3730A3 100%);
    }
    div.stButton > button[kind="secondary"] {
        border-radius: 12px;
        border: 1px solid #CBD5E1;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)
