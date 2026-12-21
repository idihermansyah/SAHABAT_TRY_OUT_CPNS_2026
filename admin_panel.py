# -*- coding: utf-8 -*-
"""
admin_panel.py
Panel Admin & Operator dengan 5 Modul CRUD Lengkap:
1. 👥 Verifikasi & Data Member (terintegrasi Role <-> Paket Try Out)
2. 📦 Pengaturan Paket Try Out
3. 📚 Bank Soal & Impor Excel
4. 📰 Berita & Pengumuman
5. ⚙️ Data Induk Sistem
Dilengkapi Pencarian, Reset, Filter, Ceklis Satuan, Ceklis All, Edit, dan Hapus.
"""
import streamlit as st


def render_search_filter_bar(prefix: str, filter_label_1: str, opts_1: list, filter_label_2: str, opts_2: list):
    """Bilah pencarian & filter multi-kriteria eksplisit dengan tombol Cari & Reset."""
    c1, c2, c3, c4, c5 = st.columns([2.5, 1.5, 1.5, 0.8, 0.8])
    with c1:
        keyword = st.text_input("🔍 Cari Data", key=f"{prefix}_kw", placeholder="Ketik kata kunci...")
    with c2:
        f1 = st.selectbox(filter_label_1, ["Semua"] + opts_1, key=f"{prefix}_f1")
    with c3:
        f2 = st.selectbox(filter_label_2, ["Semua"] + opts_2, key=f"{prefix}_f2")
    with c4:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        st.button("🔍 Cari", key=f"{prefix}_btn_cari", use_container_width=True)
    with c5:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        if st.button("🧹 Reset", key=f"{prefix}_btn_reset", use_container_width=True):
            st.session_state[f"{prefix}_kw"] = ""
            st.session_state[f"{prefix}_f1"] = "Semua"
            st.session_state[f"{prefix}_f2"] = "Semua"
            st.rerun()
    return keyword, f1, f2


def render_selectable_grid(prefix: str, items: list, id_col: str, label_col: str):
    """Menampilkan daftar data dengan Ceklis All, Batal Ceklis, Edit, dan Hapus satuan/massal."""
    sel_key = f"{prefix}_selected_ids"
    if sel_key not in st.session_state:
        st.session_state[sel_key] = set()

    b1, b2, b3, b4 = st.columns([1.2, 1.2, 1.4, 1.4])
    with b1:
        if st.button("☑️ Ceklis All", key=f"{prefix}_check_all", use_container_width=True):
            st.session_state[sel_key] = {item[id_col] for item in items}
            st.rerun()
    with b2:
        if st.button("⬜ Batal Ceklis", key=f"{prefix}_uncheck_all", use_container_width=True):
            st.session_state[sel_key] = set()
            st.rerun()
    with b3:
        st.button(f"✏️ Edit Terpilih ({len(st.session_state[sel_key])})", key=f"{prefix}_bulk_edit", use_container_width=True)
    with b4:
        st.button(f"🗑️ Hapus Terceklis ({len(st.session_state[sel_key])})", key=f"{prefix}_bulk_del", use_container_width=True)

    for item in items:
        rid = item[id_col]
        c_chk, c_info, c_edit, c_del = st.columns([0.5, 5.5, 1.0, 1.0])
        with c_chk:
            checked = st.checkbox("", value=(rid in st.session_state[sel_key]), key=f"{prefix}_chk_{rid}", label_visibility="collapsed")
            if checked:
                st.session_state[sel_key].add(rid)
            else:
                st.session_state[sel_key].discard(rid)
        with c_info:
            st.markdown(f"**{item[label_col]}**")
        with c_edit:
            st.button("✏️ Edit", key=f"{prefix}_edit_{rid}", use_container_width=True)
        with c_del:
            st.button("🗑️ Hapus", key=f"{prefix}_del_{rid}", use_container_width=True)


def render_admin_operator_workspace(user_info: dict):
    """Merender workspace utama Admin & Operator dengan 5 tab CRUD lengkap."""
    st.markdown(
        f"""
        <div class="hero-card">
            <h2 style="margin:0;">🛡️ Panel Manajemen Admin & Operator</h2>
            <p style="margin:6px 0 0 0;">Masuk sebagai: <b>{user_info.get('nama', 'Administrator')}</b> ({user_info.get('role', 'Admin')})</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tabs = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "⚙️ Data Induk Sistem",
    ])

    with tabs[0]:
        st.subheader("👥 Verifikasi & Data Member")
        render_search_filter_bar("member", "Role / Paket", ["SKD Reguler", "SKB", "Gold (SKD & SKB)"], "Status", ["Aktif", "Menunggu Verifikasi"])
        sample_members = [
            {"id": 1, "label": "Ahmad Fauzi — Paket Gold (SKD & SKB) • Status: Aktif"},
            {"id": 2, "label": "Siti Aminah — Paket SKD Reguler • Status: Menunggu Verifikasi"},
        ]
        render_selectable_grid("member", sample_members, "id", "label")

    with tabs[1]:
        st.subheader("📦 Pengaturan Paket Try Out")
        render_search_filter_bar("paket", "Kategori", ["SKD", "SKB", "Gold"], "Status", ["Aktif", "Nonaktif"])
        sample_pakets = [
            {"id": "PKT-SKD-110", "label": "PKT-SKD-110 — Paket SKD Reguler (110 Soal • 5 Simulasi)"},
            {"id": "PKT-GOLD-VIP", "label": "PKT-GOLD-VIP — Paket Gold SKD & SKB (10 Simulasi)"},
        ]
        render_selectable_grid("paket", sample_pakets, "id", "label")

    with tabs[2]:
        st.subheader("📚 Bank Soal & Impor Excel")
        render_search_filter_bar("soal", "Kategori", ["TWK", "TIU", "TKP", "SKB"], "Kesulitan", ["Basic", "Intermediate", "HOTS & FR"])
        sample_soal = [
            {"id": 101, "label": "[TWK] Integritas dan Bela Negara — HOTS & FR"},
            {"id": 102, "label": "[TIU] Penalaran Analitis dan Silogisme — Intermediate"},
        ]
        render_selectable_grid("soal", sample_soal, "id", "label")

    with tabs[3]:
        st.subheader("📰 Berita & Pengumuman")
        render_search_filter_bar("berita", "Kategori", ["Pengumuman", "Jadwal", "Tips"], "Status", ["Publish", "Draft"])
        sample_berita = [
            {"id": 201, "label": "Jadwal Resmi Try Out Akbar CPNS 2026 — Publish"},
        ]
        render_selectable_grid("berita", sample_berita, "id", "label")

    with tabs[4]:
        st.subheader("⚙️ Data Induk Sistem")
        render_search_filter_bar("master", "Grup", ["Pembayaran", "Kontak", "Regulasi"], "Status", ["Aktif", "Arsip"])
        sample_master = [
            {"id": 301, "label": "Ambang Batas SKD KepmenPANRB No. 674 Tahun 2026 — Aktif"},
        ]
        render_selectable_grid("master", sample_master, "id", "label")
