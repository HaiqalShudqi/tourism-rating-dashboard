"""PAGE 1 — Overview."""
import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V


def render(df_all, df, f):
    st.markdown(
        '<div class="hero"><div class="eyebrow">Final Project • Analisis Data Statistik</div>'
        '<h1>Pemodelan Rating Wisatawan Berdasarkan Karakteristik Perjalanan dan Atraksi Wisata '
        'Menggunakan Regresi Logistik Ordinal</h1>'
        '<p>Penelitian kuantitatif observasional atas transaksi/ulasan wisata TripAdvisor di tiga destinasi '
        '(Bali, Malang, Yogyakarta). Rating 1–5 diperlakukan sebagai variabel ordinal dan dimodelkan dengan '
        'cumulative logit — seluruh hasil dibaca sebagai <b>asosiasi</b>, bukan sebab-akibat.</p></div>',
        unsafe_allow_html=True)

    filtered = len(df) != len(df_all)
    high = (df["Rating"] >= 4).mean() * 100
    users = df["UserId"].nunique()
    sub_f = "terfilter" if filtered else "seluruh data"
    H.kpi_row([
        ("🧾", "Observasi (transaksi)", H.fmt_int(len(df)), f"dari {len(df_all):,} • {sub_f}", True),
        ("👥", "Pengguna unik", H.fmt_int(users),
         f"≈ {len(df) / users:.2f} transaksi per pengguna", False),
        ("🏛️", "Atraksi unik", H.fmt_int(df["AttractionId"].nunique()), f"{df['AttractionType'].nunique()} jenis atraksi", False),
        ("⭐", "Kategori rating", "5", "ordinal 1 – 5", False),
        ("👍", "Rating 4–5", H.fmt_pct(high), f"median rating {df['Rating'].median():.0f}", False),
    ])
    st.write("")
    H.kpi_row([
        ("🧩", "Jumlah variabel", str(df_all.shape[1]), "kolom dataset analisis", False),
        ("🧳", "VisitMode", str(df["VisitMode"].nunique()), "kelompok perjalanan", False),
        ("📍", "Destinasi", str(df["Destination"].nunique()), ", ".join(sorted(df["Destination"].unique())), False),
        ("🌍", "Benua asal", str(df["Continent"].nunique()), "asal pengguna", False),
        ("📅", "Periode", f"{df['VisitYear'].min()}–{df['VisitYear'].max()}", "tahun kunjungan", False),
    ])
    st.markdown(f'<p class="sec-sub" style="margin-top:8px">Filter aktif: {H.active_filter_chips(f, df_all)} '
                '— KPI & grafik di halaman ini bersifat <i>eksplorasi dinamis</i> dari dataset final.</p>',
                unsafe_allow_html=True)

    H.section("Bagaimana distribusi rating?", "Rating 1–5 pada data yang lolos filter.", "⭐")
    c1, c2 = st.columns([3, 2])
    kind = c1.radio("Tampilan", ["Bar", "Donut"], horizontal=True, label_visibility="collapsed", key="ov_kind")
    with c1:
        st.plotly_chart(V.rating_distribution(df, kind, "Distribusi rating wisatawan"), width="stretch")
    with c2:
        s_mode = H.rating_summary(df, "VisitMode")
        st.plotly_chart(V.metric_bar(s_mode, "VisitMode", "Pct_4_5", "Rating 4–5 per VisitMode", "% rating 4–5",
                                     C.MODE_COLORS, ref_line=high, fmt=".1f"), width="stretch")

    H.section("Tujuan analisis", "Empat pertanyaan penelitian (RQ) dari Research Design.", "🎯")
    rq = [
        ("RQ1", "Distribusi rating", "Bagaimana karakteristik distribusi rating menurut kelompok perjalanan, jenis atraksi, dan destinasi?"),
        ("RQ2", "Perbedaan rating", "Apakah distribusi rating berbeda menurut kelompok perjalanan dan jenis atraksi? (Kruskal–Wallis, Dunn–Holm)"),
        ("RQ3", "Faktor berasosiasi", "Faktor apa yang berasosiasi dengan peluang rating lebih tinggi? (regresi logistik ordinal)"),
        ("RQ4", "Interaksi", "Apakah hubungan VisitMode–rating berbeda menurut destinasi? (LRT Model 2 vs 3)"),
    ]
    for col, (tag, t, b) in zip(st.columns(4), rq):
        col.markdown(H.card(t, f"<p>{b}</p>", tag), unsafe_allow_html=True)

    H.section("Alur penelitian", icon="🧭")
    steps = ["Audit data & integrasi tabel", "EDA & distribusi rating", "Kruskal–Wallis + Dunn–Holm",
             "Regresi logistik ordinal (3 model)", "LRT interaksi & prediksi", "Diagnostik & bootstrap pengguna"]
    for i, (col, t) in enumerate(zip(st.columns(len(steps)), steps), 1):
        col.markdown(f'<div class="step"><div class="n">{i}</div><div class="t">{t}</div></div>', unsafe_allow_html=True)

    H.section("Ringkasan karakteristik data", icon="🧱")
    t1, t2 = st.tabs(["Variabel & kategori", "Distribusi singkat"])
    with t1:
        import pandas as pd
        info = pd.DataFrame([
            ("Rating", "Respons (ordinal)", "5 kategori (1–5)"),
            ("VisitMode", "Prediktor utama", f"{df_all.VisitMode.nunique()} kategori"),
            ("AttractionType", "Prediktor utama", f"{df_all.AttractionType.nunique()} kategori"),
            ("Destination", "Prediktor tambahan", f"{df_all.Destination.nunique()} kategori"),
            ("Continent", "Kontrol", f"{df_all.Continent.nunique()} kategori"),
            ("VisitYear / VisitMonth", "Kontrol", f"{df_all.VisitYear.nunique()} tahun / 12 bulan"),
            ("UserId", "Pengenal pengguna (klaster) — bukan prediktor", f"{df_all.UserId.nunique():,} unik"),
            ("TransactionId", "Pengenal transaksi — bukan prediktor", f"{df_all.TransactionId.nunique():,} unik"),
        ], columns=["Variabel", "Peran", "Keterangan"])
        st.dataframe(info, hide_index=True, width="stretch")
    with t2:
        a, b = st.columns(2)
        s_dest = H.rating_summary(df, "Destination")
        a.plotly_chart(V.metric_bar(s_dest, "Destination", "Transaksi", "Transaksi per destinasi", "Transaksi",
                                    C.DEST_COLORS, fmt=",.0f"), width="stretch")
        s_type = df.groupby("AttractionType", observed=True).size().reset_index(name="Transaksi")
        s_type = H.rating_summary(df, "AttractionType")
        b.plotly_chart(V.metric_bar(s_type.nlargest(8, "Transaksi"), "AttractionType", "Transaksi",
                                    "8 jenis atraksi terbanyak", "Transaksi", fmt=",.0f"), width="stretch")

    H.section("Temuan utama penelitian", "Diambil langsung dari tabel hasil analisis (tidak dihitung ulang).", "💡")
    kw = D.load_table("Kruskal_Wallis").set_index("Variabel Pengelompokan")
    lrt = D.load_table("LRT_M2_vs_M3").iloc[0]
    ro = D.load_table("Rating_Overall")
    top5 = ro.loc[ro["Frekuensi"].idxmax()]
    hi_all = ro.loc[ro["Rating"] >= 4, "Persentase (%)"].sum()
    wald = D.load_table("Joint_Wald_M2")
    sig_blocks = wald.loc[wald["p-value"] < C.ALPHA, "Blok Variabel"].tolist()
    H.numbered([
        f"<b>Rating cenderung tinggi:</b> rating paling sering adalah <b>{int(top5['Rating'])}</b> "
        f"({top5['Persentase (%)']:.2f}%); rating 4–5 mencakup <b>{hi_all:.2f}%</b> dari {int(ro['Frekuensi'].sum()):,} transaksi.",
        f"<b>Perbedaan antar kelompok:</b> Kruskal–Wallis menolak H0 untuk VisitMode (H = {kw.loc['VisitMode','Statistik H']:.1f}, "
        f"ε² = {kw.loc['VisitMode','Epsilon-squared']:.4f}) dan AttractionType (H = {kw.loc['AttractionType','Statistik H']:.1f}, "
        f"ε² = {kw.loc['AttractionType','Epsilon-squared']:.4f}) — ukuran efek AttractionType jauh lebih besar.",
        f"<b>Regresi ordinal (Model 2):</b> blok signifikan pada α = 0,05: {', '.join(sig_blocks)}.",
        f"<b>Interaksi:</b> LRT Model 2 vs 3 signifikan (χ² = {lrt['Statistik LRT']:.2f}, df = {int(lrt['df'])}, "
        f"p = {lrt['p-value']:.2e}) — asosiasi VisitMode dengan rating berbeda menurut Destination.",
    ])
    H.callout("Seluruh temuan adalah <b>asosiasi</b> pada data observasional; transaksi dari pengguna yang sama "
              "mungkin tidak independen (lihat halaman Diagnostics & Robustness).", "warn")
