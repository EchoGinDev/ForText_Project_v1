"""
app.py
Antarmuka web Streamlit yang rapi dan nyaman dilihat saat presentasi Tugas A (SimHash).
Langsung pakai logic yg udah ada di main.py biar ga duplikat kode.

Cara jalanin:
    streamlit run app.py
"""

from pathlib import Path
import tempfile

import streamlit as st

from main import compare_documents

CORPUS_DIR = Path("corpus")


def get_corpus_files() -> list[Path]:
    """
    Kode ini: Helper pembacaan daftar file korpus untuk dropdown Web UI.
    Fungsi  : Mengambil dan mengurutkan semua file .txt yang ada di folder corpus/.
    Return  : list[Path] -> daftar path file .txt (kosong jika folder corpus/ belum ada).
    """
    if not CORPUS_DIR.exists():
        return []
    return sorted(CORPUS_DIR.glob("*.txt"))


def save_uploaded_temp(uploaded_file) -> str:
    """
    Kode ini: Helper penyimpanan sementara untuk file .txt yang di-upload user di Streamlit.
    Fungsi  : Menulis isi file upload ke temporary file di disk agar bisa dibaca oleh
              compare_documents() yang menerima path file.
    Param   : uploaded_file -> objek UploadedFile dari st.file_uploader().
    Return  : str -> path absolut menuju file sementara (.txt).
    """
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="wb")
    tmp.write(uploaded_file.getvalue())
    tmp.close()
    return tmp.name


def get_verdict_style(result: dict) -> tuple[str, str, str]:
    """
    Kode ini: Helper penentu warna & teks banner kesimpulan agar mudah dibaca saat presentasi.
    Fungsi  : Memetakan persentase kemiripan ke warna aksen (hex), background lembut (hex),
              dan ringkasan penjelasan singkat.
    Param   : result (dict) -> hasil dari compare_documents().
    Return  : tuple[str, str, str] -> (warna_border, warna_bg, deskripsi_singkat).
    """
    pct = result["similarity_pct"]
    if pct == 100.0:
        return (
            "#B91C1C",
            "#FEF2F2",
            "Seluruh kalimat pada kedua dokumen memiliki fingerprint identik (Hamming = 0).",
        )
    if pct >= 50.0:
        return (
            "#B45309",
            "#FFFBEB",
            "Sebagian besar kalimat terdeteksi mirip di bawah ambang Hamming.",
        )
    if pct > 0.0:
        return (
            "#D97706",
            "#FFFBEB",
            "Ditemukan beberapa kalimat yang mirip/identik di antara kedua dokumen.",
        )
    return (
        "#15803D",
        "#F0FDF4",
        "Tidak ditemukan pasangan kalimat mirip di bawah ambang Hamming.",
    )


def build_sorted_table_rows(rows: list[dict], threshold: int) -> list[dict]:
    """
    Kode ini: Helper pemformat data tabel sortir desimal untuk st.dataframe().
    Fungsi  : Mengubah daftar record hasil sort_and_check_adjacent() menjadi baris tabel siap tampil
              (No, ID, Desimal, Adj Hamming, dan label Keterangan).
    Param   : rows (list[dict]) -> data terurut; threshold (int) -> ambang Hamming.
    Return  : list[dict] -> daftar baris siap dirender oleh st.dataframe().
    """
    table_rows = []
    for row in rows:
        h = row["adj_hamming"]
        if h is None:
            h_str, note = "-", "-"
        elif h == 0:
            h_str, note = str(h), "IDENTIK"
        elif h < threshold:
            h_str, note = str(h), "MIRIP (< ambang)"
        else:
            h_str, note = str(h), "Beda"
        table_rows.append({
            "No": row["sorted_index"],
            "ID": row["id"],
            "Desimal": row["decimal"],
            "Adj Hamming": h_str,
            "Keterangan": note,
        })
    return table_rows


def inject_presentation_css() -> None:
    """
    Kode ini: Styling CSS ringan agar tampilan bersih, lega, dan nyaman dilihat di proyektor.
    Fungsi  : Merapikan jarak atas halaman, kartu metrik, tab navigasi bergaya pill hijau,
              serta badge status IDENTIK / MIRIP.
    Return  : None.
    """
    st.markdown(
        """
        <style>
        .block-container {
            padding-top: 1.6rem;
            padding-bottom: 2.5rem;
            max-width: 1180px;
        }
        /* Header banner bersih */
        .hero-box {
            background: linear-gradient(135deg, #14532D 0%, #15803D 100%);
            color: #FFFFFF;
            padding: 1.35rem 1.7rem;
            border-radius: 0.9rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 14px rgba(20, 83, 45, 0.14);
        }
        .hero-tag {
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #BBF7D0;
            margin-bottom: 0.25rem;
        }
        .hero-title {
            font-size: 1.7rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.25;
        }
        .hero-sub {
            font-size: 0.95rem;
            color: #DCFCE7;
            margin-top: 0.35rem;
            margin-bottom: 0;
        }
        /* Kartu metrik rapi & high-contrast */
        div[data-testid="stMetric"] {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 0.75rem;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.85rem;
            color: #475569;
            font-weight: 600;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.65rem;
            color: #0F172A;
            font-weight: 700;
        }
        /* Banner kesimpulan */
        .verdict-box {
            border-radius: 0.75rem;
            padding: 1rem 1.25rem;
            margin: 0.9rem 0 1.1rem 0;
        }
        .verdict-title {
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0 0 0.2rem 0;
        }
        .verdict-desc {
            font-size: 0.92rem;
            margin: 0;
            color: #334155;
        }
        /* Badge kalimat */
        .badge-identik {
            background-color: #FEE2E2;
            color: #B91C1C;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        .badge-mirip {
            background-color: #FEF3C7;
            color: #B45309;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
        }
        /* Tab navigasi bergaya pill */
        div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
            flex-wrap: wrap;
            gap: 0.45rem;
            border-bottom: none;
            margin-bottom: 0.6rem;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            font-size: 0.92rem;
            font-weight: 600;
            padding: 0.5rem 0.95rem;
            border-radius: 0.6rem;
            border: 1px solid #CBD5E1;
            background-color: #FFFFFF;
            color: #334155;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
            border-color: #15803D;
            background-color: #DCFCE7;
            color: #14532D;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_app() -> None:
    """
    Kode ini: Fungsi utama antarmuka Web UI Streamlit (`streamlit run app.py`).
    Fungsi  : Merender tampilan bersih untuk presentasi: header, panel pengaturan sidebar,
              kartu pemilih 2 dokumen, metrik + kesimpulan visual, ringkasan iterasi/geser bit,
              serta 6 tab detail analisis (dengan opsi tampilkan semua untuk mode presentasi).
    Return  : None.
    """
    st.set_page_config(
        page_title="Deteksi Duplikat SimHash — Tugas A",
        page_icon="🔍",
        layout="wide",
    )
    inject_presentation_css()

    # Header utama bergaya banner bersih
    st.markdown(
        """
        <div class="hero-box">
            <div class="hero-tag">Forensic Text (IT9443)  •  Tugas Pemrograman Akhir A</div>
            <h1 class="hero-title">Deteksi Duplikat &amp; Hampir Duplikat Dokumen (SimHash)</h1>
            <p class="hero-sub">Perbandingan teks berbasis fingerprint SimHash, jarak Hamming (XOR), rotasi 2-bit, dan persentase kemiripan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar ringkas & fokus ke pengaturan demo
    with st.sidebar:
        st.subheader("Pengaturan Algoritma")
        bit_size = st.selectbox(
            "Dimensi Bit SimHash",
            [16, 32, 64],
            index=1,
            help="Panjang bit fingerprint tiap kalimat (standar: 32-bit).",
        )
        threshold = st.slider(
            "Ambang Jarak Hamming (<)",
            min_value=1,
            max_value=16,
            value=6,
            help="Pasangan kalimat dengan jarak Hamming di bawah nilai ini dianggap mirip.",
        )
        shingle_mode = st.selectbox(
            "Mode Shingle",
            ["unigram", "bigram", "unigram+bigram"],
            index=0,
            help="Pecahan kata per kalimat sebelum di-hash.",
        )
        st.divider()
        st.caption(
            "**Panduan Singkat:**\n"
            "1. Pilih 2 dokumen `.txt`.\n"
            "2. Klik **Bandingkan Dokumen**.\n"
            "3. Jelaskan metrik, pasangan kalimat, dan tabel sortir di bawah."
        )

    # Kartu pemilihan dokumen yg rapi & terstruktur
    with st.container(border=True):
        h_left, h_right = st.columns([2, 1])
        with h_left:
            st.markdown("#### Pilih Dokumen Pembanding")
        with h_right:
            source_mode = st.radio(
                "Sumber",
                ["Folder corpus/", "Upload .txt"],
                horizontal=True,
                label_visibility="collapsed",
            )

        file_a_path = None
        file_b_path = None
        label_a = ""
        label_b = ""

        col1, col2, col_btn = st.columns([2, 2, 1.2], vertical_alignment="bottom")

        if source_mode == "Folder corpus/":
            corpus_files = get_corpus_files()
            if len(corpus_files) < 2:
                st.warning("Minimal harus ada 2 file `.txt` di folder `corpus/`.")
                return

            names = [f.name for f in corpus_files]
            with col1:
                choice_a = st.selectbox("Dokumen A", names, index=0)
                file_a_path = str(CORPUS_DIR / choice_a)
                label_a = choice_a
            with col2:
                default_b = 2 if len(names) > 2 else 1
                choice_b = st.selectbox("Dokumen B", names, index=default_b)
                file_b_path = str(CORPUS_DIR / choice_b)
                label_b = choice_b
        else:
            with col1:
                up_a = st.file_uploader("Dokumen A (.txt)", type=["txt"], key="up_a")
                if up_a:
                    file_a_path = save_uploaded_temp(up_a)
                    label_a = up_a.name
            with col2:
                up_b = st.file_uploader("Dokumen B (.txt)", type=["txt"], key="up_b")
                if up_b:
                    file_b_path = save_uploaded_temp(up_b)
                    label_b = up_b.name

        with col_btn:
            run_btn = st.button("Bandingkan", type="primary", width="stretch")

    if run_btn:
        if not file_a_path or not file_b_path:
            st.warning("Silakan pilih atau upload kedua dokumen terlebih dahulu.")
            return

        # jalankan pipeline dari main.py dan simpan di session_state biar ga hilang saat ganti tab
        result = compare_documents(
            file_a=file_a_path,
            file_b=file_b_path,
            bit_size=bit_size,
            threshold=threshold,
            shingle_mode=shingle_mode,
        )
        st.session_state["analysis_data"] = {
            "result": result,
            "label_a": label_a,
            "label_b": label_b,
            "text_a": Path(file_a_path).read_text(encoding="utf-8"),
            "text_b": Path(file_b_path).read_text(encoding="utf-8"),
        }

    analysis_data = st.session_state.get("analysis_data")
    if not analysis_data:
        st.info("Pilih **Dokumen A** dan **Dokumen B** di atas, lalu klik **Bandingkan** untuk menampilkan hasil analisis.")
        return

    result = analysis_data["result"]
    label_a = analysis_data["label_a"]
    label_b = analysis_data["label_b"]
    text_a = analysis_data["text_a"]
    text_b = analysis_data["text_b"]
    active_threshold = result["threshold"]
    active_bits = result["bit_size"]
    active_shingle = result["shingle_mode"]
    rounds = result["rotation_history"]

    total_a = len(result["fp_a"])
    total_b = len(result["fp_b"])
    identik_count = sum(1 for p in result["similar_pairs"] if p["hamming"] == 0)
    mirip_count = len(result["similar_pairs"]) - identik_count
    total_match = len(result["similar_pairs"])
    pct = result["similarity_pct"]

    # Banner kesimpulan utama yg langsung terbaca dari jauh
    border_c, bg_c, desc_text = get_verdict_style(result)
    st.markdown(
        f"""
        <div class="verdict-box" style="background:{bg_c}; border-left: 6px solid {border_c}; border-top:1px solid #E2E8F0; border-right:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0;">
            <p class="verdict-title" style="color:{border_c};">Kesimpulan: {result['status']} — {pct:.2f}%</p>
            <p class="verdict-desc">{desc_text} &nbsp;|&nbsp; Konfigurasi: <b>{active_bits}-bit</b> • <b>{active_shingle}</b> • Ambang <b>&lt; {active_threshold}</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar visual kemiripan
    st.progress(min(max(pct / 100.0, 0.0), 1.0))

    # 4 kartu KPI bersih
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Dokumen A", f"{total_a} kalimat", label_a)
    m2.metric("Dokumen B", f"{total_b} kalimat", label_b)
    m3.metric(
        "Kalimat Cocok",
        f"{total_match} / {total_a}",
        f"Identik: {identik_count}  •  Mirip: {mirip_count}",
    )
    m4.metric(
        "Total Iterasi Hamming",
        f"{result['hamming_total_count']}x",
        f"{len(rounds)} putaran rotasi",
    )

    # 2 kartu ringkasan teknis berdampingan (jauh lebih enak dibaca daripada daftar teks panjang)
    st.markdown("")
    c_iter, c_shift = st.columns(2)
    with c_iter:
        with st.container(border=True):
            st.markdown("**Rincian Iterasi Hamming**")
            st.caption("Jumlah pemanggilan fungsi `hamming_distance()` pada setiap tahap:")
            st.dataframe(
                [
                    {"Tahap": "Pasangan A vs B", "Iterasi": f"{result['hamming_pairwise_count']}x"},
                    {"Tahap": "Sortir Awal (0 bit)", "Iterasi": f"{result['hamming_sort_count']}x"},
                    {"Tahap": "Geser Kanan (2 >> B) & Kiri (B << 2)", "Iterasi": f"{result['hamming_right_count'] + result['hamming_left_count']}x"},
                    {"Tahap": f"Loop Berulang ({len(rounds)} putaran)", "Iterasi": f"{result['hamming_loop_count']}x"},
                ],
                width="stretch",
                hide_index=True,
            )

    with c_shift:
        with st.container(border=True):
            st.markdown(f"**Indikator Geser Bit (Pasangan Bersebelahan `< {active_threshold}`)**")
            st.caption("Perbandingan jumlah pasangan mirip yang bersebelahan sebelum & sesudah rotasi:")
            st.dataframe(
                [
                    {"Kondisi": "Sortir Awal (0 bit)", "Pasangan Mirip": f"{result['adj_similar_initial']} pasangan"},
                    {"Kondisi": "Geser Kanan (2 >> B)", "Pasangan Mirip": f"{result['adj_similar_right']} pasangan"},
                    {"Kondisi": "Geser Kiri (B << 2)", "Pasangan Mirip": f"{result['adj_similar_left']} pasangan"},
                    {"Kondisi": f"Unik di Loop ({len(rounds)} putaran)", "Pasangan Mirip": f"{result['unique_rotation_pairs']} pasangan"},
                ],
                width="stretch",
                hide_index=True,
            )

    # Header bagian detail + toggle mode presentasi
    st.markdown("")
    d_left, d_right = st.columns([2.2, 1], vertical_alignment="center")
    with d_left:
        st.subheader("Detail Hasil Analisis")
    with d_right:
        show_all = st.toggle("Tampilkan semua bagian sekaligus", value=False)

    def _render_similar_pairs() -> None:
        st.caption(f"Menampilkan kalimat Dokumen A beserta pasangan terdekatnya di Dokumen B dengan jarak Hamming < {active_threshold}.")
        if not result["similar_pairs"]:
            st.info(f"Tidak ada pasangan kalimat dengan jarak Hamming < {active_threshold}.")
            return

        for i, p in enumerate(result["similar_pairs"], start=1):
            is_identik = p["hamming"] == 0
            badge_cls = "badge-identik" if is_identik else "badge-mirip"
            badge_txt = "IDENTIK" if is_identik else "MIRIP"
            with st.container(border=True):
                st.markdown(
                    f"**#{i} &nbsp; `{p['id_a']}` ↔ `{p['id_b']}`** &nbsp; "
                    f"<span class='{badge_cls}'>{badge_txt} • Hamming = {p['hamming']}</span>",
                    unsafe_allow_html=True,
                )
                ca, cb = st.columns(2)
                with ca:
                    st.caption(f"Dokumen A ({p['id_a']})")
                    st.write(p["text_a"])
                with cb:
                    st.caption(f"Dokumen B ({p['id_b']})")
                    st.write(p["text_b"])

    def _render_sorted_section(desc: str, rows: list[dict]) -> None:
        st.caption(desc)
        st.dataframe(
            build_sorted_table_rows(rows, active_threshold),
            width="stretch",
            hide_index=True,
        )

    def _render_rotation_loop() -> None:
        st.caption(
            f"Setiap putaran menggeser bit ke kanan 2-bit ({len(rounds)} putaran penuh), "
            "mengurutkan ulang desimal, lalu mengecek pasangan lintas dokumen yang bersebelahan."
        )
        loop_rows = [
            {
                "Putaran": item["round"],
                "Total Geser": f"{item['total_shift']} bit",
                "Hamming": f"{item['hamming_calls']}x",
                "Pasangan Mirip Bersebelahan": ", ".join(item["matches"]) if item["matches"] else "-",
            }
            for item in rounds
        ]
        st.dataframe(loop_rows, width="stretch", hide_index=True)

    def _render_documents() -> None:
        st.caption("Pratinjau teks asli kedua dokumen yang dibandingkan.")
        c_left, c_right = st.columns(2)
        with c_left:
            with st.container(border=True):
                st.markdown(f"**Dokumen A — `{label_a}`**")
                st.text_area(
                    "Isi A",
                    text_a,
                    height=260,
                    disabled=True,
                    label_visibility="collapsed",
                )
        with c_right:
            with st.container(border=True):
                st.markdown(f"**Dokumen B — `{label_b}`**")
                st.text_area(
                    "Isi B",
                    text_b,
                    height=260,
                    disabled=True,
                    label_visibility="collapsed",
                )

    if show_all:
        st.markdown("##### 1. Pasangan Kalimat Mirip")
        _render_similar_pairs()
        st.divider()
        st.markdown("##### 2. Tabel Sortir Awal (Berdasarkan Nilai Desimal)")
        _render_sorted_section("Semua fingerprint Dokumen A + B diurutkan dari nilai desimal terkecil ke terbesar.", result["sorted_initial"])
        st.divider()
        st.markdown("##### 3. Tabel Setelah Geser Kanan 2-Bit (2 >> B)")
        _render_sorted_section("Fingerprint diputar 2-bit ke kanan lalu diurutkan ulang untuk mendeteksi tetangga baru.", result["sorted_right"])
        st.divider()
        st.markdown("##### 4. Tabel Setelah Geser Kiri 2-Bit (B << 2)")
        _render_sorted_section("Fingerprint diputar 2-bit ke kiri lalu diurutkan ulang untuk mendeteksi tetangga baru.", result["sorted_left"])
        st.divider()
        st.markdown(f"##### 5. Iterasi Hamming Berulang ({len(rounds)} Putaran)")
        _render_rotation_loop()
        st.divider()
        st.markdown("##### 6. Teks Asli Dokumen A & B")
        _render_documents()
    else:
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            f"1. Pasangan Mirip ({total_match})",
            "2. Sortir Awal",
            "3. Geser Kanan (2 >> B)",
            "4. Geser Kiri (B << 2)",
            f"5. Iterasi ({len(rounds)} Putaran)",
            "6. Isi Dokumen",
        ])

        with tab1:
            _render_similar_pairs()
        with tab2:
            _render_sorted_section(
                "Semua fingerprint Dokumen A + B diurutkan dari nilai desimal terkecil ke terbesar.",
                result["sorted_initial"],
            )
        with tab3:
            _render_sorted_section(
                "Fingerprint diputar 2-bit ke kanan lalu diurutkan ulang untuk mendeteksi tetangga baru.",
                result["sorted_right"],
            )
        with tab4:
            _render_sorted_section(
                "Fingerprint diputar 2-bit ke kiri lalu diurutkan ulang untuk mendeteksi tetangga baru.",
                result["sorted_left"],
            )
        with tab5:
            _render_rotation_loop()
        with tab6:
            _render_documents()


if __name__ == "__main__":
    render_app()
