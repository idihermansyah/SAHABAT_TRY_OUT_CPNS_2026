"""Panel Admin & Operator: 5 Modul CRUD Lengkap dengan Cari, Reset, Filter, Ceklis, Ceklis All, Edit, Hapus."""

import io
import pandas as pd
import streamlit as st
from config_regulasi import DEFAULT_ROLES, TINGKAT_SOAL_OPTIONS, PILIHAN_PAKET_OPTIONS
from database import get_connection, commit_and_close


def render_search_filter_bar(prefix: str, filter_label: str, filter_options: list) -> tuple:
    """Baris pencarian, filter multi-kriteria, dan tombol reset terstandarisasi."""
    q_key = f"{prefix}_search"
    f_key = f"{prefix}_filter"
    c1, c2, c3 = st.columns([3, 2, 1])
    with c1:
        query = st.text_input("🔍 Pencarian", value=st.session_state.get(q_key, ""), key=q_key, placeholder="Ketik kata kunci...")
    with c2:
        selected_filter = st.selectbox(filter_label, ["Semua"] + filter_options, key=f_key)
    with c3:
        st.write("")
        st.write("")
        if st.button("🧹 Reset", key=f"{prefix}_reset", use_container_width=True):
            st.session_state[q_key] = ""
            st.session_state[f_key] = "Semua"
            st.rerun()
    return query.strip().lower(), selected_filter


def render_selectable_grid(prefix: str, df: pd.DataFrame, id_col: str, display_cols: list, table_name: str, on_edit_callback=None):
    """Menampilkan data dengan ceklis satuan, Ceklis All, Batal Ceklis, Edit, Hapus satuan & massal."""
    sel_key = f"{prefix}_selected_ids"
    edit_key = f"{prefix}_editing_id"
    if sel_key not in st.session_state:
        st.session_state[sel_key] = set()
    if edit_key not in st.session_state:
        st.session_state[edit_key] = None

    all_ids = df[id_col].tolist() if not df.empty else []

    b1, b2, b3, b4 = st.columns([1.3, 1.4, 1.8, 3])
    with b1:
        if st.button("☑️ Ceklis All", key=f"{prefix}_chk_all", use_container_width=True):
            st.session_state[sel_key] = set(all_ids)
            st.rerun()
    with b2:
        if st.button("⬜ Batal Ceklis", key=f"{prefix}_unchk_all", use_container_width=True):
            st.session_state[sel_key] = set()
            st.rerun()
    with b3:
        jml = len(st.session_state[sel_key])
        if st.button(f"🗑️ Hapus Terpilih ({jml})", key=f"{prefix}_del_bulk", disabled=(jml == 0), use_container_width=True):
            conn = get_connection()
            placeholders = ",".join(["?"] * jml)
            conn.execute(f"DELETE FROM {table_name} WHERE {id_col} IN ({placeholders})", list(st.session_state[sel_key]))
            commit_and_close(conn)
            st.session_state[sel_key] = set()
            st.success(f"{jml} data berhasil dihapus permanen dari database.")
            st.rerun()

    if df.empty:
        st.info("Tidak ada data yang cocok dengan pencarian/filter.")
        return

    for _, row in df.iterrows():
        rid = int(row[id_col])
        checked = rid in st.session_state[sel_key]
        c_chk, c_info, c_edt, c_del = st.columns([0.5, 6.0, 1.0, 1.0])
        with c_chk:
            new_chk = st.checkbox("", value=checked, key=f"{prefix}_chk_{rid}")
            if new_chk != checked:
                if new_chk:
                    st.session_state[sel_key].add(rid)
                else:
                    st.session_state[sel_key].discard(rid)
                st.rerun()
        with c_info:
            summary = " • ".join([f"**{col}:** {row[col]}" for col in display_cols if col in row])
            st.markdown(summary)
        with c_edt:
            if on_edit_callback and st.button("✏️ Edit", key=f"{prefix}_btn_edit_{rid}", use_container_width=True):
                st.session_state[edit_key] = rid
                st.rerun()
        with c_del:
            if st.button("🗑️ Hapus", key=f"{prefix}_btn_del_{rid}", use_container_width=True):
                conn = get_connection()
                conn.execute(f"DELETE FROM {table_name} WHERE {id_col} = ?", (rid,))
                commit_and_close(conn)
                st.session_state[sel_key].discard(rid)
                if st.session_state[edit_key] == rid:
                    st.session_state[edit_key] = None
                st.success(f"Data #{rid} dihapus dari database.")
                st.rerun()

        if on_edit_callback and st.session_state[edit_key] == rid:
            with st.container(border=True):
                st.caption(f"Mode Edit Data #{rid}")
                on_edit_callback(row.to_dict())
                if st.button("✖️ Batal Edit", key=f"{prefix}_cancel_edit_{rid}"):
                    st.session_state[edit_key] = None
                    st.rerun()


def render_admin_operator_workspace(user_info: dict):
    """Ruang kerja utama Admin & Operator dengan 5 tab CRUD terintegrasi SQLite WAL."""
    st.markdown(f"## 🛡️ Panel Admin & Operator — {user_info.get('nama', 'Admin')}")
    st.caption("Seluruh perubahan pada 5 modul di bawah ini tersimpan otomatis & permanen ke database SQLite (`sahabat_cpns_2026.db`).")
    t1, t2, t3, t4, t5, t6 = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "💳 Pembayaran & Verifikasi",
        "⚙️ Data Induk Sistem",
    ])

    # 1. VERIFIKASI & DATA MEMBER
    with t1:
        st.subheader("👥 Verifikasi & Data Member")
        with st.expander("➕ Tambah Member / Admin Manual"):
            with st.form("form_add_user"):
                u_nama = st.text_input("Nama Lengkap")
                u_email = st.text_input("Email")
                u_pass = st.text_input("Kata Sandi", value="123456")
                u_role = st.selectbox("Role", DEFAULT_ROLES)
                u_paket = st.text_input("Kode Paket Terpilih", value="PKT-SKD-110")
                u_status = st.selectbox("Status", ["Menunggu Verifikasi", "Terverifikasi", "Nonaktif"])
                if st.form_submit_button("Simpan Pengguna", type="primary") and u_nama and u_email:
                    c = get_connection()
                    try:
                        c.execute(
                            "INSERT INTO users (nama, email, password, role, kode_paket_terpilih, status) VALUES (?, ?, ?, ?, ?, ?)",
                            (u_nama.strip(), u_email.strip(), u_pass.strip(), u_role, u_paket.strip(), u_status),
                        )
                        commit_and_close(c)
                        st.success("Pengguna berhasil ditambahkan ke database!")
                        st.rerun()
                    except Exception as exc:
                        c.close()
                        st.error(f"Gagal menambahkan pengguna: {exc}")

        conn = get_connection()
        df_usr = pd.read_sql_query("SELECT id, nama, email, role, kode_paket_terpilih, status FROM users ORDER BY id DESC", conn)
        conn.close()
        q, f_st = render_search_filter_bar("usr", "Filter Status", ["Menunggu Verifikasi", "Terverifikasi", "Nonaktif"])
        if q:
            df_usr = df_usr[df_usr.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_st != "Semua":
            df_usr = df_usr[df_usr["status"] == f_st]

        def edit_user(row):
            with st.form(f"form_edit_usr_{row['id']}"):
                eu_nama = st.text_input("Nama Lengkap", value=row["nama"])
                eu_email = st.text_input("Email", value=row["email"])
                eu_role = st.selectbox("Role", DEFAULT_ROLES, index=DEFAULT_ROLES.index(row["role"]) if row["role"] in DEFAULT_ROLES else 0)
                eu_pkt = st.text_input("Kode Paket Terpilih", value=row.get("kode_paket_terpilih", "PKT-SKD-110"))
                st_opts = ["Menunggu Verifikasi", "Terverifikasi", "Nonaktif"]
                eu_status = st.selectbox("Status", st_opts, index=st_opts.index(row["status"]) if row["status"] in st_opts else 0)
                if st.form_submit_button("💾 Simpan Perubahan Member", type="primary"):
                    c = get_connection()
                    c.execute(
                        "UPDATE users SET nama=?, email=?, role=?, kode_paket_terpilih=?, status=? WHERE id=?",
                        (eu_nama.strip(), eu_email.strip(), eu_role, eu_pkt.strip(), eu_status, int(row["id"])),
                    )
                    commit_and_close(c)
                    st.session_state["usr_editing_id"] = None
                    st.success("Data member berhasil diperbarui!")
                    st.rerun()

        render_selectable_grid("usr", df_usr, "id", ["nama", "email", "role", "kode_paket_terpilih", "status"], "users", edit_user)

    # 2. PENGATURAN PAKET TRY OUT
    with t2:
        st.subheader("📦 Pengaturan Paket Try Out")
        label_ruang_opts = [
            "SKD",
            "SKB",
            "PPPK GURU",
            "PPPK TEKNIS",
            "SEKOLAH KEDINASAN",
        ]
        with st.expander("➕ Tambah Paket Try Out Baru"):
            with st.form("form_add_pkt"):
                cp1, cp2 = st.columns(2)
                with cp1:
                    p_kode = st.text_input("Kode Paket", placeholder="PKT-SKD-BARU")
                    p_nama = st.text_input("Nama Paket", placeholder="SKD 110 Butir Intensif")
                    p_skd = st.selectbox("Label Ruang", label_ruang_opts)
                    p_tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
                with cp2:
                    p_jml_to = st.number_input("Jumlah Try Out", min_value=1, value=5)
                    p_jml_soal = st.number_input("Jumlah Soal", min_value=1, value=110)
                    p_durasi = st.number_input("Durasi (Menit)", min_value=1, value=100)
                    p_harga = st.number_input("Harga (Rp)", min_value=0, value=49000, step=1000)
                if st.form_submit_button("Simpan Paket", type="primary") and p_kode and p_nama:
                    c = get_connection()
                    c.execute(
                        "INSERT OR REPLACE INTO paket_tryout (kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (p_kode.strip(), p_nama.strip(), p_skd.strip(), int(p_jml_to), int(p_jml_soal), int(p_durasi), p_tkt, int(p_harga)),
                    )
                    commit_and_close(c)
                    st.success("Paket Try Out tersimpan di database!")
                    st.rerun()

        conn = get_connection()
        df_pkt = pd.read_sql_query("SELECT id, kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga FROM paket_tryout ORDER BY id DESC", conn)
        conn.close()
        q, f_ptkt = render_search_filter_bar("pkt", "Filter Tingkat", TINGKAT_SOAL_OPTIONS)
        if q:
            df_pkt = df_pkt[df_pkt.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_ptkt != "Semua":
            df_pkt = df_pkt[df_pkt["tingkat_kesulitan"] == f_ptkt]

        def edit_paket(row):
            with st.form(f"form_edit_pkt_{row['id']}"):
                ep1, ep2 = st.columns(2)
                with ep1:
                    e_kode = st.text_input("Kode Paket", value=row["kode_paket"])
                    e_nama = st.text_input("Nama Paket", value=row["nama_paket"])
                    cur_ruang = str(row.get("paket_skd") or "SKD").strip().upper()
                    e_skd = st.selectbox(
                        "Label Ruang",
                        label_ruang_opts,
                        index=label_ruang_opts.index(cur_ruang) if cur_ruang in label_ruang_opts else 0,
                    )
                    cur_tkt = row.get("tingkat_kesulitan") or "Intermediate"
                    e_tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS, index=TINGKAT_SOAL_OPTIONS.index(cur_tkt) if cur_tkt in TINGKAT_SOAL_OPTIONS else 0)
                with ep2:
                    e_jml_to = st.number_input("Jumlah Try Out", min_value=1, value=int(row.get("jumlah_tryout", 1)))
                    e_jml_soal = st.number_input("Jumlah Soal", min_value=1, value=int(row.get("jumlah_soal", 110)))
                    e_durasi = st.number_input("Durasi (Menit)", min_value=1, value=int(row.get("durasi_menit", 100)))
                    e_harga = st.number_input("Harga (Rp)", min_value=0, value=int(row.get("harga", 0)), step=1000)
                if st.form_submit_button("💾 Simpan Perubahan Paket", type="primary"):
                    c = get_connection()
                    c.execute(
                        "UPDATE paket_tryout SET kode_paket=?, nama_paket=?, paket_skd=?, jumlah_tryout=?, jumlah_soal=?, durasi_menit=?, tingkat_kesulitan=?, harga=? WHERE id=?",
                        (e_kode.strip(), e_nama.strip(), e_skd.strip(), int(e_jml_to), int(e_jml_soal), int(e_durasi), e_tkt, int(e_harga), int(row["id"])),
                    )
                    commit_and_close(c)
                    st.session_state["pkt_editing_id"] = None
                    st.success("Paket Try Out berhasil diperbarui!")
                    st.rerun()

        render_selectable_grid("pkt", df_pkt, "id", ["kode_paket", "nama_paket", "paket_skd", "jumlah_soal", "durasi_menit", "tingkat_kesulitan", "harga"], "paket_tryout", edit_paket)

    # 3. BANK SOAL & IMPOR EXCEL
    with t3:
        st.subheader("📚 Bank Soal & Impor Excel")
        with st.expander("📤 Impor Soal dari Excel (.xlsx) / CSV"):
            st.caption("Urutan kolom wajib: `Pilihan Paket`, `kategori`, `tingkat_kesulitan`, `pertanyaan`, `Upload_Gambar_Pertanyaan`, `opsi_a`–`opsi_e`, `kunci`, `Bobot_nilai`, `penjelasan`.")
            df_template = pd.DataFrame([
                {
                    "Pilihan Paket": "SKD",
                    "kategori": "TWK",
                    "tingkat_kesulitan": "Basic / Standard",
                    "pertanyaan": "Contoh soal Basic / Standard (Simulasi Kilat): Dasar negara Indonesia adalah...",
                    "Upload_Gambar_Pertanyaan": "",
                    "opsi_a": "Pancasila",
                    "opsi_b": "UUD 1945",
                    "opsi_c": "Bhinneka Tunggal Ika",
                    "opsi_d": "NKRI",
                    "opsi_e": "Sumpah Pemuda",
                    "kunci": "A",
                    "Bobot_nilai": "5",
                    "penjelasan": "Pancasila merupakan dasar negara Indonesia yang tercantum dalam Pembukaan UUD 1945 alinea keempat.",
                },
                {
                    "Pilihan Paket": "SKD",
                    "kategori": "TIU",
                    "tingkat_kesulitan": "Intermediate",
                    "pertanyaan": "Contoh soal Intermediate (Member Premium): Hasil dari 15 + 25 adalah...",
                    "Upload_Gambar_Pertanyaan": "",
                    "opsi_a": "30",
                    "opsi_b": "35",
                    "opsi_c": "40",
                    "opsi_d": "45",
                    "opsi_e": "50",
                    "kunci": "C",
                    "Bobot_nilai": "5",
                    "penjelasan": "Penjumlahan sederhana: 15 + 25 = 40.",
                },
                {
                    "Pilihan Paket": "SKD",
                    "kategori": "TKP",
                    "tingkat_kesulitan": "HOTS & FR",
                    "pertanyaan": "Contoh soal HOTS & FR (Member Gold): Ketika melihat antrean panjang layanan publik, sikap Anda adalah...",
                    "Upload_Gambar_Pertanyaan": "",
                    "opsi_a": "Menyerobot antrean",
                    "opsi_b": "Mengantre dengan tertib dan membantu mengarahkan lansia",
                    "opsi_c": "Marah-marah",
                    "opsi_d": "Pulang",
                    "opsi_e": "Menyuruh orang lain",
                    "kunci": "B",
                    "Bobot_nilai": "A:1,B:5,C:2,D:3,E:4",
                    "penjelasan": "Mengantre tertib dan membantu lansia mencerminkan nilai pelayanan publik dan empati yang tinggi.",
                },
            ])
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                df_template.to_excel(writer, index=False, sheet_name="Template_Soal")
            excel_bytes = excel_buffer.getvalue()
            csv_bytes = df_template.to_csv(index=False).encode("utf-8")

            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button(
                    label="📥 Download Template Soal (.xlsx)",
                    data=excel_bytes,
                    file_name="template_bank_soal_cpns.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                )
            with col_dl2:
                st.download_button(
                    label="📥 Download Template Soal (.csv)",
                    data=csv_bytes,
                    file_name="template_bank_soal_cpns.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            up_file = st.file_uploader("Unggah berkas soal", type=["xlsx", "csv"], key="uploader_bank_soal")
            if up_file is not None and st.button("🚀 Impor ke Database SQLite", type="primary"):
                try:
                    df_imp = pd.read_csv(up_file) if up_file.name.endswith(".csv") else pd.read_excel(up_file)
                    c = get_connection()
                    inserted = 0
                    for _, r in df_imp.iterrows():
                        raw_img = r.get("Upload_Gambar_Pertanyaan", r.get("gambar_pertanyaan", ""))
                        img_val = "" if pd.isna(raw_img) else str(raw_img).strip()
                        c.execute(
                            "INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (
                                str(r.get("Pilihan Paket", r.get("pilihan_paket", "SKD"))),
                                str(r.get("kategori", "TWK")),
                                str(r.get("tingkat_kesulitan", "Basic / Standard")),
                                str(r.get("pertanyaan", "")),
                                img_val,
                                str(r.get("opsi_a", "")),
                                str(r.get("opsi_b", "")),
                                str(r.get("opsi_c", "")),
                                str(r.get("opsi_d", "")),
                                str(r.get("opsi_e", "")),
                                str(r.get("kunci", "A")),
                                str(r.get("Bobot_nilai", r.get("bobot_nilai", "5"))),
                                str(r.get("penjelasan", r.get("Penjelasan", ""))),
                            ),
                        )
                        inserted += 1
                    commit_and_close(c)
                    st.success(f"✅ Berhasil mengimpor **{inserted} soal** ke dalam database!")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Gagal mengimpor file: {exc}")

        with st.expander("➕ Tambah Soal Manual"):
            with st.form("form_add_soal"):
                cs0, cs1, cs2 = st.columns(3)
                with cs0:
                    s_pkt = st.selectbox("Pilihan Paket", PILIHAN_PAKET_OPTIONS)
                with cs1:
                    s_kat = st.selectbox("Kategori", ["TWK", "TIU", "TKP", "SKB"])
                with cs2:
                    s_tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
                s_tanya = st.text_area("Pertanyaan")
                s_gambar = st.file_uploader("Upload Gambar Pertanyaan (Opsional: PNG/JPG/JPEG)", type=["png", "jpg", "jpeg"], key="add_soal_gambar")
                ca, cb = st.columns(2)
                with ca:
                    oa = st.text_input("Opsi A")
                    ob = st.text_input("Opsi B")
                    oc = st.text_input("Opsi C")
                with cb:
                    od = st.text_input("Opsi D")
                    oe = st.text_input("Opsi E")
                    kunci = st.selectbox("Kunci", ["A", "B", "C", "D", "E"])
                s_bobot = st.text_input("Bobot_nilai", value="5", help="TWK/TIU/SKB: 5 | TKP: A:5,B:4,C:3,D:2,E:1")
                s_penjelasan = st.text_area("Penjelasan Jawaban Benar")
                if st.form_submit_button("Simpan Soal", type="primary") and s_tanya:
                    from database import save_question_image
                    img_saved = save_question_image(s_gambar) if s_gambar is not None else ""
                    c = get_connection()
                    c.execute(
                        "INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (s_pkt, s_kat, s_tkt, s_tanya, img_saved, oa, ob, oc, od, oe, kunci, s_bobot.strip() or "5", s_penjelasan),
                    )
                    commit_and_close(c)
                    st.success("Soal, gambar (jika ada), bobot nilai & penjelasan berhasil disimpan ke database!")
                    st.rerun()

        conn = get_connection()
        df_soal = pd.read_sql_query("SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, gambar_pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan FROM bank_soal ORDER BY id DESC", conn)
        conn.close()
        q, f_tkt = render_search_filter_bar("soal", "Filter Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
        if q:
            df_soal = df_soal[df_soal.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_tkt != "Semua":
            df_soal = df_soal[df_soal["tingkat_kesulitan"] == f_tkt]

        def edit_soal(row):
            with st.form(f"form_edit_soal_{row['id']}"):
                es0, es1, es2 = st.columns(3)
                with es0:
                    cur_pkt = row.get("pilihan_paket") or "SKD"
                    e_pkt = st.selectbox(
                        "Pilihan Paket",
                        PILIHAN_PAKET_OPTIONS,
                        index=PILIHAN_PAKET_OPTIONS.index(cur_pkt) if cur_pkt in PILIHAN_PAKET_OPTIONS else 0,
                    )
                with es1:
                    kat_opts = ["TWK", "TIU", "TKP", "SKB"]
                    cur_kat = row.get("kategori") or "TWK"
                    e_kat = st.selectbox(
                        "Kategori",
                        kat_opts,
                        index=kat_opts.index(cur_kat) if cur_kat in kat_opts else 0,
                    )
                with es2:
                    cur_tkt = row.get("tingkat_kesulitan") or "Basic / Standard"
                    e_tkt = st.selectbox(
                        "Tingkat Kesulitan",
                        TINGKAT_SOAL_OPTIONS,
                        index=TINGKAT_SOAL_OPTIONS.index(cur_tkt) if cur_tkt in TINGKAT_SOAL_OPTIONS else 0,
                    )
                e_tanya = st.text_area("Pertanyaan", value=row.get("pertanyaan", ""))
                e_gambar = st.file_uploader("Upload Gambar Pertanyaan Baru (Opsional)", type=["png", "jpg", "jpeg"], key=f"edit_soal_gambar_{row['id']}")
                cur_gambar = str(row.get("gambar_pertanyaan") or "").strip()
                if cur_gambar:
                    st.caption(f"🖼️ Gambar saat ini: `{cur_gambar}`")
                eca, ecb = st.columns(2)
                with eca:
                    e_oa = st.text_input("Opsi A", value=row.get("opsi_a", ""))
                    e_ob = st.text_input("Opsi B", value=row.get("opsi_b", ""))
                    e_oc = st.text_input("Opsi C", value=row.get("opsi_c", ""))
                with ecb:
                    e_od = st.text_input("Opsi D", value=row.get("opsi_d", ""))
                    e_oe = st.text_input("Opsi E", value=row.get("opsi_e", ""))
                    kunci_opts = ["A", "B", "C", "D", "E"]
                    cur_kunci = str(row.get("kunci", "A")).strip().upper()
                    e_kunci = st.selectbox(
                        "Kunci",
                        kunci_opts,
                        index=kunci_opts.index(cur_kunci) if cur_kunci in kunci_opts else 0,
                    )
                e_bobot = st.text_input("Bobot_nilai", value=str(row.get("bobot_nilai", "5")))
                e_penjelasan = st.text_area("Penjelasan Jawaban Benar", value=row.get("penjelasan", ""))
                if st.form_submit_button("💾 Simpan Perubahan Soal", type="primary"):
                    from database import save_question_image
                    img_final = save_question_image(e_gambar) if e_gambar is not None else cur_gambar
                    c = get_connection()
                    c.execute(
                        "UPDATE bank_soal SET pilihan_paket=?, kategori=?, tingkat_kesulitan=?, pertanyaan=?, gambar_pertanyaan=?, opsi_a=?, opsi_b=?, opsi_c=?, opsi_d=?, opsi_e=?, kunci=?, bobot_nilai=?, penjelasan=? WHERE id=?",
                        (
                            e_pkt,
                            e_kat,
                            e_tkt,
                            e_tanya,
                            img_final,
                            e_oa,
                            e_ob,
                            e_oc,
                            e_od,
                            e_oe,
                            e_kunci,
                            e_bobot.strip() or "5",
                            e_penjelasan,
                            int(row["id"]),
                        ),
                    )
                    commit_and_close(c)
                    st.session_state["soal_editing_id"] = None
                    st.success("Soal berhasil diperbarui dan tersimpan di database!")
                    st.rerun()

        render_selectable_grid("soal", df_soal, "id", ["pilihan_paket", "kategori", "tingkat_kesulitan", "pertanyaan", "gambar_pertanyaan", "kunci", "bobot_nilai", "penjelasan"], "bank_soal", edit_soal)
        st.subheader("📰 Berita & Pengumuman")
        with st.expander("➕ Tambah Berita / Pengumuman"):
            with st.form("form_add_berita"):
                b_judul = st.text_input("Judul")
                b_kat = st.selectbox("Kategori", ["Berita", "Pengumuman"])
                b_isi = st.text_area("Isi")
                if st.form_submit_button("Publikasikan", type="primary") and b_judul:
                    c = get_connection()
                    c.execute("INSERT INTO berita_pengumuman (judul, kategori, isi) VALUES (?, ?, ?)", (b_judul, b_kat, b_isi))
                    commit_and_close(c)
                    st.success("Berita/Pengumuman tersimpan!")
                    st.rerun()

        conn = get_connection()
        df_brt = pd.read_sql_query("SELECT id, judul, kategori, isi FROM berita_pengumuman ORDER BY id DESC", conn)
        conn.close()
        q, f_bkat = render_search_filter_bar("brt", "Filter Kategori", ["Berita", "Pengumuman"])
        if q:
            df_brt = df_brt[df_brt.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_bkat != "Semua":
            df_brt = df_brt[df_brt["kategori"] == f_bkat]

        def edit_berita(row):
            with st.form(f"form_edit_brt_{row['id']}"):
                eb_judul = st.text_input("Judul", value=row["judul"])
                eb_kat_opts = ["Berita", "Pengumuman"]
                cur_bkat = row.get("kategori") or "Berita"
                eb_kat = st.selectbox(
                    "Kategori",
                    eb_kat_opts,
                    index=eb_kat_opts.index(cur_bkat) if cur_bkat in eb_kat_opts else 0,
                )
                eb_isi = st.text_area("Isi", value=row["isi"])
                if st.form_submit_button("💾 Simpan Perubahan Berita", type="primary"):
                    c = get_connection()
                    c.execute(
                        "UPDATE berita_pengumuman SET judul=?, kategori=?, isi=? WHERE id=?",
                        (eb_judul, eb_kat, eb_isi, int(row["id"])),
                    )
                    commit_and_close(c)
                    st.session_state["brt_editing_id"] = None
                    st.success("Berita/Pengumuman berhasil diperbarui!")
                    st.rerun()

        render_selectable_grid("brt", df_brt, "id", ["judul", "kategori"], "berita_pengumuman", edit_berita)

    # 5. PEMBAYARAN & VERIFIKASI (ADMIN & OPERATOR)
    with t5:
        st.subheader("💳 Pembayaran & Verifikasi (Admin & Operator)")
        st.caption("Kelola ketentuan verifikasi WhatsApp dan seluruh saluran rekening/e-wallet yang tampil otomatis di halaman Daftar Member Baru.")
        from database import get_payment_verification_info, save_payment_verification_info
        pay_info = get_payment_verification_info()
        with st.form("form_payment_verification"):
            pv_header = st.text_area(
                "Ketentuan Pendaftaran & Verifikasi",
                value=pay_info["header_info"],
                height=80,
            )
            cpv1, cpv2 = st.columns(2)
            with cpv1:
                pv_wa_disp = st.text_input("Nomor WA Verifikasi (Tampilan)", value=pay_info["wa_display"])
                pv_bri = st.text_input("Rekening BRI Utama", value=pay_info["rek_bri"])
            with cpv2:
                pv_wa_num = st.text_input("Nomor WA Verifikasi (Format 62...)", value=pay_info["wa_number"])
                pv_bsi = st.text_input("Rekening BSI Utama", value=pay_info["rek_bsi"])
            if st.form_submit_button("💾 Simpan Info Pembayaran & Verifikasi", type="primary"):
                save_payment_verification_info(pv_wa_disp, pv_wa_num, pv_header, pv_bri, pv_bsi)
                st.success("Informasi Pembayaran & Verifikasi berhasil diperbarui di database!")
                st.rerun()

        st.markdown("##### ➕ Tambah Saluran Pembayaran / Rekening / E-Wallet Baru")
        with st.form("form_add_payment_channel"):
            pc1, pc2, pc3 = st.columns(3)
            with pc1:
                pc_label = st.text_input("Nama Bank / E-Wallet", placeholder="Contoh: BRI / BSI / DANA / Mandiri")
            with pc2:
                pc_norek = st.text_input("Nomor Rekening / HP", placeholder="Contoh: 5733 0102 0163 535")
            with pc3:
                pc_an = st.text_input("Atas Nama", value="Idi Hermansyah")
            pc_cat = st.text_input("Catatan (Opsional)", value="Kontribusi Pengembangan Sistem")
            if st.form_submit_button("➕ Tambahkan Saluran Pembayaran", type="primary") and pc_label and pc_norek:
                c = get_connection()
                c.execute(
                    "INSERT INTO pembayaran_verifikasi (label_saluran, nomor_rekening, atas_nama, catatan, status) VALUES (?, ?, ?, ?, 'Aktif')",
                    (pc_label.strip(), pc_norek.strip(), pc_an.strip(), pc_cat.strip()),
                )
                commit_and_close(c)
                st.success(f"Saluran pembayaran **{pc_label}** berhasil ditambahkan ke database!")
                st.rerun()

        conn_pv = get_connection()
        df_pv = pd.read_sql_query("SELECT id, label_saluran, nomor_rekening, atas_nama, catatan, status FROM pembayaran_verifikasi ORDER BY id ASC", conn_pv)
        conn_pv.close()
        if not df_pv.empty:
            st.caption("📋 Daftar Saluran Pembayaran Tersimpan:")
            def edit_pv(row):
                with st.form(f"form_edit_pv_{row['id']}"):
                    ep1, ep2, ep3 = st.columns(3)
                    with ep1:
                        e_lbl = st.text_input("Nama Bank / E-Wallet", value=row["label_saluran"])
                    with ep2:
                        e_nrk = st.text_input("Nomor Rekening / HP", value=row["nomor_rekening"])
                    with ep3:
                        e_an = st.text_input("Atas Nama", value=row["atas_nama"])
                    e_cat = st.text_input("Catatan", value=row.get("catatan", ""))
                    e_sts = st.selectbox("Status", ["Aktif", "Nonaktif"], index=0 if row["status"] == "Aktif" else 1)
                    if st.form_submit_button("💾 Simpan Perubahan Saluran", type="primary"):
                        c = get_connection()
                        c.execute(
                            "UPDATE pembayaran_verifikasi SET label_saluran=?, nomor_rekening=?, atas_nama=?, catatan=?, status=? WHERE id=?",
                            (e_lbl.strip(), e_nrk.strip(), e_an.strip(), e_cat.strip(), e_sts, int(row["id"])),
                        )
                        commit_and_close(c)
                        st.session_state["pv_editing_id"] = None
                        st.success("Saluran pembayaran berhasil diperbarui!")
                        st.rerun()
            render_selectable_grid("pv", df_pv, "id", ["label_saluran", "nomor_rekening", "atas_nama", "status"], "pembayaran_verifikasi", edit_pv)

        st.markdown("---")
        st.markdown("##### 🛒 Verifikasi Pembelian / Upgrade Paket Member")
        conn_ord = get_connection()
        df_ord = pd.read_sql_query(
            """
            SELECT p.id, p.user_id, u.nama AS nama_member, u.email, p.kode_paket, p.nama_paket, p.harga, p.status, p.waktu_pesan
            FROM pesanan_paket p
            LEFT JOIN users u ON u.id = p.user_id
            ORDER BY p.id DESC
            """,
            conn_ord,
        )
        conn_ord.close()
        if df_ord.empty:
            st.info("Belum ada pengajuan pembelian paket baru dari member.")
        else:
            for _, o in df_ord.iterrows():
                co1, co2, co3 = st.columns([4.5, 1.5, 1.2])
                with co1:
                    st.markdown(
                        f"**#{o['id']}** • **{o['nama_member']}** (`{o['email']}`) — "
                        f"Paket: **{o['nama_paket']}** (`{o['kode_paket']}`) • Rp {int(o['harga']):,} • "
                        f"Status: **{o['status']}**"
                    )
                with co2:
                    if o["status"] != "Aktif / Terverifikasi":
                        if st.button("✅ Verifikasi & Aktifkan", key=f"btn_acc_ord_{o['id']}", type="primary", use_container_width=True):
                            c = get_connection()
                            c.execute("UPDATE pesanan_paket SET status = 'Aktif / Terverifikasi' WHERE id = ?", (int(o["id"]),))
                            c.execute(
                                "INSERT OR IGNORE INTO member_paket_aktif (user_id, kode_paket) VALUES (?, ?)",
                                (int(o["user_id"]), o["kode_paket"]),
                            )
                            c.execute("UPDATE users SET status = 'Terverifikasi' WHERE id = ?", (int(o["user_id"]),))
                            commit_and_close(c)
                            st.success(f"Paket **{o['nama_paket']}** berhasil ditambahkan & diaktifkan untuk **{o['nama_member']}** tanpa menghapus paket sebelumnya!")
                            st.rerun()
                    else:
                        st.caption("✔️ Sudah Aktif")
                with co3:
                    if st.button("🗑️ Hapus", key=f"btn_del_ord_{o['id']}", use_container_width=True):
                        c = get_connection()
                        c.execute("DELETE FROM pesanan_paket WHERE id = ?", (int(o["id"]),))
                        commit_and_close(c)
                        st.rerun()

    # 6. DATA INDUK SISTEM
    with t6:
        st.subheader("⚙️ Data Induk Sistem")
        conn_ms = get_connection()
        df_ms = pd.read_sql_query("SELECT id, kunci_setting, nilai_setting, keterangan FROM master_settings ORDER BY id ASC", conn_ms)
        conn_ms.close()
        q, _ = render_search_filter_bar("ms", "Filter", [])
        if q:
            df_ms = df_ms[df_ms.apply(lambda r: q in str(r.values).lower(), axis=1)]

        def edit_setting(row):
            with st.form(f"form_edit_ms_{row['id']}"):
                e_kunci = st.text_input("Kunci Setting", value=row["kunci_setting"], disabled=True)
                e_nilai = st.text_input("Nilai Setting", value=row["nilai_setting"])
                e_ket = st.text_input("Keterangan", value=row.get("keterangan", ""))
                if st.form_submit_button("💾 Simpan Perubahan Setting", type="primary"):
                    c = get_connection()
                    c.execute(
                        "UPDATE master_settings SET nilai_setting=?, keterangan=? WHERE id=?",
                        (e_nilai.strip(), e_ket.strip(), int(row["id"])),
                    )
                    commit_and_close(c)
                    st.session_state["ms_editing_id"] = None
                    st.success(f"Setting **{e_kunci}** berhasil diperbarui!")
                    st.rerun()

        render_selectable_grid("ms", df_ms, "id", ["kunci_setting", "nilai_setting", "keterangan"], "master_settings", edit_setting)
