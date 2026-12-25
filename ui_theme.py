# -*- coding: utf-8 -*-
"""Tema UI Profesional Sahabat Try Out CPNS 2026."""

import streamlit as st
from config_regulasi import COLOR_BG, COLOR_GOLD, COLOR_INDIGO, COLOR_NAVY, COLOR_TEAL


def apply_custom_theme() -> None:
    """Menyuntikkan CSS custom dengan escaping kurung kurawal ganda yang aman."""
    st.markdown(
        f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

            html, body, [class*="css"] {{
                font-family: 'Inter', sans-serif;
            }}
            h1, h2, h3, h4 {{
                font-family: 'Plus Jakarta Sans', sans-serif;
                color: {COLOR_NAVY};
            }}
            .hero-banner {{
                background: linear-gradient(135deg, {COLOR_NAVY} 0%, #172A45 65%, {COLOR_INDIGO} 100%);
                color: #FFFFFF;
                padding: 28px 32px;
                border-radius: 16px;
                border-left: 6px solid {COLOR_GOLD};
                box-shadow: 0 10px 25px rgba(10, 25, 47, 0.18);
                margin-bottom: 20px;
            }}
            .hero-banner h1 {{
                color: #FFFFFF !important;
                margin: 0 0 8px 0;
                font-size: 2rem;
            }}
            .hero-banner p {{
                color: #E2E8F0;
                margin: 4px 0;
                font-size: 0.98rem;
            }}
            .cat-header {{
                background: {COLOR_NAVY};
                color: #FFFFFF;
                padding: 14px 22px;
                border-radius: 12px;
                border-bottom: 4px solid {COLOR_GOLD};
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 16px;
            }}
            .metric-card {{
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-top: 4px solid {COLOR_TEAL};
                border-radius: 12px;
                padding: 16px;
                box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
            }}
            .stApp {{
                background-color: {COLOR_BG};
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )
