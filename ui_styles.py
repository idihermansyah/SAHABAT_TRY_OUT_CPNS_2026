"""
DESIGN SYSTEM ELEGAN — SAHABAT TRY OUT CPNS 2026
Tipografi : Plus Jakarta Sans & Inter
Palet     : Deep Navy (#0A192F), Indigo (#4F46E5), Gold (#F59E0B), Teal (#0D9488)
"""
import streamlit as st


def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0A192F;
    }
    h1, h2, h3, h4, .font-display {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        letter-spacing: -0.02em;
    }
    .stApp {
        background-color: #F8FAFC;
    }
    .glass-topbar {
        background: rgba(255, 255, 255, 0.94);
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 14px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 16px rgba(10, 25, 47, 0.04);
    }
    .hero-banner {
        background: linear-gradient(135deg, #0A192F 0%, #112240 55%, #312E81 100%);
        color: #FFFFFF;
        padding: 28px 30px;
        border-radius: 22px;
        margin-bottom: 18px;
        box-shadow: 0 12px 30px rgba(10, 25, 47, 0.16);
        border: 1px solid rgba(79, 70, 229, 0.35);
    }
    .teal-skb-banner {
        background: linear-gradient(135deg, #0A192F 0%, #134E4A 60%, #0D9488 100%);
        color: #FFFFFF;
        padding: 26px 28px;
        border-radius: 22px;
        margin-bottom: 18px;
        box-shadow: 0 12px 28px rgba(13, 148, 136, 0.18);
    }
    .gold-vip-banner {
        background: linear-gradient(135deg, #0A192F 0%, #1E293B 58%, #92400E 100%);
        color: #FFFFFF;
        padding: 26px 28px;
        border-radius: 22px;
        margin-bottom: 18px;
        border: 1.5px solid #F59E0B;
        box-shadow: 0 12px 30px rgba(245, 158, 11, 0.20);
    }
    .kpi-modern {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 18px;
        padding: 18px 20px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        height: 100%;
    }
    .pkg-card {
        background: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-top: 5px solid #4F46E5;
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 6px 18px rgba(10, 25, 47, 0.05);
        min-height: 225px;
    }
    .pkg-card-skb {
        border-top: 5px solid #0D9488;
    }
    .pkg-card-gold {
        border: 1.5px solid #F59E0B;
        border-top: 5px solid #F59E0B;
        background: linear-gradient(180deg, #FFFBEB 0%, #FFFFFF 45%);
    }
    .bkn-header {
        background: linear-gradient(90deg, #082F49 0%, #0C4A6E 50%, #082F49 100%);
        color: #FFFFFF;
        padding: 16px 22px;
        border-radius: 16px;
        border-bottom: 4px solid #F59E0B;
        margin-bottom: 14px;
    }
    .bkn-question-bar {
        background: #F1F5F9;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .rekom-card {
        background: #FFFFFF;
        border: 1px solid #FECACA;
        border-left: 5px solid #DC2626;
        border-radius: 14px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .rekom-card-med {
        border-color: #FDE68A;
        border-left-color: #F59E0B;
    }
    </style>
    """, unsafe_allow_html=True)
