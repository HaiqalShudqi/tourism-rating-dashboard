"""PAGE 2 — Dataset Exploration."""
import pandas as pd
import streamlit as st

from utils import config as C
from utils import helpers as H

SEARCH_COLS = ["Attraction", "AttractionType", "VisitMode", "Destination", "Continent", "AttractionAddress"]


def render(df_all, df, f):
    H.page_header("🗂️", "Dataset Exploration",
                  "Jelajahi dataset final: pratinjau, pencarian, kualitas data, dan statistik deskriptif. "
                  "Filter global di sidebar berlaku di sini.")

    c1, c2, c3 = st.columns([3, 1.2, 1.2])
    q = c1.text_input("🔎 Cari (atraksi, jenis, alamat, ID transaksi/pengguna)", placeholder="mis. Monkey Forest, Beaches, 70456 …")
    page_size = c2.selectbox("Baris per halaman", [10, 25, 50, 100, 250], index=2)
    sort_col = c3.selectbox("Urutkan", ["(asli)"] + list(df.columns), index=0)

    view = df
    if q.strip():
        ql = q.strip().lower()
        m = pd.Series(False, index=view.index)
        for col in SEARCH_COLS:
            m |= view[col].astype(str).str.lower().str.contains(ql, regex=False, na=False)
        for col in ("TransactionId", "UserId"):
            m |= view[col].astype(str) == q.strip()
        view = view[m]
    if sort_col != "(asli)":
        view = view.sort_values(sort_col)

    H.kpi_row([
        ("📄", "Baris (hasil)", H.fmt_int(len(view)), f"dari {len(df_all):,} total", True),
        ("🧱", "Kolom", str(df.shape[1]), "variabel dataset", False),
        ("👥", "Pengguna unik", H.fmt_int(view["UserId"].nunique()), "pada hasil saat ini", False),
        ("🕳️", "Missing values", H.fmt_int(int(df_all.isna().sum().sum())), "seluruh dataset (dari ekspor: 0)", False),
    ])
    st.write("")
    st.markdown(f'<p class="sec-sub">Filter aktif: {H.active_filter_chips(f, df_all)}</p>', unsafe_allow_html=True)

    tab_prev, tab_q, tab_stat = st.tabs(["📋 Pratinjau data", "🧪 Kualitas & kategori", "📐 Statistik deskriptif"])

    with tab_prev:
        n_pages = max(1, -(-len(view) // page_size))
        p1, p2 = st.columns([1, 4])
        page_no = p1.number_input("Halaman", 1, n_pages, 1, key="ds_page")
        start = (page_no - 1) * page_size
        p2.markdown(f"<br>Menampilkan baris **{start + 1:,}–{min(start + page_size, len(view)):,}** dari **{len(view):,}** "
                    f"({n_pages:,} halaman).", unsafe_allow_html=True)
        st.dataframe(view.iloc[start:start + page_size], hide_index=True, width="stretch", column_config={
            "VisitYear": st.column_config.NumberColumn(format="%d"),
            "TransactionId": st.column_config.NumberColumn(format="%d"),
            "UserId": st.column_config.NumberColumn(format="%d"),
            "AttractionId": st.column_config.NumberColumn(format="%d"),
            "Rating": st.column_config.NumberColumn("Rating", format="%d ⭐"),
        })
        H.download_df(view, "dataset_terfilter.csv", "⬇️ Unduh data hasil filter & pencarian (CSV)", key="dl_ds_view")
        H.callout("Setiap baris adalah <b>satu transaksi/ulasan</b>. Satu <code>UserId</code> dapat muncul pada banyak "
                  "baris; baris berulang <b>tidak dihapus</b>.")

    with tab_q:
        a, b = st.columns(2)
        with a:
            H.section("Missing values per kolom", icon="🕳️")
            miss = pd.DataFrame({"Kolom": df_all.columns, "Missing": df_all.isna().sum().values})
            miss["Persentase"] = miss["Missing"] / len(df_all) * 100
            st.dataframe(miss, hide_index=True, width="stretch", column_config={
                "Persentase": st.column_config.ProgressColumn("Persentase (%)", format="%.2f", min_value=0, max_value=100)})
            if int(miss["Missing"].sum()) == 0:
                st.success("Tidak ada missing value pada dataset analisis (konsisten dengan tabel Validation).")
        with b:
            H.section("Jumlah kategori per variabel", icon="🏷️")
            cats = pd.DataFrame({
                "Variabel": df_all.columns,
                "Tipe": df_all.dtypes.astype(str).values,
                "Jumlah kategori/nilai unik": [df_all[c].nunique() for c in df_all.columns],
                "Pada hasil terfilter": [df[c].nunique() for c in df_all.columns],
            })
            st.dataframe(cats, hide_index=True, width="stretch")
        with st.expander("Lihat daftar kategori variabel kategorik"):
            var = st.selectbox("Variabel", ["VisitMode", "AttractionType", "Destination", "Continent"], key="ds_cat")
            vc = df[var].value_counts().rename_axis(var).reset_index(name="Transaksi")
            vc["Pengguna unik"] = vc[var].map(df.groupby(var, observed=True)["UserId"].nunique())
            st.dataframe(vc, hide_index=True, width="stretch")

    with tab_stat:
        H.section("Statistik deskriptif (eksplorasi dinamis)", "Dihitung ulang dari data terfilter; kolom ID tidak dimasukkan.", "📐")
        num = df[["Rating", "VisitYear", "VisitMonth"]].describe().T.reset_index().rename(columns={"index": "Variabel"})
        st.dataframe(num, hide_index=True, width="stretch")
        H.callout("Rating berskala <b>ordinal</b>; rata-rata hanya ringkasan deskriptif. Median dan distribusi frekuensi "
                  "lebih tepat sebagai gambaran utama.")
        cat_desc = df[["VisitMode", "AttractionType", "Destination", "Continent"]].describe().T.reset_index()
        cat_desc = cat_desc.rename(columns={"index": "Variabel", "count": "Jumlah", "unique": "Kategori unik",
                                            "top": "Modus", "freq": "Frekuensi modus"})
        st.dataframe(cat_desc, hide_index=True, width="stretch")
