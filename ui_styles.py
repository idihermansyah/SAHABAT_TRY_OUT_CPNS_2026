# -*- coding: utf-8 -*-
"""
ui_styles.py
Gaya Visual Elegan & Profesional:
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
        color: #0A192F;
        letter-spacing: -0.01em;
    }

    /* Tipografi Display: Plus Jakarta Sans untuk Seluruh Heading & Metrik Utama */
    h1, h2, h3, h4, .brand-title, [data-testid="stMetricValue"], [data-testid="stHeadingWithActionElements"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em !important;
    }

    .stApp {
        background-color: #F8FAFC;
    }

    /* Hero Banner Deep Navy (#0A192F) + Indigo (#4F46E5) + Gold (#F59E0B) */
    .hero-navy {
        background: linear-gradient(135deg, #0A192F 0%, #172A45 55%, #4F46E5 100%);
        color: #FFFFFF;
        padding: 26px 30px;
        border-radius: 18px;
        border-left: 6px solid #F59E0B;
        box-shadow: 0 10px 25px -5px rgba(10, 25, 47, 0.25);
        margin-bottom: 18px;
    }
    .hero-navy h1 {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #FFFFFF !important;
        margin: 0 0 6px 0;
        font-size: 1.65rem;
    }
    .hero-navy p {
        color: #CBD5E1 !important;
        margin: 0;
        font-size: 0.92rem;
    }

    /* Kartu Metrik & Paket */
    .pro-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        margin-bottom: 12px;
    }
    .badge-indigo {
        background: #EEF2FF;
        color: #4F46E5;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        display: inline-block;
    }
    .badge-gold {
        background: #FEF3C7;
        color: #B45309;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        display: inline-block;
    }
    .badge-teal {
        background: #CCFBF1;
        color: #0F766E;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        display: inline-block;
    }

    /* Header Khusus Layar CAT BKN */
    .bkn-header {
        background: linear-gradient(90deg, #0A192F 0%, #0F4C81 50%, #0A192F 100%);
        color: #FFFFFF;
        padding: 14px 20px;
        border-radius: 12px;
        border-bottom: 4px solid #F59E0B;
        margin-bottom: 12px;
    }
    .bkn-question-box {
        background: #FFFFFF;
        border: 1.5px solid #CBD5E1;
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    /* Tombol Utama */
    div.stButton > button[kind="primary"] {
        background-color: #4F46E5;
        border-color: #4F46E5;
        color: #FFFFFF;
        font-weight: 600;
        border-radius: 10px;
    }
    div.stButton > button[kind="primary"]:hover {
        background-color: #4338CA;
        border-color: #4338CA;
    }
    </style>
    """, unsafe_allow_html=True)
