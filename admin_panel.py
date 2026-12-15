# -*- coding: utf-8 -*-
"""
admin_panel.py
Panel Kontrol Multi-Role untuk Administrator & Operator:
1. Dashboard Analitik Eksekutif & Rekapitulasi Aktivitas
2. Manajemen Member & Verifikasi Pembayaran Aktif/Nonaktif
3. Manajemen Paket Try Out (CRUD Terintegrasi dengan Form Pendaftaran Member)
4. Bank Soal SKD & SKB + Generator Template Excel & Impor Massal (.xlsx)
5. Manajemen Berita & Pengumuman Resmi
6. Pengaturan Data Induk Sistem (Mode Waktu CAT, Jenis Formasi, Paket Keanggotaan)
"""

import io
from datetime import datetime
import pandas as pd
import streamlit as st

from config_regulasi import (
    DIFFICULTY_LEVELS,
    KISI_KISI_SKD_2026,
    KISI_KISI_SKB_2026,
    ADMIN_WA_CONTACT,
    REKENING_PEMBAYARAN,
)
from database import get_connection


def generate_excel_template() -> bytes:
    """Membuat file template Excel (.xlsx) resmi untuk impor massal bank soal SKD & SKB."""
    cols = [
        "kode_soal", "jenis_ujian", "kategori", "sub_materi", "difficulty_level",
        "pertanyaan", "opsi_a", "opsi_b", "opsi_c", "opsi_d", "opsi_e",
        "kunci_jawaban", "bobot_a", "bobot_b", "bobot_c", "bobot_d", "bobot_e", "pembahasan"
    ]
    sample_rows = [
        [
            "TWK-101", "SKD", "TWK", "1) Nasionalisme", "Intermediate (Menengah)",
            "Contoh pertanyaan TWK mengenai wawasan kebangsaan...",
            "Opsi A", "Opsi B (Benar)", "Opsi C", "Opsi D", "Opsi E",
            "B", 0, 5, 0, 0, 0, "Penjelasan lengkap alasan jawaban B benar."
        ],
        [
            "TKP-101", "SKD", "TKP", "1) Pelayanan Publik", "HOTS & FR (Tinggi / Field Report)",
            "Contoh studi kasus pelayanan publik dengan bobot skala 1 sampai 5...",
            "Opsi A (Skor 2)", "Opsi B (Skor 5)", "Opsi C (Skor 1)", "Opsi D (Skor 3)", "Opsi E (Skor 4)",
            "B", 2, 5, 1, 3, 4, "Opsi B mencerminkan pelayanan publik responsif dan tuntas (skor 5)."
        ]
    ]
    df_tpl = pd.DataFrame(sample_rows, columns=cols)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_tpl.to_excel(writer, index=False, sheet_name="Template_Bank_Soal")
    return buf.getvalue()


def render_admin_operator_workspace(user_info: dict):
    """Merender seluruh antarmuka manajemen untuk Admin dan Operator."""
    role = user_info.get("role", "Operator")
    st.markdown(f"## 🛡️ Panel Manajemen {role} — Sahabat Try Out CPNS 2026")
    st.caption(f"Kontak Verifikasi Resmi: WA **{ADMIN_WA_CONTACT}** | Pembayaran: **{REKENING_PEMBAYARAN}**")

    tabs = [
        "📊 Ringkasan Sistem",
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "⚙️ Data Induk Sistem"
    ]
    # Operator dibatasi agar tidak mengubah Data Induk Sistem & penghapusan akun inti
    if role == "Operator":
        tabs = tabs[:5]

    tab_objs = st.tabs(tabs)

    # --------------------------------------------------------------------------
    # TAB 1: RINGKASAN SISTEM
    # --------------------------------------------------------------------------
    with tab_objs[0]:
        conn = get_connection()
        total_users = conn.execute("SELECT COUNT(*) FROM users WHERE role != 'Admin'").fetchone()[0]
        pending_users = conn.execute("SELECT COUNT(*) FROM users WHERE status_akun != 'Aktif'").fetchone()[0]
        total_soal = conn.execute("SELECT COUNT(*) FROM bank_soal").fetchone()[0]
        total_ujian = conn.execute("SELECT COUNT(*) FROM riwayat_ujian").fetchone()[0]
        df_hist = pd.read_sql_query(
            "SELECT nama_peserta, nama_paket, jenis_ujian, skor_twk, skor_tiu, skor_tkp, skor_total, status_kelulusan, waktu_selesai "
            "FROM riwayat_ujian ORDER BY id DESC LIMIT 20", conn
        )
        conn.close()

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Member Terdaftar", f"{total_users} Peserta")
        k2.metric("Menunggu Verifikasi", f"{pending_users} Akun")
        k3.metric("Total Koleksi Bank Soal", f"{total_soal} Butir")
        k4.metric("Total Sesi Ujian CAT", f"{total_ujian} Sesi")

        st.markdown("### 🏆 20 Riwayat Hasil Simulasi CAT Terbaru")
        st.dataframe(df_hist, use_container_width=True, hide_index=True)

    # --------------------------------------------------------------------------
    # TAB 2: VERIFIKASI & DATA MEMBER
    # --------------------------------------------------------------------------
    with tab_objs[1]:
        st.markdown("### 👥 Manajemen Akun & Aktivasi Pembayaran Member")
        conn = get_connection()
        df_users = pd.read_sql_query(
            "SELECT id, nama_lengkap, email, no_wa, role, nama_paket_terpilih, status_akun, mode_waktu_cat, jenis_formasi, created_at "
            "FROM users WHERE role != 'Admin' ORDER BY id DESC", conn
        )
        conn.close()

        st.dataframe(df_users, use_container_width=True, hide_index=True)

        if not df_users.empty:
            st.markdown("#### ⚡ Ubah Status Aktivasi / Role Pengguna")
            c_u1, c_u2, c_u3, c_u4 = st.columns([3, 2, 2, 2])
            with c_u1:
                sel_email = st.selectbox("Pilih Email Pengguna", df_users["email"].tolist())
            with c_u2:
                new_status = st.selectbox("Status Akun", ["Aktif", "Menunggu Verifikasi Admin", "Nonaktif"])
            with c_u3:
                new_role = st.selectbox(
                    "Role / Hak Akses",
                    ["Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)", "Operator"]
                )
            with c_u4:
                st.write("")
                st.write("")
                if st.button("Simpan Perubahan Akun", type="primary", use_container_width=True):
                    conn = get_connection()
                    conn.execute(
                        "UPDATE users SET status_akun = ?, role = ? WHERE email = ?",
                        (new_status, new_role, sel_email)
                    )
                    conn.commit()
                    conn.close()
                    st.success(f"Akun {sel_email} berhasil diperbarui menjadi '{new_status}' ({new_role}).")
                    st.rerun()

    # --------------------------------------------------------------------------
    # TAB 3: PENGATURAN PAKET TRY OUT
    # --------------------------------------------------------------------------
    with tab_objs[2]:
        st.markdown("### 📦 Manajemen Paket Try Out (Terintegrasi dengan Form Registrasi)")
        conn = get_connection()
        df_pkg = pd.read_sql_query("SELECT * FROM paket_tryout ORDER BY id ASC", conn)
        conn.close()
        st.dataframe(df_pkg, use_container_width=True, hide_index=True)

        with st.expander("➕ Tambah / Perbarui Paket Try Out Baru"):
            with st.form("form_paket_baru"):
                p1, p2, p3 = st.columns(3)
                kode_p = p1.text_input("Kode Paket (Unik)", placeholder="PKT-TRYOUT-06")
                nama_p = p2.text_input("Nama Paket", placeholder="Paket Try Out SKD Intensif")
                kat_p = p3.selectbox("Kategori Ujian", ["SKD", "SKB"])

                p4, p5, p6 = st.columns(3)
                role_p = p4.selectbox(
                    "Role Akses",
                    ["Semua Pengunjung", "Member Premium SKD", "Member Premium SKB", "Member Gold (SKD & SKB)"]
                )
                diff_p = p5.selectbox("Tingkat Kesulitan", DIFFICULTY_LEVELS)
                harga_p = p6.number_input("Harga Paket (Rp)", min_value=0, value=99000, step=5000)

                p7, p8, p9 = st.columns(3)
                jml_soal = p7.number_input("Jumlah Soal", min_value=5, max_value=150, value=110)
                durasi_m = p8.number_input("Durasi (Menit)", min_value=5, max_value=180, value=100)
                jml_sim = p9.number_input("Jumlah Kesempatan Simulasi", min_value=1, max_value=50, value=5)

                desk_p = st.text_area("Deskripsi Paket")
                if st.form_submit_button("Simpan Paket Try Out", type="primary"):
                    if kode_p and nama_p:
                        conn = get_connection()
                        conn.execute("""
                        INSERT INTO paket_tryout
                        (kode_paket, nama_paket, kategori_ujian, role_akses, difficulty_level, jumlah_soal, durasi_menit, jumlah_simulasi, harga_rp, status_aktif, deskripsi)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Aktif', ?)
                        ON CONFLICT(kode_paket) DO UPDATE SET
                            nama_paket=excluded.nama_paket,
                            kategori_ujian=excluded.kategori_ujian,
                            role_akses=excluded.role_akses,
                            difficulty_level=excluded.difficulty_level,
                            jumlah_soal=excluded.jumlah_soal,
                            durasi_menit=excluded.durasi_menit,
                            jumlah_simulasi=excluded.jumlah_simulasi,
                            harga_rp=excluded.harga_rp,
                            deskripsi=excluded.deskripsi
                        """, (kode_p.strip(), nama_p.strip(), kat_p, role_p, diff_p, jml_soal, durasi_m, jml_sim, harga_p, desk_p))
                        conn.commit()
                        conn.close()
                        st.success("Paket Try Out berhasil disimpan!")
                        st.rerun()
                    else:
                        st.error("Kode Paket dan Nama Paket wajib diisi.")

    # --------------------------------------------------------------------------
    # TAB 4: BANK SOAL & IMPOR EXCEL
    # --------------------------------------------------------------------------
    with tab_objs[3]:
        st.markdown("### 📚 Manajemen Bank Soal SKD & SKB (KepmenPANRB 674/2026)")
        c_ex1, c_ex2 = st.columns([1, 2])
        with c_ex1:
            st.download_button(
                label="📥 Unduh Template Excel (.xlsx)",
                data=generate_excel_template(),
                file_name="Template_Bank_Soal_CPNS_2026.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )
        with c_ex2:
            uploaded_xlsx = st.file_uploader("Unggah File Bank Soal Excel (.xlsx)", type=["xlsx"])
            if uploaded_xlsx is not None:
                try:
                    df_up = pd.read_excel(uploaded_xlsx)
                    conn = get_connection()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    inserted = 0
                    for _, r in df_up.iterrows():
                        conn.execute("""
                        INSERT INTO bank_soal
                        (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                         opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                         bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(kode_soal) DO UPDATE SET
                            pertanyaan=excluded.pertanyaan,
                            opsi_a=excluded.opsi_a, opsi_b=excluded.opsi_b, opsi_c=excluded.opsi_c,
                            opsi_d=excluded.opsi_d, opsi_e=excluded.opsi_e,
                            kunci_jawaban=excluded.kunci_jawaban,
                            bobot_a=excluded.bobot_a, bobot_b=excluded.bobot_b, bobot_c=excluded.bobot_c,
                            bobot_d=excluded.bobot_d, bobot_e=excluded.bobot_e,
                            pembahasan=excluded.pembahasan
                        """, (
                            str(r["kode_soal"]), str(r["jenis_ujian"]), str(r["kategori"]),
                            str(r["sub_materi"]), str(r["difficulty_level"]), str(r["pertanyaan"]),
                            str(r["opsi_a"]), str(r["opsi_b"]), str(r["opsi_c"]),
                            str(r["opsi_d"]), str(r["opsi_e"]), str(r["kunci_jawaban"]).upper(),
                            int(r.get("bobot_a", 0)), int(r.get("bobot_b", 0)), int(r.get("bobot_c", 0)),
                            int(r.get("bobot_d", 0)), int(r.get("bobot_e", 0)),
                            str(r.get("pembahasan", "")), now_str
                        ))
                        inserted += 1
                    conn.commit()
                    conn.close()
                    st.success(f"✅ Berhasil mengimpor/memperbarui {inserted} butir soal ke database!")
                except Exception as ex:
                    st.error(f"Gagal memproses file Excel: {ex}")

        with st.expander("➕ Input Manual 1 Butir Soal Baru"):
            with st.form("form_soal_manual"):
                s1, s2, s3, s4 = st.columns(4)
                kode_s = s1.text_input("Kode Soal", placeholder="TWK-099")
                jenis_s = s2.selectbox("Jenis Ujian", ["SKD", "SKB"])
                kat_s = s3.selectbox("Kategori", ["TWK", "TIU", "TKP", "SKB"])
                diff_s = s4.selectbox("Level Kesulitan", DIFFICULTY_LEVELS)

                if kat_s in KISI_KISI_SKD_2026:
                    sub_opts = KISI_KISI_SKD_2026[kat_s]
                else:
                    sub_opts = KISI_KISI_SKB_2026
                sub_s = st.selectbox("Sub-Materi Kisi-Kisi Resmi 2026", sub_opts)
                tanya_s = st.text_area("Teks Pertanyaan Soal")

                oa, ob = st.columns(2)
                opsi_a = oa.text_input("Opsi A")
                opsi_b = ob.text_input("Opsi B")
                oc, od, oe = st.columns(3)
                opsi_c = oc.text_input("Opsi C")
                opsi_d = od.text_input("Opsi D")
                opsi_e = oe.text_input("Opsi E")

                kunci_s = st.selectbox("Kunci Jawaban Terbaik", ["A", "B", "C", "D", "E"])
                st.caption("Bobot Opsi (Untuk TWK/TIU/SKB otomatis 5 untuk kunci; untuk TKP isi skala 1-5):")
                ba, bb, bc, bd, be = st.columns(5)
                b_a = ba.number_input("Bobot A", 0, 5, 5 if kunci_s == "A" else 0)
                b_b = bb.number_input("Bobot B", 0, 5, 5 if kunci_s == "B" else 0)
                b_c = bc.number_input("Bobot C", 0, 5, 5 if kunci_s == "C" else 0)
                b_d = bd.number_input("Bobot D", 0, 5, 5 if kunci_s == "D" else 0)
                b_e = be.number_input("Bobot E", 0, 5, 5 if kunci_s == "E" else 0)

                bahas_s = st.text_area("Pembahasan Lengkap")
                if st.form_submit_button("Simpan Butir Soal", type="primary"):
                    if kode_s and tanya_s and opsi_a and opsi_b:
                        conn = get_connection()
                        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        conn.execute("""
                        INSERT OR REPLACE INTO bank_soal
                        (kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, pertanyaan,
                         opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_jawaban,
                         bobot_a, bobot_b, bobot_c, bobot_d, bobot_e, pembahasan, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            kode_s.strip(), jenis_s, kat_s, sub_s, diff_s, tanya_s,
                            opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci_s,
                            b_a, b_b, b_c, b_d, b_e, bahas_s, now_str
                        ))
                        conn.commit()
                        conn.close()
                        st.success(f"Soal {kode_s} berhasil disimpan!")
                        st.rerun()
                    else:
                        st.error("Kode soal, pertanyaan, dan opsi jawaban wajib diisi.")

        conn = get_connection()
        df_soal_list = pd.read_sql_query(
            "SELECT kode_soal, jenis_ujian, kategori, sub_materi, difficulty_level, kunci_jawaban, pertanyaan FROM bank_soal ORDER BY id DESC LIMIT 50",
            conn
        )
        conn.close()
        st.dataframe(df_soal_list, use_container_width=True, hide_index=True)

    # --------------------------------------------------------------------------
    # TAB 5: BERITA & PENGUMUMAN
    # --------------------------------------------------------------------------
    with tab_objs[4]:
        st.markdown("### 📰 Publikasi Berita & Pengumuman Resmi")
        with st.form("form_berita"):
            b_tipe = st.selectbox("Tipe Konten", ["Pengumuman", "Berita", "Info Regulasi BKN"])
            b_judul = st.text_input("Judul Berita / Pengumuman")
            b_ringkas = st.text_input("Ringkasan Singkat")
            b_isi = st.text_area("Isi Lengkap Pengumuman")
            if st.form_submit_button("Terbitkan Pengumuman", type="primary"):
                if b_judul and b_isi:
                    conn = get_connection()
                    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    conn.execute("""
                    INSERT INTO berita_pengumuman (tipe, judul, ringkasan, isi_lengkap, penulis, status_publish, created_at)
                    VALUES (?, ?, ?, ?, ?, 'Terbit', ?)
                    """, (b_tipe, b_judul, b_ringkas, b_isi, user_info.get("nama_lengkap", "Admin"), now_str))
                    conn.commit()
                    conn.close()
                    st.success("Berita/Pengumuman berhasil diterbitkan!")
                    st.rerun()

    # --------------------------------------------------------------------------
    # TAB 6: DATA INDUK SISTEM (KHUSUS ADMIN)
    # --------------------------------------------------------------------------
    if role == "Admin" and len(tab_objs) > 5:
        with tab_objs[5]:
            st.markdown("### ⚙️ Pengaturan Data Induk Terintegrasi")
            conn = get_connection()
            df_ms = pd.read_sql_query("SELECT * FROM master_settings ORDER BY grup_induk, urutan ASC", conn)
            conn.close()
            st.dataframe(df_ms, use_container_width=True, hide_index=True)
