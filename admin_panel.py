"""Panel Admin & Operator: 5 Modul CRUD Lengkap dengan Cari, Reset, Filter, Ceklis, Ceklis All, Edit, Hapus."""

import io
import pandas as pd
import streamlit as st
from config_regulasi import TINGKAT_SOAL_OPTIONS, PILIHAN_PAKET_OPTIONS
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
    if sel_key not in st.session_state:
        st.session_state[sel_key] = set()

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
            for rid in list(st.session_state[sel_key]):
                conn.execute(f"DELETE FROM {table_name} WHERE {id_col} = ?", (rid,))
            commit_and_close(conn)
            st.session_state[sel_key] = set()
            st.success(f"Berhasil menghapus {jml} data dari database.")
            st.rerun()
    with b4:
        st.caption(f"Total ditampilkan: **{len(df)} data** | Terpilih: **{len(st.session_state[sel_key])}**")

    if df.empty:
        st.info("Tidak ada data yang cocok dengan pencarian/filter.")
        return

    for _, row in df.iterrows():
        rid = row[id_col]
        c_chk, c_info, c_edit, c_del = st.columns([0.5, 6.5, 1.2, 1.2])
        with c_chk:
            checked = st.checkbox("", value=(rid in st.session_state[sel_key]), key=f"{prefix}_chk_{rid}", label_visibility="collapsed")
            if checked:
                st.session_state[sel_key].add(rid)
            else:
                st.session_state[sel_key].discard(rid)
        with c_info:
            summary = " | ".join([f"**{col}:** {row[col]}" for col in display_cols if col in row])
            st.markdown(summary)
        with c_edit:
            if st.button("✏️ Edit", key=f"{prefix}_edit_{rid}", use_container_width=True):
                st.session_state[f"{prefix}_editing_id"] = rid
        with c_del:
            if st.button("🗑️ Hapus", key=f"{prefix}_del_{rid}", use_container_width=True):
                conn = get_connection()
                conn.execute(f"DELETE FROM {table_name} WHERE {id_col} = ?", (rid,))
                commit_and_close(conn)
                st.session_state[sel_key].discard(rid)
                st.success(f"Data ID {rid} dihapus permanen.")
                st.rerun()

        if on_edit_callback and st.session_state.get(f"{prefix}_editing_id") == rid:
            with st.expander(f"📝 Form Edit Data ID #{rid}", expanded=True):
                on_edit_callback(row)


def render_admin_operator_workspace(user_info: dict):
    """Workspace utama Panel Admin & Operator berisi 5 modul manajemen terintegrasi."""
    st.markdown(f"### 🛡️ Panel Admin & Operator — Login sebagai **{user_info.get('nama')}** (`{user_info.get('role')}`)")

    t1, t2, t3, t4, t5 = st.tabs([
        "👥 Verifikasi & Data Member",
        "📦 Pengaturan Paket Try Out",
        "📚 Bank Soal & Impor Excel",
        "📰 Berita & Pengumuman",
        "⚙️ Data Induk Sistem",
    ])

    # 1. VERIFIKASI & DATA MEMBER
    with t1:
        st.subheader("👥 Verifikasi & Data Member (Terintegrasi Paket Try Out)")
        conn = get_connection()
        df_paket_opt = pd.read_sql_query("SELECT kode_paket FROM paket_tryout", conn)
        paket_list = df_paket_opt["kode_paket"].tolist() if not df_paket_opt.empty else ["PKT-SKD-110"]
        df_users = pd.read_sql_query("SELECT id, nama, email, role, kode_paket_terpilih, status FROM users ORDER BY id DESC", conn)
        conn.close()

        q, f_status = render_search_filter_bar("mbr", "Filter Status", ["Terverifikasi", "Menunggu Verifikasi"])
        if q:
            df_users = df_users[df_users.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_status != "Semua":
            df_users = df_users[df_users["status"] == f_status]

        def edit_member(row):
            with st.form(f"form_edit_mbr_{row['id']}"):
                e_nama = st.text_input("Nama", value=row["nama"])
                e_role = st.selectbox("Role / Hak Akses", ["SKD Reguler", "SKD & SKB Gold", "Operator", "Admin"], index=["SKD Reguler", "SKD & SKB Gold", "Operator", "Admin"].index(row["role"]) if row["role"] in ["SKD Reguler", "SKD & SKB Gold", "Operator", "Admin"] else 0)
                e_pkt = st.selectbox("Paket Try Out", paket_list, index=paket_list.index(row["kode_paket_terpilih"]) if row["kode_paket_terpilih"] in paket_list else 0)
                e_status = st.selectbox("Status", ["Terverifikasi", "Menunggu Verifikasi"], index=0 if row["status"] == "Terverifikasi" else 1)
                if st.form_submit_button("💾 Simpan Perubahan", type="primary"):
                    c = get_connection()
                    c.execute("UPDATE users SET nama=?, role=?, kode_paket_terpilih=?, status=? WHERE id=?", (e_nama, e_role, e_pkt, e_status, int(row["id"])))
                    commit_and_close(c)
                    st.session_state["mbr_editing_id"] = None
                    st.success("Data member & paket berhasil diperbarui!")
                    st.rerun()

        render_selectable_grid("mbr", df_users, "id", ["nama", "email", "role", "kode_paket_terpilih", "status"], "users", edit_member)

    # 2. PENGATURAN PAKET TRY OUT
    with t2:
        st.subheader("📦 Pengaturan Paket Try Out")
        st.caption("Kelola paket untuk **Ruang Try Out Member — SKD 110 Butir** beserta pilihan jenis paket & tingkat kesulitan soalnya.")
        with st.expander("➕ Tambah Paket Try Out Baru"):
            with st.form("form_add_paket"):
                cp1, cp2 = st.columns(2)
                with cp1:
                    p_kode = st.text_input("Kode Paket", placeholder="PKT-SKD-NEW")
                    p_nama = st.text_input("Nama Paket", placeholder="SKD 110 Butir Premium")
                    p_skd = st.selectbox("Pilihan Paket", PILIHAN_PAKET_OPTIONS, index=0)
                    p_tkt = st.selectbox("Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS, index=1)
                with cp2:
                    p_to = st.number_input("Jumlah Try Out", min_value=1, max_value=100, value=5)
                    p_jml = st.number_input("Jumlah Soal", min_value=5, max_value=200, value=110)
                    p_dur = st.number_input("Durasi (Menit)", min_value=5, max_value=180, value=100)
                    p_hrg = st.number_input("Harga (Rp)", min_value=0, value=49000, step=1000)
                if st.form_submit_button("Simpan Paket", type="primary"):
                    if p_kode and p_nama:
                        c = get_connection()
                        c.execute(
                            "INSERT OR REPLACE INTO paket_tryout (kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (p_kode.strip(), p_nama.strip(), p_skd, int(p_to), int(p_jml), int(p_dur), p_tkt, int(p_hrg)),
                        )
                        commit_and_close(c)
                        st.success("Paket tersimpan ke database!")
                        st.rerun()

        conn = get_connection()
        df_pkt = pd.read_sql_query(
            "SELECT id, kode_paket, nama_paket, paket_skd, jumlah_tryout, jumlah_soal, durasi_menit, tingkat_kesulitan, harga FROM paket_tryout ORDER BY id DESC",
            conn,
        )
        conn.close()
        q, f_ptkt = render_search_filter_bar("pkt", "Filter Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
        if q:
            df_pkt = df_pkt[df_pkt.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_ptkt != "Semua":
            df_pkt = df_pkt[df_pkt["tingkat_kesulitan"] == f_ptkt]

        def edit_paket(row):
            with st.form(f"form_edit_pkt_{row['id']}"):
                ec1, ec2 = st.columns(2)
                with ec1:
                    e_kode = st.text_input("Kode Paket", value=row["kode_paket"])
                    e_nama = st.text_input("Nama Paket", value=row["nama_paket"])
                    cur_skd = row.get("paket_skd") or "SKD"
                    e_skd = st.selectbox(
                        "Pilihan Paket",
                        PILIHAN_PAKET_OPTIONS,
                        index=PILIHAN_PAKET_OPTIONS.index(cur_skd) if cur_skd in PILIHAN_PAKET_OPTIONS else 0,
                    )
                    cur_tkt = row.get("tingkat_kesulitan") or "Intermediate"
                    e_tkt = st.selectbox(
                        "Tingkat Kesulitan",
                        TINGKAT_SOAL_OPTIONS,
                        index=TINGKAT_SOAL_OPTIONS.index(cur_tkt) if cur_tkt in TINGKAT_SOAL_OPTIONS else 1,
                    )
                with ec2:
                    e_to = st.number_input("Jumlah Try Out", min_value=1, max_value=100, value=int(row.get("jumlah_tryout", 1) or 1))
                    e_jml = st.number_input("Jumlah Soal", min_value=5, max_value=200, value=int(row["jumlah_soal"]))
                    e_dur = st.number_input("Durasi (Menit)", min_value=5, max_value=180, value=int(row["durasi_menit"]))
                    e_hrg = st.number_input("Harga (Rp)", min_value=0, value=int(row["harga"]))
                if st.form_submit_button("💾 Simpan Paket", type="primary"):
                    c = get_connection()
                    c.execute(
                        "UPDATE paket_tryout SET kode_paket=?, nama_paket=?, paket_skd=?, jumlah_tryout=?, jumlah_soal=?, durasi_menit=?, tingkat_kesulitan=?, harga=? WHERE id=?",
                        (e_kode.strip(), e_nama.strip(), e_skd, int(e_to), int(e_jml), int(e_dur), e_tkt, int(e_hrg), int(row["id"])),
                    )
                    commit_and_close(c)
                    st.session_state["pkt_editing_id"] = None
                    st.rerun()

        render_selectable_grid(
            "pkt",
            df_pkt,
            "id",
            ["kode_paket", "nama_paket", "paket_skd", "jumlah_tryout", "jumlah_soal", "durasi_menit", "tingkat_kesulitan", "harga"],
            "paket_tryout",
            edit_paket,
        )

    # 3. BANK SOAL & IMPOR EXCEL
    with t3:
        st.subheader("📚 Bank Soal & Impor Excel")
        with st.expander("📤 Impor Soal dari Excel (.xlsx) / CSV"):
            st.caption("Kolom wajib: `Pilihan Paket`, `kategori`, `tingkat_kesulitan`, `pertanyaan`, `opsi_a`, `opsi_b`, `opsi_c`, `opsi_d`, `opsi_e`, `kunci`, `Bobot_nilai`, `penjelasan`")

            df_template = pd.DataFrame([
                {
                    "Pilihan Paket": "SKD",
                    "kategori": "TWK",
                    "tingkat_kesulitan": "Basic / Standard",
                    "pertanyaan": "Contoh soal Basic / Standard (Simulasi Kilat): Dasar negara Indonesia adalah...",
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
                        c.execute(
                            "INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (
                                str(r.get("Pilihan Paket", r.get("pilihan_paket", "SKD"))),
                                str(r.get("kategori", "TWK")),
                                str(r.get("tingkat_kesulitan", "Basic / Standard")),
                                str(r.get("pertanyaan", "")),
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
                ca, cb = st.columns(2)
                with ca:
                    oa = st.text_input("Opsi A")
                    ob = st.text_input("Opsi B")
                    oc = st.text_input("Opsi C")
                with cb:
                    od = st.text_input("Opsi D")
                    oe = st.text_input("Opsi E")
                    kunci = st.selectbox("Kunci", ["A", "B", "C", "D", "E"])
                s_bobot = st.text_input("Bobot_nilai", value="5", help="TWK/TIU: 5 | TKP: A:5,B:4,C:3,D:2,E:1")
                s_penjelasan = st.text_area("Penjelasan Jawaban Benar")
                if st.form_submit_button("Simpan Soal", type="primary") and s_tanya:
                    c = get_connection()
                    c.execute(
                        "INSERT INTO bank_soal (pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, opsi_a, opsi_b, opsi_c, opsi_d, opsi_e, kunci, bobot_nilai, penjelasan) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (s_pkt, s_kat, s_tkt, s_tanya, oa, ob, oc, od, oe, kunci, s_bobot.strip() or "5", s_penjelasan),
                    )
                    commit_and_close(c)
                    st.success("Soal, bobot nilai & penjelasan berhasil disimpan ke database!")
                    st.rerun()

        conn = get_connection()
        df_soal = pd.read_sql_query("SELECT id, pilihan_paket, kategori, tingkat_kesulitan, pertanyaan, kunci, bobot_nilai, penjelasan FROM bank_soal ORDER BY id DESC", conn)
        conn.close()
        q, f_tkt = render_search_filter_bar("soal", "Filter Tingkat Kesulitan", TINGKAT_SOAL_OPTIONS)
        if q:
            df_soal = df_soal[df_soal.apply(lambda r: q in str(r.values).lower(), axis=1)]
        if f_tkt != "Semua":
            df_soal = df_soal[df_soal["tingkat_kesulitan"] == f_tkt]
        render_selectable_grid("soal", df_soal, "id", ["pilihan_paket", "kategori", "tingkat_kesulitan", "pertanyaan", "kunci", "bobot_nilai", "penjelasan"], "bank_soal")

    # 4. BERITA & PENGUMUMAN
    with t4:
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
        render_selectable_grid("brt", df_brt, "id", ["judul", "kategori"], "berita_pengumuman")

    # 5. DATA INDUK SISTEM
    with t5:
        st.subheader("⚙️ Data Induk Sistem")
        with st.expander("➕ Tambah Parameter Induk"):
            with st.form("form_add_set"):
                k = st.text_input("Kunci Setting")
                v = st.text_input("Nilai Setting")
                ket = st.text_input("Keterangan")
                if st.form_submit_button("Simpan Parameter", type="primary") and k:
                    c = get_connection()
                    c.execute("INSERT OR REPLACE INTO master_settings (kunci_setting, nilai_setting, keterangan) VALUES (?, ?, ?)", (k.strip(), v.strip(), ket.strip()))
                    commit_and_close(c)
                    st.success("Parameter tersimpan!")
                    st.rerun()

        conn = get_connection()
        df_set = pd.read_sql_query("SELECT id, kunci_setting, nilai_setting, keterangan FROM master_settings ORDER BY id DESC", conn)
        conn.close()
        q, _ = render_search_filter_bar("set", "Filter", [])
        if q:
            df_set = df_set[df_set.apply(lambda r: q in str(r.values).lower(), axis=1)]
        render_selectable_grid("set", df_set, "id", ["kunci_setting", "nilai_setting", "keterangan"], "master_settings")
