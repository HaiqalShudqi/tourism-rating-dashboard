"""PAGE 3 — Exploratory Data Analysis (interaktif, mengikuti filter global)."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import helpers as H
from utils import visualizations as V

METRICS = {
    "% rating 4–5": ("Pct_4_5", ".1f"),
    "Jumlah transaksi": ("Transaksi", ",.0f"),
    "Pengguna unik": ("Pengguna unik", ",.0f"),
    "Rata-rata rating (deskriptif)": ("Rata-rata", ".2f"),
}


def _compare(df, cat, title, key, color_map=None):
    s = H.rating_summary(df, cat)
    view = st.radio("Tampilan", ["Komposisi rating (100%)", "% rating 4–5", "Jumlah transaksi"], horizontal=True,
                    key=key, label_visibility="collapsed")
    overall = (df["Rating"] >= 4).mean() * 100
    if view.startswith("Komposisi"):
        fig = V.rating_stack(s, cat, f"Komposisi rating menurut {title}")
    elif view.startswith("%"):
        fig = V.metric_bar(s, cat, "Pct_4_5", f"Proporsi rating 4–5 menurut {title}", "% rating 4–5",
                           color_map, ref_line=overall)
    else:
        fig = V.metric_bar(s, cat, "Transaksi", f"Jumlah transaksi menurut {title}", "Transaksi", color_map, fmt=",.0f")
    st.plotly_chart(fig, width="stretch")
    return s


def render(df_all, df, f):
    H.page_header("📊", "Exploratory Data Analysis",
                  "Jelajahi pola rating secara interaktif. Seluruh grafik mengikuti filter global (VisitMode, AttractionType, "
                  "Destination, tahun, bulan) dan dapat di-hover, di-zoom, serta diunduh.")
    st.markdown(f'<p class="sec-sub">Filter aktif: {H.active_filter_chips(f, df_all)} • '
                f'<b>{len(df):,}</b> transaksi dari <b>{df["UserId"].nunique():,}</b> pengguna unik</p>', unsafe_allow_html=True)
    H.callout("Perbedaan <b>transaksi</b> vs <b>pengguna unik</b>: satu pengguna dapat memiliki beberapa transaksi, sehingga "
              "jumlah pengguna unik antar-kelompok <i>tidak</i> dapat dijumlahkan menjadi total pengguna. Tooltip menampilkan keduanya.")

    t = st.tabs(["⭐ Rating", "🧳 VisitMode", "🏛️ AttractionType", "📍 Destination", "📅 Waktu", "🔥 Heatmap", "🔬 Lanjutan"])

    with t[0]:
        c1, c2 = st.columns(2)
        kind = c1.radio("Jenis grafik", ["Bar", "Donut"], horizontal=True, key="eda_kind")
        c1.plotly_chart(V.rating_distribution(df, kind, "Distribusi rating"), width="stretch")
        n = df["Rating"].value_counts().reindex(C.RATINGS, fill_value=0)
        tab = pd.DataFrame({"Rating": C.RATINGS, "Frekuensi": n.values, "Persentase (%)": n.values / n.sum() * 100})
        tab["Persentase kumulatif (%)"] = tab["Persentase (%)"].cumsum()
        c2.markdown("**Tabel frekuensi (data terfilter)**")
        c2.dataframe(tab, hide_index=True, width="stretch", column_config={
            "Persentase (%)": st.column_config.NumberColumn(format="%.2f"),
            "Persentase kumulatif (%)": st.column_config.NumberColumn(format="%.2f")})
        c2.metric("Median rating", f"{df['Rating'].median():.0f}")
        c2.metric("Modus rating", f"{int(df['Rating'].mode().iloc[0])}")
        H.download_df(tab, "eda_distribusi_rating.csv", key="dl_eda_rating")

    with t[1]:
        c1, c2 = st.columns([3, 2])
        with c1:
            s = _compare(df, "VisitMode", "VisitMode", "eda_vm", C.MODE_COLORS)
        c2.markdown("**Ringkasan per VisitMode**")
        c2.dataframe(s[["VisitMode", "Transaksi", "Pengguna unik", "Pct_4_5"]].rename(columns={"Pct_4_5": "% 4–5"}),
                     hide_index=True, width="stretch",
                     column_config={"% 4–5": st.column_config.NumberColumn(format="%.2f")})
        H.download_df(s, "eda_rating_visitmode.csv", key="dl_eda_vm")

    with t[2]:
        s = _compare(df, "AttractionType", "AttractionType", "eda_at")
        small = s[s["Transaksi"] < C.SMALL_CELL_THRESHOLD * 2]
        if len(small):
            H.callout("⚠️ Kelompok dengan transaksi sangat sedikit (&lt; 60) pada filter ini: "
                      + ", ".join(f"{r.AttractionType} (n={r.Transaksi})" for r in small.itertuples())
                      + ". Proporsinya kurang stabil.", "warn")
        with st.expander("Tabel lengkap AttractionType"):
            st.dataframe(s.sort_values("Transaksi", ascending=False), hide_index=True, width="stretch")
            H.download_df(s, "eda_rating_attractiontype.csv", key="dl_eda_at")

    with t[3]:
        c1, c2 = st.columns([3, 2])
        with c1:
            s = _compare(df, "Destination", "Destination", "eda_dest", C.DEST_COLORS)
        c2.markdown("**Ringkasan per Destination**")
        c2.dataframe(s[["Destination", "Transaksi", "Pengguna unik", "Pct_4_5"]].rename(columns={"Pct_4_5": "% 4–5"}),
                     hide_index=True, width="stretch",
                     column_config={"% 4–5": st.column_config.NumberColumn(format="%.2f")})

    with t[4]:
        c0, c1 = st.columns([2, 1])
        metric_name = c0.radio("Metrik", ["Jumlah transaksi", "% rating 4–5", "Rata-rata rating (deskriptif)"],
                               horizontal=True, key="eda_tm")
        style = c1.radio("Gaya", ["Bar", "Garis"], horizontal=True, key="eda_ts")
        col, fmt = METRICS[metric_name]
        a, b = st.columns(2)
        for holder, by, lab in ((a, "VisitYear", "Tahun"), (b, "VisitMonth", "Bulan")):
            s = H.rating_summary(df, by).sort_values(by)
            x = s[by].astype(str) if by == "VisitYear" else [C.MONTH_LABELS[int(m) - 1] for m in s[by]]
            cd = list(zip(s["Transaksi"], s["Pengguna unik"], s["Pct_4_5"]))
            ht = (f"<b>%{{x}}</b><br>{metric_name}: %{{y:{fmt}}}<br>Transaksi: %{{customdata[0]:,}}"
                  "<br>Pengguna unik: %{customdata[1]:,}<br>% 4–5: %{customdata[2]:.1f}<extra></extra>")
            if style == "Bar":
                tr = go.Bar(x=x, y=s[col], marker_color=C.PRIMARY, customdata=cd, hovertemplate=ht)
            else:
                tr = go.Scatter(x=x, y=s[col], mode="lines+markers", line=dict(color=C.PRIMARY, width=3),
                                marker=dict(size=9, color=C.DEEP), customdata=cd, hovertemplate=ht)
            fig = go.Figure(tr)
            fig.update_xaxes(type="category", title=lab + " kunjungan")
            fig.update_yaxes(title=metric_name)
            holder.plotly_chart(V.finish(fig, 380, f"{metric_name} per {lab.lower()}", False), width="stretch")
        if df["VisitYear"].between(2020, 2022).any():
            H.callout("Tahun 2020–2022 mencakup periode pandemi; penurunan/perubahan volume di sini bersifat deskriptif "
                      "dan tidak ditafsirkan sebab-akibat.", "note")

    with t[5]:
        metric_name = st.selectbox("Isi sel heatmap", list(METRICS), key="eda_hm")
        col, fmt = METRICS[metric_name]
        s = H.rating_summary(df, ["VisitMode", "Destination"])
        z = s.pivot(index="VisitMode", columns="Destination", values=col)
        n = s.pivot(index="VisitMode", columns="Destination", values="Transaksi")
        stars = n.map(lambda v: "" if pd.isna(v) else ("*" if v < C.SMALL_CELL_THRESHOLD else ""))
        text = z.copy().astype(object)
        for r in z.index:
            for c in z.columns:
                v = z.loc[r, c]
                text.loc[r, c] = "—" if pd.isna(v) else f"{v:{fmt}}{stars.loc[r, c]}"
        st.plotly_chart(V.heatmap(z, text, f"{metric_name}: VisitMode × Destination", metric_name, fmt=fmt, custom=n),
                        width="stretch")
        st.caption(f"Tanda “\\*” = sel jarang (n < {C.SMALL_CELL_THRESHOLD}) pada filter saat ini; “—” = tidak ada transaksi.")
        with st.expander("Tabel silang jumlah transaksi"):
            st.dataframe(n.fillna(0).astype(int), width="stretch")

    with t[6]:
        a, b = st.columns(2)
        s_c = H.rating_summary(df, "Continent")
        a.plotly_chart(V.rating_stack(s_c, "Continent", "Komposisi rating menurut benua asal pengguna"), width="stretch")
        s_a = H.rating_summary(df, ["Attraction", "AttractionType", "Destination"])
        fig = go.Figure()
        for dest, sub in s_a.groupby("Destination", observed=True):
            fig.add_trace(go.Scatter(
                x=sub["Transaksi"], y=sub["Pct_4_5"], mode="markers", name=str(dest),
                marker=dict(size=14, color=C.DEST_COLORS.get(str(dest), C.PRIMARY), opacity=.8, line=dict(color="#fff", width=1)),
                customdata=list(zip(sub["Attraction"], sub["AttractionType"], sub["Pengguna unik"])),
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>Transaksi: %{x:,}"
                              "<br>Pengguna unik: %{customdata[2]:,}<br>% 4–5: %{y:.1f}<extra></extra>"))
        fig.update_xaxes(type="log", title="Jumlah transaksi (skala log)")
        fig.update_yaxes(title="% rating 4–5")
        b.plotly_chart(V.finish(fig, 420, "Setiap titik = satu atraksi"), width="stretch")
        st.dataframe(s_a.sort_values("Pct_4_5", ascending=False)[["Attraction", "AttractionType", "Destination", "Transaksi", "Pengguna unik", "Pct_4_5"]]
                     .rename(columns={"Pct_4_5": "% 4–5"}), hide_index=True, width="stretch",
                     column_config={"% 4–5": st.column_config.NumberColumn(format="%.2f")})
