# -*- coding: utf-8 -*-
"""
ui_theme.py
Desain UI Super Elegan: Plus Jakarta Sans & Inter
Palet: Deep Navy #0A192F, Indigo #4F46E5, Gold #F59E0B, Teal #0D9488
Dilengkapi gaya resmi layar ujian Computer Assisted Test (CAT) BKN.
"""
import streamlit as st


def apply_custom_theme():
    """Menerapkan CSS global, tipografi Plus Jakarta Sans & Inter, serta gaya CAT BKN."""
    st.markdown(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {
                --navy: #0A192F;
                --indigo: #4F46E5;
                --gold: #F59E0B;
                --teal: #0D9488;
                --bg: #F8FAFC;
                --surface: #FFFFFF;
                --border: #E2E8F0;
            }
            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif !important;
                color: var(--navy);
            }
            h1, h2, h3, h4, h5, h6 {
                font-family: 'Plus Jakarta Sans', sans-serif !important;
                color: var(--navy);
                letter-spacing: -0.02em;
            }
            .stApp {
                background-color: var(--bg);
            }
            .hero-card {
                background: linear-gradient(135deg, #0A192F 0%, #1E293B 60%, #312E81 100%);
                color: #FFFFFF;
                padding: 2rem;
                border-radius: 16px;
                border-left: 6px solid #F59E0B;
                box-shadow: 0 12px 28px rgba(10, 25, 47, 0.16);
                margin-bottom: 1.25rem;
            }
            .hero-card h1, .hero-card h2, .hero-card p {
                color: #FFFFFF !important;
            }
            .metric-card {
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-top: 4px solid #4F46E5;
                border-radius: 12px;
                padding: 1rem 1.25rem;
                box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            }
            .bkn-header-bar {
                background: #0A192F;
                color: #FFFFFF;
                border-radius: 12px;
                padding: 1rem 1.25rem;
                border-bottom: 4px solid #F59E0B;
                margin-bottom: 1rem;
            }
            .bkn-stat-box {
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding: 0.65rem 0.9rem;
                text-align: center;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            }
            .cat-timer-box {
                background: #0A192F;
                color: #F59E0B;
                font-family: 'Plus Jakarta Sans', sans-serif;
                font-size: 1.35rem;
                font-weight: 800;
                border-radius: 10px;
                padding: 0.5rem 0.9rem;
                text-align: center;
                letter-spacing: 0.04em;
            }
            div.stButton > button[kind="primary"] {
                background-color: #4F46E5 !important;
                border-color: #4F46E5 !important;
                color: #FFFFFF !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
            }
            div.stButton > button[kind="primary"]:hover {
                background-color: #4338CA !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
