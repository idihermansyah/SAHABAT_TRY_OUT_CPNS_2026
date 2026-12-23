"""Styling CSS Premium: Plus Jakarta Sans & Inter, Deep Navy, Indigo, Gold, Teal."""

import streamlit as st
from config_regulasi import THEME


def inject_premium_css():
    """Menyuntikkan Google Fonts dan tema visual kustom ke aplikasi Streamlit."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
            color: {THEME['text_main']};
        }}
        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-weight: 800 !important;
            letter-spacing: -0.02em;
        }}
        .hero-banner {{
            background: linear-gradient(135deg, {THEME['navy']} 0%, {THEME['indigo']} 100%);
            color: #FFFFFF;
            padding: 1.8rem 2rem;
            border-radius: 16px;
            margin-bottom: 1.25rem;
            border-left: 6px solid {THEME['gold']};
            box-shadow: 0 10px 25px -5px rgba(10, 25, 47, 0.2);
        }}
        .hero-title {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.75rem;
            font-weight: 800;
            margin: 0;
        }}
        .hero-sub {{
            color: #E2E8F0;
            margin-top: 0.4rem;
            font-size: 0.95rem;
        }}
        .badge-gold {{
            display: inline-block;
            background: {THEME['gold']};
            color: {THEME['navy']};
            font-weight: 700;
            font-size: 0.75rem;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.5rem;
        }}
        .stButton > button[kind="primary"] {{
            background-color: {THEME['indigo']};
            border: none;
            border-radius: 10px;
            font-weight: 600;
        }}
        .stButton > button[kind="primary"]:hover {{
            background-color: {THEME['teal']};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str, badge: str = "CAT BKN 2026"):
    """Menampilkan banner header modern dengan gradasi Deep Navy & Indigo."""
    st.markdown(
        f"""
        <div class="hero-banner">
            <span class="badge-gold">{badge}</span>
            <div class="hero-title">{title}</div>
            <div class="hero-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
