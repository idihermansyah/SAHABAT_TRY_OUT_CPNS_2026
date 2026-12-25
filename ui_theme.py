# ui_theme.py
import streamlit as st

def apply_theme():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        :root {
            --navy: #0A192F;
            --indigo: #4F46E5;
            --gold: #F59E0B;
            --teal: #0D9488;
        }
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #0F172A;
        }
        h1, h2, h3, h4 {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 800;
            color: #0A192F;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #4F46E5 0%, #0A192F 100%);
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-weight: 700;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .stButton > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(79, 70, 229, 0.35);
        }
        .hero-card {
            background: linear-gradient(135deg, #0A192F 0%, #1E293B 55%, #4F46E5 100%);
            color: #FFFFFF;
            padding: 2.2rem 2.4rem;
            border-radius: 18px;
            border-bottom: 4px solid #F59E0B;
            box-shadow: 0 14px 30px rgba(10, 25, 47, 0.22);
            margin-bottom: 1.5rem;
        }
        .hero-card h1 {
            color: #FFFFFF !important;
            margin-bottom: 0.4rem;
        }
        .badge-gold {
            display: inline-block;
            background: #F59E0B;
            color: #0A192F;
            padding: 4px 12px;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.78rem;
            letter-spacing: 0.4px;
            margin-bottom: 0.8rem;
        }
        .payment-card {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-left: 5px solid #0D9488;
            border-radius: 12px;
            padding: 1.2rem 1.4rem;
            margin: 1rem 0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
