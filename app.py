"""
app.py
Antarmuka web Streamlit untuk Tugas A (SimHash) — sinkron dengan fitur CLI terbaru di main.py.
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


def get_indication(result: dict) -> tuple[str, str]:
    """
    Kode ini: Helper penentu warna/level alert kesimpulan di Streamlit.
    Fungsi  : Memetakan persentase kemiripan (similarity_pct) menjadi tipe banner Streamlit:
              100% -> 'error' (merah/duplikat), >0% -> 'warning' (kuning/mirip), 0% -> 'info' (biru/beda).
    Param   : result (dict) -> hasil dari compare_documents().
    Return  : tuple[str, str] -> (teks status, nama fungsi alert Streamlit).
    """
    pct = result["similarity_pct"]
    status = result["status"]

    if pct == 100.0:
        return status, "error"
    if pct > 0.0:
        return status, "warning"
    return status, "info"


def build_sorted_table_rows(rows: list[dict], threshold: int) -> list[dict]:
    """
    Kode ini: Helper pemformat data tabel sortir desimal untuk st.dataframe().
    Fungsi  : Mengubah daftar record hasil sort_and_check_adjacent() menjadi baris tabel siap tampil
              (No, ID, Desimal, Adj Hamming, dan label Keterangan: IDENTIK / MIRIP / Beda).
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


def render_app() -> None:
    """
    Kode ini: Fungsi utama antarmuka Web UI Streamlit (`streamlit run app.py`).
    Fungsi  : Merender sidebar pengaturan (bit_size, threshold, shingle_mode), pemilih/uploader
              Dokumen A & B, menjalankan compare_documents(), menyimpan hasil di session_state,
              lalu menampilkan metrik, ringkasan iterasi, dan 6 tab detail hasil analisis.
    Return  : None.
    """
    st.set_page_config(
        page_title="Deteksi Duplikat SimHash — Tugas A",
        page_icon="🔍",
        layout="wide",
    )

    st.title("🔍 Deteksi Duplikat / Hampir Duplikat (SimHash)")
    st.caption("Forensic Text (IT9443) — Tugas A | Sinkron dengan Versi CLI Terbaru")

    # sidebar buat atur parameter biar simpel saat demo
    with st.sidebar:
        st.header("Pengaturan")
        bit_size = st.selectbox("Dimensi Bit SimHash", [16, 32, 64], index=1)
        threshold = st.slider("Ambang Jarak Hamming (<)", min_value=1, max_value=16, value=6)
        shingle_mode = st.selectbox(
            "Mode Shingle",
            ["unigram", "bigram", "unigram+bigram"],
            index=0,
        )
        st.divider()
        st.success(
            "**Fitur Aktif:**\n"
            "- Shingle `unigram`, `bigram`, & `unigram+bigram`\n"
            "- SimHash `b`-bit + TF weight\n"
            "- Rotasi 2-bit kanan (`2 >> B`) & kiri (`B << 2`)\n"
            "- Iterasi rotasi berulang (`b // 2` putaran)\n"
            "- Persentase kemiripan (bonus 5%)"
        )
        st.info(
            "**Sisa Tahap Final:**\n"
            "- Ganti korpus dengan 5+ dokumen web asli\n"
            "- Lengkapi NIM & Nama di `ReadMe.txt`"
        )

    # pilih sumber dokumen: langsung dari folder corpus/ atau upload file .txt baru
    source_mode = st.radio(
        "Sumber Dokumen:",
        ["Pilih dari folder corpus/", "Upload file .txt"],
        horizontal=True,
    )

    file_a_path = None
    file_b_path = None
    label_a = ""
    label_b = ""

    col1, col2 = st.columns(2)

    if source_mode == "Pilih dari folder corpus/":
        corpus_files = get_corpus_files()
        if len(corpus_files) < 2:
            st.warning("Minimal harus ada 2 file .txt di folder `corpus/`.")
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
            up_a = st.file_uploader("Upload Dokumen A (.txt)", type=["txt"], key="up_a")
            if up_a:
                file_a_path = save_uploaded_temp(up_a)
                label_a = up_a.name
        with col2:
            up_b = st.file_uploader("Upload Dokumen B (.txt)", type=["txt"], key="up_b")
            if up_b:
                file_b_path = save_uploaded_temp(up_b)
                label_b = up_b.name

    # tombol utama buat jalanin perbandingan
    run_btn = st.button("Bandingkan Dokumen", type="primary", use_container_width=True)

    if run_btn:
        if not file_a_path or not file_b_path:
            st.warning("Silakan pilih atau upload kedua dokumen terlebih dahulu.")
            return

        # jalankan pipeline dari main.py dan simpan di session_state biar ga hilang saat klik kontrol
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
        st.caption("Pilih 2 dokumen di atas lalu klik **Bandingkan Dokumen**.")
        return

    result = analysis_data["result"]
    label_a = analysis_data["label_a"]
    label_b = analysis_data["label_b"]
    text_a = analysis_data["text_a"]
    text_b = analysis_data["text_b"]
    active_threshold = result["threshold"]

    # ringkasan metrik utama
    total_a = len(result["fp_a"])
    total_b = len(result["fp_b"])
    identik_count = sum(1 for p in result["similar_pairs"] if p["hamming"] == 0)
    mirip_count = len(result["similar_pairs"]) - identik_count
    total_match = len(result["similar_pairs"])

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Kalimat Dokumen A", f"{total_a} kalimat", label_a)
    m2.metric("Kalimat Dokumen B", f"{total_b} kalimat", label_b)
    m3.metric(
        "Kalimat Cocok (< Ambang)",
        f"{total_match} / {total_a}",
        f"Identik: {identik_count} | Mirip: {mirip_count}",
    )
    m4.metric("Persentase Kemiripan", f"{result['similarity_pct']:.2f}%", result["status"])

    _, indikasi_level = get_indication(result)
    getattr(st, indikasi_level)(
        f"**Kesimpulan:** {result['status']} ({result['similarity_pct']:.2f}%)"
    )

    # ringkasan iterasi Hamming & indikator geser bit (sinkron dengan output CLI main.py)
    rounds = result["rotation_history"]
    with st.expander("Ringkasan Iterasi Hamming & Indikator Geser Bit", expanded=True):
        c_iter, c_shift = st.columns(2)
        with c_iter:
            st.markdown(f"**Total Iterasi Hamming:** `{result['hamming_total_count']} kali`")
            st.markdown(
                f"- Pasangan A vs B: `{result['hamming_pairwise_count']}x`\n"
                f"- Sortir Awal: `{result['hamming_sort_count']}x` | "
                f"Geser Kanan (1x): `{result['hamming_right_count']}x` | "
                f"Geser Kiri (1x): `{result['hamming_left_count']}x`\n"
                f"- Loop Berulang: `{result['hamming_loop_count']}x` "
                f"({len(rounds)} putaran, temukan `{result['unique_rotation_pairs']}` pasangan unik)"
            )
        with c_shift:
            st.markdown(f"**Indikator Geser Bit (Pasangan Bersebelahan < {active_threshold}):**")
            st.markdown(
                f"- Sortir Awal (`0 bit`): `{result['adj_similar_initial']}` pasangan\n"
                f"- Geser Kanan (`2 >> B`): `{result['adj_similar_right']}` pasangan\n"
                f"- Geser Kiri (`B << 2`): `{result['adj_similar_left']}` pasangan"
            )

    # buat tab navigasi jauh lebih jelas, besar, dan wrap rapi biar semua tab terlihat
    st.markdown(
        """
        <style>
        div[data-testid="stTabs"] button[data-baseweb="tab"] {
            font-size: 0.95rem;
            font-weight: 600;
            padding: 0.55rem 0.95rem;
            border-radius: 0.55rem;
            border: 1px solid rgba(150, 150, 150, 0.28);
            background-color: rgba(150, 150, 150, 0.08);
            margin-bottom: 0.35rem;
        }
        div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
            border-color: #ff4b4b;
            background-color: rgba(255, 75, 75, 0.14);
        }
        div[data-testid="stTabs"] div[data-baseweb="tab-list"] {
            flex-wrap: wrap;
            gap: 0.45rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Detail Hasil Analisis")
    show_all = st.toggle("Tampilkan semua bagian sekaligus (mode presentasi)", value=False)

    def _render_similar_pairs() -> None:
        st.markdown(f"**[1] Pasangan Kalimat Mirip (`Hamming < {active_threshold}`)**")
        st.caption("Menampilkan kalimat di Dokumen A dan pasangan paling miripnya di Dokumen B.")
        if not result["similar_pairs"]:
            st.info(f"Tidak ada pasangan kalimat dengan jarak Hamming < {active_threshold}.")
        else:
            for i, p in enumerate(result["similar_pairs"], start=1):
                badge = "IDENTIK" if p["hamming"] == 0 else "MIRIP"
                with st.container(border=True):
                    st.markdown(
                        f"**{i}. `{p['id_a']}` ↔ `{p['id_b']}`** — "
                        f"Hamming = `{p['hamming']}` (**{badge}**)"
                    )
                    st.write(f"**A:** {p['text_a']}")
                    st.write(f"**B:** {p['text_b']}")

    def _render_sorted_section(title: str, desc: str, rows: list[dict]) -> None:
        st.markdown(f"**{title}**")
        st.caption(desc)
        st.dataframe(
            build_sorted_table_rows(rows, active_threshold),
            use_container_width=True,
            hide_index=True,
        )

    def _render_rotation_loop() -> None:
        st.markdown(
            f"**[5] Iterasi Hamming Berulang ({len(rounds)} Putaran Rotate 2-Bit -> Sort -> Cek Hamming)**"
        )
        st.caption(
            "Setiap putaran menggeser bit ke kanan 2-bit, mengurutkan ulang desimal, lalu mengecek pasangan lintas dokumen yang bersebelahan."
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
        st.dataframe(loop_rows, use_container_width=True, hide_index=True)

    def _render_documents() -> None:
        st.markdown("**[6] Teks Asli Dokumen A & B**")
        c_left, c_right = st.columns(2)
        with c_left:
            st.subheader(f"Dokumen A ({label_a})")
            st.text_area(
                "Isi A",
                text_a,
                height=260,
                disabled=True,
                label_visibility="collapsed",
            )
        with c_right:
            st.subheader(f"Dokumen B ({label_b})")
            st.text_area(
                "Isi B",
                text_b,
                height=260,
                disabled=True,
                label_visibility="collapsed",
            )

    if show_all:
        _render_similar_pairs()
        st.divider()
        _render_sorted_section(
            "[2] Tabel Sortir Awal (Berdasarkan Nilai Desimal)",
            "Semua fingerprint Dokumen A + B diurutkan dari nilai desimal terkecil ke terbesar.",
            result["sorted_initial"],
        )
        st.divider()
        _render_sorted_section(
            "[3] Tabel Setelah Geser Kanan 2-Bit (2 >> B) & Sortir Ulang",
            "Fingerprint diputar 2-bit ke kanan lalu diurutkan ulang untuk mendeteksi tetangga baru.",
            result["sorted_right"],
        )
        st.divider()
        _render_sorted_section(
            "[4] Tabel Setelah Geser Kiri 2-Bit (B << 2) & Sortir Ulang",
            "Fingerprint diputar 2-bit ke kiri lalu diurutkan ulang untuk mendeteksi tetangga baru.",
            result["sorted_left"],
        )
        st.divider()
        _render_rotation_loop()
        st.divider()
        _render_documents()
    else:
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            f"🔍 1. Pasangan Mirip ({total_match})",
            "📊 2. Sortir Awal",
            "➡️ 3. Geser Kanan (2 >> B)",
            "⬅️ 4. Geser Kiri (B << 2)",
            f"🔄 5. Iterasi ({len(rounds)} Putaran)",
            "📄 6. Isi Dokumen",
        ])

        with tab1:
            _render_similar_pairs()
        with tab2:
            _render_sorted_section(
                "[2] Tabel Sortir Awal (Berdasarkan Nilai Desimal)",
                "Semua fingerprint Dokumen A + B diurutkan dari nilai desimal terkecil ke terbesar.",
                result["sorted_initial"],
            )
        with tab3:
            _render_sorted_section(
                "[3] Tabel Setelah Geser Kanan 2-Bit (2 >> B) & Sortir Ulang",
                "Fingerprint diputar 2-bit ke kanan lalu diurutkan ulang untuk mendeteksi tetangga baru.",
                result["sorted_right"],
            )
        with tab4:
            _render_sorted_section(
                "[4] Tabel Setelah Geser Kiri 2-Bit (B << 2) & Sortir Ulang",
                "Fingerprint diputar 2-bit ke kiri lalu diurutkan ulang untuk mendeteksi tetangga baru.",
                result["sorted_left"],
            )
        with tab5:
            _render_rotation_loop()
        with tab6:
            _render_documents()


if __name__ == "__main__":
    render_app()
