"""
app.py
Antarmuka web sederhana pake Streamlit buat demo purwarupa Tugas A (SimHash).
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
    """Ambil semua file .txt yg ada di folder corpus/ buat pilihan dropdown."""
    if not CORPUS_DIR.exists():
        return []
    return sorted(CORPUS_DIR.glob("*.txt"))


def save_uploaded_temp(uploaded_file) -> str:
    """Simpan file .txt hasil upload ke file sementara biar bisa dibaca compare_documents()."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="wb")
    tmp.write(uploaded_file.getvalue())
    tmp.close()
    return tmp.name


def get_indication(result: dict) -> tuple[str, str]:
    """Tentukan indikasi sementara buat purwarupa (sebelum ada persentase bonus 5%)."""
    total_a = len(result["fp_a"])
    total_b = len(result["fp_b"])
    identik_count = sum(1 for p in result["similar_pairs"] if p["hamming"] == 0)
    total_match = len(result["similar_pairs"])

    if total_match == 0:
        return "Tidak ada kalimat cocok (Indikasi dokumen berbeda)", "info"
    if identik_count == total_a and total_a == total_b:
        return "Semua kalimat identik (Indikasi duplikat persis)", "error"
    return "Sebagian kalimat cocok (Indikasi hampir duplikat)", "warning"


def render_app() -> None:
    """Render seluruh tampilan antarmuka Streamlit purwarupa SimHash."""
    st.set_page_config(
        page_title="Purwarupa SimHash — Tugas A",
        page_icon="🔍",
        layout="wide",
    )

    st.title("🔍 Purwarupa Deteksi Duplikat / Hampir Duplikat (SimHash)")
    st.caption("Forensic Text (IT9443) — Tugas A | Mode Purwarupa (~71%)")

    # sidebar buat atur parameter biar simpel saat demo
    with st.sidebar:
        st.header("Pengaturan")
        bit_size = st.selectbox("Dimensi Bit SimHash", [16, 32, 64], index=1)
        threshold = st.slider("Ambang Jarak Hamming (<)", min_value=1, max_value=16, value=6)
        st.divider()
        st.caption("Shingle: **unigram**")
        st.info(
            "**Tahap Lanjutan (TODO UAS):**\n"
            "- 2-bit shift kanan (`2 >> B`) & sortir ulang\n"
            "- Opsi `bigram` / `unigram+bigram`"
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

    if not run_btn:
        st.caption("Pilih 2 dokumen di atas lalu klik **Bandingkan Dokumen**.")
        return

    if not file_a_path or not file_b_path:
        st.warning("Silakan pilih atau upload kedua dokumen terlebih dahulu.")
        return

    # jalankan pipeline dari main.py
    result = compare_documents(
        file_a=file_a_path,
        file_b=file_b_path,
        bit_size=bit_size,
        threshold=threshold,
    )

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

    # tampilkan detail dalam 3 tab biar rapi & enak dipresentasikan
    tab1, tab2, tab3 = st.tabs([
        f"[1] Pasangan Kalimat Mirip ({total_match})",
        "[2] Tabel Sortir Awal (Desimal)",
        "[3] Isi Dokumen A & B",
    ])

    with tab1:
        if not result["similar_pairs"]:
            st.info(f"Tidak ada pasangan kalimat dengan jarak Hamming < {threshold}.")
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

    with tab2:
        table_rows = []
        for row in result["sorted_initial"]:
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
        st.dataframe(table_rows, use_container_width=True, hide_index=True)

    with tab3:
        c_left, c_right = st.columns(2)
        with c_left:
            st.subheader(f"Dokumen A ({label_a})")
            st.text_area(
                "Isi A",
                Path(file_a_path).read_text(encoding="utf-8"),
                height=260,
                disabled=True,
                label_visibility="collapsed",
            )
        with c_right:
            st.subheader(f"Dokumen B ({label_b})")
            st.text_area(
                "Isi B",
                Path(file_b_path).read_text(encoding="utf-8"),
                height=260,
                disabled=True,
                label_visibility="collapsed",
            )


if __name__ == "__main__":
    render_app()
