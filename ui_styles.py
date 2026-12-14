# ==============================================================================
# MODUL STYLING CSS EKSEKUTIF (PLUS JAKARTA SANS & INTER + PALET RESMI)
# ==============================================================================
import streamlit as st


def inject_custom_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

        :root {
            --deep-navy: #0A192F;
            --indigo: #4F46E5;
            --gold: #F59E0B;
            --teal: #0D9488;
            --bg-light: #F8FAFC;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #0F172A;
        }

        h1, h2, h3, h4, .brand-title {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            letter-spacing: -0.02em;
        }

        .stApp {
            background-color: #F8FAFC;
        }

        /* Hero Banner Deep Navy & Indigo */
        .hero-navy-card {
            background: linear-gradient(135deg, #0A192F 0%, #112240 58%, #312E81 100%);
            color: #FFFFFF;
            padding: 28px 32px;
            border-radius: 20px;
            border: 1px solid rgba(245, 158, 11, 0.35);
            box-shadow: 0 14px 32px rgba(10, 25, 47, 0.16);
            margin-bottom: 18px;
        }

        .hero-gold-card {
            background: linear-gradient(135deg, #0A192F 0%, #1E293B 55%, #78350F 100%);
            color: #FFFFFF;
            padding: 26px 30px;
            border-radius: 20px;
            border: 1.5px solid #F59E0B;
            box-shadow: 0 14px 30px rgba(245, 158, 11, 0.18);
            margin-bottom: 18px;
        }

        .hero-teal-card {
            background: linear-gradient(135deg, #0A192F 0%, #115E59 65%, #0D9488 100%);
            color: #FFFFFF;
            padding: 26px 30px;
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
            margin-bottom: 18px;
        }

        .badge-gold {
            display: inline-block;
            background: rgba(245, 158, 11, 0.18);
            color: #FBBF24;
            border: 1px solid rgba(245, 158, 11, 0.45);
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 700;
            margin-bottom: 8px;
        }

        .metric-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 18px 20px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }

        /* Header CAT BKN Otentik */
        .bkn-cat-header {
            background: linear-gradient(90deg, #0A192F 0%, #0C4A6E 50%, #0A192F 100%);
            color: #FFFFFF;
            padding: 16px 22px;
            border-radius: 14px;
            border-bottom: 4px solid #F59E0B;
            margin-bottom: 14px;
        }

        .bkn-question-box {
            background: #FFFFFF;
            border: 1px solid #CBD5E1;
            border-left: 5px solid #4F46E5;
            border-radius: 12px;
            padding: 20px 22px;
            font-size: 15px;
            line-height: 1.65;
            margin-bottom: 12px;
        }

        /* Optimasi performa di jaringan lambat */
        header[data-testid="stHeader"] {
            background: rgba(248, 250, 252, 0.9);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
