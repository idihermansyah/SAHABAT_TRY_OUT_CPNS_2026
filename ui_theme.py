# ui_theme.py — Tema Premium Plus Jakarta Sans & Inter

import streamlit as st
from config_regulasi import COLOR_NAVY, COLOR_INDIGO, COLOR_GOLD, COLOR_TEAL, COLOR_BG


def apply_theme():
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
            background-color: {COLOR_BG};
        }}
        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', sans-serif;
            color: {COLOR_NAVY};
            font-weight: 700;
        }}
        .hero-card {{
            background: linear-gradient(135deg, {COLOR_NAVY} 0%, #1E293B 55%, {COLOR_INDIGO} 100%);
            color: #FFFFFF;
            padding: 2rem 2.2rem;
            border-radius: 16px;
            box-shadow: 0 12px 30px rgba(10, 25, 47, 0.22);
            margin-bottom: 1.5rem;
        }}
        .hero-card h1 {{
            color: #FFFFFF !important;
            margin-bottom: 0.3rem;
            font-size: 2rem;
        }}
        .hero-badge {{
            display: inline-block;
            background: {COLOR_GOLD};
            color: {COLOR_NAVY};
            font-weight: 700;
            font-size: 0.78rem;
            padding: 0.25rem 0.75rem;
            border-radius: 999px;
            margin-bottom: 0.7rem;
        }}
        .payment-card {{
            background: #FFFFFF;
            border-left: 6px solid {COLOR_GOLD};
            padding: 1rem 1.3rem;
            border-radius: 10px;
            box-shadow: 0 4px 12px rgba(10, 25, 47, 0.06);
            margin-bottom: 1.2rem;
            font-size: 0.94rem;
        }}
        .cat-header {{
            background: {COLOR_NAVY};
            color: #FFFFFF;
            padding: 0.9rem 1.2rem;
            border-radius: 10px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 1rem;
            border-bottom: 4px solid {COLOR_GOLD};
        }}
        .badge-teal {{
            background: {COLOR_TEAL};
            color: #FFFFFF;
            padding: 0.2rem 0.65rem;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 600;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
