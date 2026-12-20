"""Dashboard Final Project ADS — Pemodelan Rating Wisatawan (Regresi Logistik Ordinal).

Jalankan:  streamlit run app.py
"""
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import theme
from views import (conclusion, dataset, diagnostics, eda, interaction, overview,
                   regression, testing)

st.set_page_config(page_title="Dashboard Rating Wisatawan", page_icon="🟣", layout="wide",
                   initial_sidebar_state="expanded")
theme.apply_theme()

df_all = D.load_dataset()
YEAR_MIN, YEAR_MAX = int(df_all["VisitYear"].min()), int(df_all["VisitYear"].max())
OPTIONS = {
    "f_dest": sorted(df_all["Destination"].unique()),
    "f_mode": sorted(df_all["VisitMode"].unique()),
    "f_atype": sorted(df_all["AttractionType"].unique()),
    "f_month": list(range(1, 13)),
}


def default_filters() -> dict:
    return {**{k: list(v) for k, v in OPTIONS.items()}, "f_year": (YEAR_MIN, YEAR_MAX)}


def reset_filters() -> None:
    for k, v in default_filters().items():
        st.session_state[k] = v


for k, v in default_filters().items():
    st.session_state.setdefault(k, v)

# ------------------------------- SIDEBAR -------------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="b-top">Final Project • Analisis Data Statistik</div>'
        '<div class="b-title">Rating Wisatawan<br>Regresi Logistik Ordinal</div></div>',
        unsafe_allow_html=True)

    st.markdown('<div class="side-label">Navigasi</div>', unsafe_allow_html=True)
    labels = [f"{i}  {n}" for i, n in C.PAGES]
    choice = st.radio("Navigasi", labels, key="nav", label_visibility="collapsed")
    page = C.PAGES[labels.index(choice)][1]

    st.markdown('<div class="side-label">Filter global (deskriptif)</div>', unsafe_allow_html=True)
    st.multiselect("Destination", OPTIONS["f_dest"], key="f_dest")
    st.multiselect("VisitMode", OPTIONS["f_mode"], key="f_mode")
    st.multiselect("AttractionType", OPTIONS["f_atype"], key="f_atype")
    st.slider("Tahun kunjungan", YEAR_MIN, YEAR_MAX, key="f_year")
    st.multiselect("Bulan kunjungan", OPTIONS["f_month"], key="f_month",
                   format_func=lambda m: C.MONTH_LABELS[m - 1])
    st.button("↺ Reset filter", on_click=reset_filters, width="stretch")

    f = {"dest": st.session_state.f_dest, "mode": st.session_state.f_mode, "atype": st.session_state.f_atype,
         "year": st.session_state.f_year, "month": st.session_state.f_month}
    df_f = D.apply_filters(df_all, f)
    st.caption(f"**{len(df_f):,}** dari {len(df_all):,} transaksi lolos filter. "
               "Filter hanya memengaruhi Overview, Dataset Exploration, dan EDA; hasil inferensial tidak dihitung ulang.")

    with st.expander("ℹ️ Sumber data & metodologi"):
        st.markdown(
            "**Data:** Dataset 2 — transaksi/ulasan wisata TripAdvisor (2013–2022). Unit analisis = satu baris "
            "transaksi; satu pengguna dapat memiliki banyak transaksi.\n\n"
            "**Metode:** Kruskal–Wallis, Dunn–Holm, regresi logistik ordinal (cumulative logit, 3 model), LRT, "
            "joint Wald, diagnostik proportional odds (indikatif), bootstrap level pengguna (proporsi rating 4–5).\n\n"
            "**Sumber hasil:** tabel & grafik yang diekspor notebook (`tables/`, `figures/`). Model tidak "
            "diestimasi ulang di aplikasi.")

# ------------------------------- ROUTING -------------------------------
if page in ("Overview", "Dataset Exploration", "EDA") and df_f.empty:
    st.warning("Tidak ada data yang cocok dengan kombinasi filter saat ini. Longgarkan filter atau tekan **Reset filter**.")
    st.stop()

if page == "Overview":
    overview.render(df_all, df_f, f)
elif page == "Dataset Exploration":
    dataset.render(df_all, df_f, f)
elif page == "EDA":
    eda.render(df_all, df_f, f)
elif page == "Statistical Testing":
    testing.render()
elif page == "Ordinal Regression":
    regression.render()
elif page == "Interaction Analysis":
    interaction.render()
elif page == "Diagnostics & Robustness":
    diagnostics.render()
else:
    conclusion.render(df_all)
