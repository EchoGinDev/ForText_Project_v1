"""
app.py
Antarmuka web Streamlit yang rapi, konsisten (Light & Dark Mode), dan nyaman dilihat
saat presentasi Tugas A (SimHash). Langsung pakai logic yg udah ada di main.py.

Cara jalanin:
    streamlit run app.py
"""

from html import escape
from pathlib import Path
import tempfile

import streamlit as st

from main import compare_documents, load_text

CORPUS_DIR = Path("corpus")


def get_corpus_files() -> list[Path]:
    """
    Kode ini: Helper pembacaan daftar file korpus (.txt & .pdf) untuk dropdown Web UI.
    Fungsi  : Mengambil dan mengurutkan semua file .txt dan .pdf yang ada di folder corpus/.
    Return  : list[Path] -> daftar path file (kosong jika folder corpus/ belum ada).
    """
    if not CORPUS_DIR.exists():
        return []
    return sorted(
        f for f in CORPUS_DIR.iterdir()
        if f.is_file() and f.suffix.lower() in {".txt", ".pdf"}
    )


def save_uploaded_temp(uploaded_file) -> str:
    """
    Kode ini: Helper penyimpanan sementara untuk file .txt/.pdf yang di-upload user di Streamlit.
    Fungsi  : Menulis isi file upload ke temporary file dengan ekstensi aslinya (.txt / .pdf)
              agar bisa dibaca oleh load_text() dan compare_documents().
    Param   : uploaded_file -> objek UploadedFile dari st.file_uploader().
    Return  : str -> path absolut menuju file sementara.
    """
    suffix = Path(uploaded_file.name).suffix.lower() or ".txt"
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix, mode="wb")
    tmp.write(uploaded_file.getvalue())
    tmp.close()
    return tmp.name


def get_verdict_style(result: dict, dark_mode: bool = False) -> tuple[str, str, str]:
    """
    Kode ini: Helper penentu warna & teks banner kesimpulan (mendukung Light & Dark Mode).
    Fungsi  : Memetakan persentase kemiripan ke warna aksen (hex), background lembut (hex),
              dan ringkasan penjelasan singkat yang kontras di mode terang maupun gelap.
    Param   : result (dict) -> hasil dari compare_documents(); dark_mode (bool) -> status mode gelap.
    Return  : tuple[str, str, str] -> (warna_border, warna_bg, deskripsi_singkat).
    """
    pct = result["similarity_pct"]
    if pct == 100.0:
        return (
            "#F87171" if dark_mode else "#B91C1C",
            "#3B1519" if dark_mode else "#FEF2F2",
            "Seluruh kalimat pada kedua dokumen memiliki fingerprint identik (Hamming = 0).",
        )
    if pct >= 50.0:
        return (
            "#FBBF24" if dark_mode else "#B45309",
            "#3A2A12" if dark_mode else "#FFFBEB",
            "Sebagian besar kalimat terdeteksi mirip di bawah ambang Hamming.",
        )
    if pct > 0.0:
        return (
            "#F59E0B" if dark_mode else "#D97706",
            "#362712" if dark_mode else "#FFFBEB",
            "Ditemukan beberapa kalimat yang mirip/identik di antara kedua dokumen.",
        )
    return (
        "#4ADE80" if dark_mode else "#15803D",
        "#123022" if dark_mode else "#F0FDF4",
        "Tidak ditemukan pasangan kalimat mirip di bawah ambang Hamming.",
    )


def build_sorted_table_rows(rows: list[dict], threshold: int) -> list[dict]:
    """
    Kode ini: Helper pemformat data tabel sortir desimal agar siap dirender.
    Fungsi  : Mengubah daftar record hasil sort_and_check_adjacent() menjadi baris tabel
              (No, ID, Desimal, Adj Hamming, dan label Keterangan).
    Param   : rows (list[dict]) -> data terurut; threshold (int) -> ambang Hamming.
    Return  : list[dict] -> daftar baris siap dirender oleh render_styled_table().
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


def render_styled_table(
    rows: list[dict],
    right_align_cols: set[str] | None = None,
    mono_cols: set[str] | None = None,
) -> None:
    """
    Kode ini: Helper renderer tabel HTML yg 100% mengikuti tema Light & Dark Mode.
    Fungsi  : Menggantikan st.dataframe() (yg kanvasnya tetap putih saat Dark Mode) dengan
              tabel HTML bersih, font seragam, angka rata kanan, dan badge status berwarna.
    Param   : rows (list[dict]) -> data baris; right_align_cols -> kolom rata kanan;
              mono_cols -> kolom berfont monospace.
    Return  : None.
    """
    if not rows:
        st.info("Tidak ada data untuk ditampilkan.")
        return

    right_cols = right_align_cols or set()
    mono_set = mono_cols or set()
    headers = list(rows[0].keys())

    th_html = "".join(
        f"<th class=\"{'num' if h in right_cols else ''}\">{escape(str(h))}</th>"
        for h in headers
    )

    body_parts = []
    for r in rows:
        tds = []
        for h in headers:
            val = str(r[h])
            cls = []
            if h in right_cols:
                cls.append("num")
            if h in mono_set:
                cls.append("mono")

            if h == "Keterangan":
                if val == "IDENTIK":
                    cell_html = "<span class='badge-identik'>IDENTIK</span>"
                elif val.startswith("MIRIP"):
                    cell_html = f"<span class='badge-mirip'>{escape(val)}</span>"
                else:
                    cell_html = f"<span class='muted-cell'>{escape(val)}</span>"
            else:
                cell_html = escape(val)

            cls_attr = f" class=\"{' '.join(cls)}\"" if cls else ""
            tds.append(f"<td{cls_attr}>{cell_html}</td>")
        body_parts.append(f"<tr>{''.join(tds)}</tr>")

    table_html = (
        "<div class='sim-table-wrap'>"
        "<table class='sim-table'>"
        f"<thead><tr>{th_html}</tr></thead>"
        f"<tbody>{''.join(body_parts)}</tbody>"
        "</table>"
        "</div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)


def inject_presentation_css(dark_mode: bool = False) -> None:
    """
    Kode ini: Styling CSS menyeluruh untuk Light Mode & Dark Mode agar konsisten & jelas dibaca.
    Fungsi  : Menyeragamkan font (sans-serif & monospace), warna latar, top bar, sidebar,
              dropdown, tombol, alert, tabel HTML, kartu metrik, tab pill, dan textarea.
    Param   : dark_mode (bool) -> True untuk mode gelap, False untuk mode terang.
    Return  : None.
    """
    if dark_mode:
        app_bg = "#0B1120"
        sidebar_bg = "#111827"
        card_bg = "#1E293B"
        row_alt_bg = "#162032"
        row_hover_bg = "#26354D"
        th_bg = "#0F172A"
        border_c = "#334155"
        text_main = "#F1F5F9"
        text_muted = "#94A3B8"
        hero_grad = "linear-gradient(135deg, #064E3B 0%, #15803D 100%)"
        tab_bg = "#1E293B"
        tab_text = "#CBD5E1"
        tab_active_bg = "#14532D"
        tab_active_border = "#4ADE80"
        tab_active_text = "#DCFCE7"
        badge_id_bg, badge_id_fg = "#451A1A", "#FCA5A5"
        badge_mr_bg, badge_mr_fg = "#452C0F", "#FCD34D"
        verdict_desc_c = "#CBD5E1"
        input_bg = "#0F172A"
        code_fg = "#86EFAC"
    else:
        app_bg = "#F8FAFC"
        sidebar_bg = "#FFFFFF"
        card_bg = "#FFFFFF"
        row_alt_bg = "#F8FAFC"
        row_hover_bg = "#F0FDF4"
        th_bg = "#F1F5F9"
        border_c = "#CBD5E1"
        text_main = "#0F172A"
        text_muted = "#475569"
        hero_grad = "linear-gradient(135deg, #14532D 0%, #15803D 100%)"
        tab_bg = "#FFFFFF"
        tab_text = "#334155"
        tab_active_bg = "#DCFCE7"
        tab_active_border = "#15803D"
        tab_active_text = "#14532D"
        badge_id_bg, badge_id_fg = "#FEE2E2", "#B91C1C"
        badge_mr_bg, badge_mr_fg = "#FEF3C7", "#B45309"
        verdict_desc_c = "#334155"
        input_bg = "#FFFFFF"
        code_fg = "#14532D"

    st.markdown(
        f"""
        <style>
        /* Font seragam & nyaman dibaca di proyektor */
        html, body, .stApp, .stApp button, .stApp input, .stApp select, .stApp textarea {{
            font-family: 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif !important;
        }}
        .stApp code, .mono {{
            font-family: 'Consolas', 'Courier New', monospace !important;
        }}

        /* Latar utama & teks dasar */
        .stApp {{
            background-color: {app_bg};
            color: {text_main};
        }}
        header[data-testid="stHeader"], div[data-testid="stToolbar"] {{
            background-color: {app_bg} !important;
            color: {text_main} !important;
        }}
        header[data-testid="stHeader"] * {{
            color: {text_main} !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {sidebar_bg};
            border-right: 1px solid {border_c};
        }}
        section[data-testid="stSidebar"] *,
        .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5,
        .stApp label, .stApp li {{
            color: {text_main};
        }}
        .stApp [data-testid="stCaptionContainer"] * {{
            color: {text_muted} !important;
            font-size: 0.88rem;
        }}
        .stApp hr {{
            border-color: {border_c} !important;
        }}
        div[data-testid="stTooltipIcon"] svg {{
            fill: {text_muted} !important;
        }}
        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1180px;
        }}

        /* Tombol Primary (Bandingkan) selalu hijau kontras dengan teks putih */
        button[kind="primary"] {{
            background-color: #15803D !important;
            border: 1px solid #15803D !important;
            border-radius: 0.55rem !important;
        }}
        button[kind="primary"]:hover {{
            background-color: #166534 !important;
        }}
        button[kind="primary"] * {{
            color: #FFFFFF !important;
            font-weight: 600 !important;
        }}

        /* Alert box (st.info / st.warning) ikut tema aktif */
        div[data-testid="stAlert"] {{
            background-color: {card_bg} !important;
            border: 1px solid {border_c} !important;
            border-radius: 0.7rem !important;
        }}
        div[data-testid="stAlert"] * {{
            color: {text_main} !important;
        }}

        /* Bordered container card */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {card_bg};
            border-color: {border_c} !important;
            border-radius: 0.75rem;
        }}

        /* Selectbox, dropdown popup, file uploader, code pill, & disabled textarea */
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
        div[data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
        div[data-testid="stSelectbox"] input,
        textarea,
        section[data-testid="stFileUploaderDropzone"] {{
            background-color: {input_bg} !important;
            color: {text_main} !important;
            border-color: {border_c} !important;
        }}
        textarea:disabled {{
            color: {text_main} !important;
            -webkit-text-fill-color: {text_main} !important;
            opacity: 1 !important;
            font-size: 0.92rem !important;
            line-height: 1.55 !important;
        }}
        div[data-testid="stSelectbox"] svg {{
            fill: {text_main} !important;
        }}
        div[data-baseweb="popover"] ul,
        div[data-baseweb="popover"] li,
        div[data-baseweb="popover"] div {{
            background-color: {card_bg} !important;
            color: {text_main} !important;
        }}
        div[data-baseweb="popover"] li:hover {{
            background-color: {row_hover_bg} !important;
        }}
        .stApp code {{
            background-color: {input_bg} !important;
            color: {code_fg} !important;
            border: 1px solid {border_c};
            padding: 0.1rem 0.35rem;
            border-radius: 0.35rem;
        }}

        /* Header banner bersih */
        .hero-box {{
            background: {hero_grad};
            color: #FFFFFF;
            padding: 1.35rem 1.7rem;
            border-radius: 0.9rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.22);
        }}
        .hero-box * {{
            color: #FFFFFF !important;
        }}
        .hero-tag {{
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #BBF7D0 !important;
            margin-bottom: 0.25rem;
        }}
        .hero-title {{
            font-size: 1.7rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.25;
        }}
        .hero-sub {{
            font-size: 0.95rem;
            color: #DCFCE7 !important;
            margin-top: 0.35rem;
            margin-bottom: 0;
        }}

        /* Kartu metrik rapi & high-contrast */
        div[data-testid="stMetric"] {{
            background-color: {card_bg};
            border: 1px solid {border_c};
            border-radius: 0.75rem;
            padding: 0.85rem 1rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
        }}
        div[data-testid="stMetricLabel"] * {{
            font-size: 0.85rem;
            color: {text_muted} !important;
            font-weight: 600;
        }}
        div[data-testid="stMetricValue"] * {{
            font-size: 1.65rem;
            color: {text_main} !important;
            font-weight: 700;
        }}
        div[data-testid="stMetricDelta"] * {{
            color: {text_muted} !important;
            font-size: 0.82rem !important;
        }}
        div[data-testid="stMetricDelta"] svg {{
            display: none !important;
        }}

        /* Banner kesimpulan */
        .verdict-box {{
            border-radius: 0.75rem;
            padding: 1rem 1.25rem;
            margin: 0.9rem 0 1.1rem 0;
            border: 1px solid {border_c};
        }}
        .verdict-title {{
            font-size: 1.15rem;
            font-weight: 700;
            margin: 0 0 0.2rem 0;
        }}
        .verdict-desc {{
            font-size: 0.92rem;
            margin: 0;
            color: {verdict_desc_c} !important;
        }}

        /* Badge status */
        .badge-identik {{
            background-color: {badge_id_bg};
            color: {badge_id_fg} !important;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            display: inline-block;
        }}
        .badge-mirip {{
            background-color: {badge_mr_bg};
            color: {badge_mr_fg} !important;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 700;
            display: inline-block;
        }}
        .muted-cell {{
            color: {text_muted} !important;
        }}

        /* Tabel HTML konsisten Light & Dark Mode */
        .sim-table-wrap {{
            width: 100%;
            overflow-x: auto;
            border: 1px solid {border_c};
            border-radius: 0.65rem;
            background-color: {card_bg};
            margin-top: 0.35rem;
        }}
        .sim-table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.9rem;
            color: {text_main};
        }}
        .sim-table thead th {{
            background-color: {th_bg};
            color: {text_main} !important;
            font-weight: 700;
            text-align: left;
            padding: 0.65rem 0.85rem;
            border-bottom: 1px solid {border_c};
            white-space: nowrap;
        }}
        .sim-table tbody td {{
            padding: 0.58rem 0.85rem;
            border-bottom: 1px solid {border_c};
            color: {text_main} !important;
            vertical-align: middle;
        }}
        .sim-table tbody tr:last-child td {{
            border-bottom: none;
        }}
        .sim-table tbody tr:nth-child(even) {{
            background-color: {row_alt_bg};
        }}
        .sim-table tbody tr:hover {{
            background-color: {row_hover_bg};
        }}
        .sim-table th.num, .sim-table td.num {{
            text-align: right;
        }}

        /* Tab navigasi bergaya pill */
        div[data-testid="stTabs"] div[data-baseweb="tab-list"] {{
            flex-wrap: wrap;
            gap: 0.45rem;
            border-bottom: none;
            margin-bottom: 0.6rem;
        }}
        div[data-testid="stTabs"] button[data-baseweb="tab"] {{
            font-size: 0.92rem;
            font-weight: 600;
            padding: 0.5rem 0.95rem;
            border-radius: 0.6rem;
            border: 1px solid {border_c};
            background-color: {tab_bg};
            color: {tab_text};
        }}
        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {{
            border-color: {tab_active_border};
            background-color: {tab_active_bg};
            color: {tab_active_text};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_app() -> None:
    """
    Kode ini: Fungsi utama antarmuka Web UI Streamlit (`streamlit run app.py`).
    Fungsi  : Merender tampilan bersih & konsisten (Light/Dark Mode) untuk presentasi:
              header, panel pengaturan sidebar, kartu pemilih 2 dokumen, metrik + kesimpulan
              visual, 2 kartu tabel ringkasan, serta 6 tab detail analisis.
    Return  : None.
    """
    st.set_page_config(
        page_title="Deteksi Duplikat SimHash — Tugas A",
        page_icon="🔍",
        layout="wide",
    )

    # Sidebar ringkas & fokus ke pengaturan demo + toggle Dark Mode
    with st.sidebar:
        st.subheader("Tampilan")
        dark_mode = st.toggle("Mode Gelap (Dark Mode)", value=False)
        st.divider()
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
            "1. Pilih 2 dokumen `.txt` atau `.pdf`.\n"
            "2. Klik **Bandingkan**.\n"
            "3. Jelaskan metrik, pasangan kalimat, dan tabel sortir di bawah."
        )

    inject_presentation_css(dark_mode=dark_mode)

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

    # Kartu pemilihan dokumen yg rapi & terstruktur
    with st.container(border=True):
        h_left, h_right = st.columns([2, 1])
        with h_left:
            st.markdown("#### Pilih Dokumen Pembanding")
        with h_right:
            source_mode = st.radio(
                "Sumber",
                ["Folder corpus/", "Upload .txt / .pdf"],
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
                st.warning("Minimal harus ada 2 file (`.txt` / `.pdf`) di folder `corpus/`.")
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
                up_a = st.file_uploader("Dokumen A (.txt / .pdf)", type=["txt", "pdf"], key="up_a")
                if up_a:
                    file_a_path = save_uploaded_temp(up_a)
                    label_a = up_a.name
            with col2:
                up_b = st.file_uploader("Dokumen B (.txt / .pdf)", type=["txt", "pdf"], key="up_b")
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
            "text_a": load_text(file_a_path),
            "text_b": load_text(file_b_path),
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
    border_c, bg_c, desc_text = get_verdict_style(result, dark_mode=dark_mode)
    st.markdown(
        f"""
        <div class="verdict-box" style="background:{bg_c}; border-left: 6px solid {border_c};">
            <p class="verdict-title" style="color:{border_c};">Kesimpulan: {result['status']} — {pct:.2f}%</p>
            <p class="verdict-desc">{desc_text} &nbsp;|&nbsp; Konfigurasi: <b>{active_bits}-bit</b> • <b>{active_shingle}</b> • Ambang <b>&lt; {active_threshold}</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Progress bar visual kemiripan
    st.progress(min(max(pct / 100.0, 0.0), 1.0))

    # 4 kartu KPI bersih (delta_color="off" biar ga muncul panah naik/turun yg membingungkan)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Dokumen A", f"{total_a} kalimat", label_a, delta_color="off")
    m2.metric("Dokumen B", f"{total_b} kalimat", label_b, delta_color="off")
    m3.metric(
        "Kalimat Cocok",
        f"{total_match} / {total_a}",
        f"Identik: {identik_count}  •  Mirip: {mirip_count}",
        delta_color="off",
    )
    m4.metric(
        "Total Iterasi Hamming",
        f"{result['hamming_total_count']}x",
        f"{len(rounds)} putaran rotasi",
        delta_color="off",
    )

    # 2 kartu ringkasan teknis berdampingan (tabel HTML konsisten Light & Dark Mode)
    st.markdown("")
    c_iter, c_shift = st.columns(2)
    with c_iter:
        with st.container(border=True):
            st.markdown("**Rincian Iterasi Hamming**")
            st.caption("Jumlah pemanggilan fungsi `hamming_distance()` pada setiap tahap:")
            render_styled_table(
                [
                    {"Tahap": "Pasangan A vs B", "Iterasi": f"{result['hamming_pairwise_count']}x"},
                    {"Tahap": "Sortir Awal (0 bit)", "Iterasi": f"{result['hamming_sort_count']}x"},
                    {"Tahap": "Geser Kanan (2 >> B) & Kiri (B << 2)", "Iterasi": f"{result['hamming_right_count'] + result['hamming_left_count']}x"},
                    {"Tahap": f"Loop Berulang ({len(rounds)} putaran)", "Iterasi": f"{result['hamming_loop_count']}x"},
                ],
                right_align_cols={"Iterasi"},
                mono_cols={"Iterasi"},
            )

    with c_shift:
        with st.container(border=True):
            st.markdown(f"**Indikator Geser Bit (Pasangan Bersebelahan `< {active_threshold}`)**")
            st.caption("Perbandingan jumlah pasangan mirip yang bersebelahan sebelum & sesudah rotasi:")
            render_styled_table(
                [
                    {"Kondisi": "Sortir Awal (0 bit)", "Pasangan Mirip": f"{result['adj_similar_initial']} pasangan"},
                    {"Kondisi": "Geser Kanan (2 >> B)", "Pasangan Mirip": f"{result['adj_similar_right']} pasangan"},
                    {"Kondisi": "Geser Kiri (B << 2)", "Pasangan Mirip": f"{result['adj_similar_left']} pasangan"},
                    {"Kondisi": f"Unik di Loop ({len(rounds)} putaran)", "Pasangan Mirip": f"{result['unique_rotation_pairs']} pasangan"},
                ],
                right_align_cols={"Pasangan Mirip"},
                mono_cols={"Pasangan Mirip"},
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
        render_styled_table(
            build_sorted_table_rows(rows, active_threshold),
            right_align_cols={"No", "Desimal", "Adj Hamming"},
            mono_cols={"ID", "Desimal", "Adj Hamming"},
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
        render_styled_table(
            loop_rows,
            right_align_cols={"Putaran", "Total Geser", "Hamming"},
            mono_cols={"Total Geser", "Hamming", "Pasangan Mirip Bersebelahan"},
        )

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
