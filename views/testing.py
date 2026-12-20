"""PAGE 4 — Statistical Testing (Kruskal–Wallis & Dunn–Holm; hasil tetap dari notebook)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V


def eps_label(e: float) -> str:
    """Skala acuan Rea & Parker yang dipakai pada notebook."""
    if e < 0.01: return "diabaikan"
    if e < 0.04: return "lemah"
    if e < 0.16: return "sedang"
    if e < 0.36: return "relatif kuat"
    return "kuat"


def _dunn_matrix(d: pd.DataFrame):
    groups = sorted(set(d["Kelompok A"]) | set(d["Kelompok B"]))
    m = pd.DataFrame(np.nan, index=groups, columns=groups)
    sig = pd.DataFrame(False, index=groups, columns=groups)
    for r in d.itertuples(index=False):
        a, b = r[1], r[2]
        diff = r[5]
        m.loc[a, b], m.loc[b, a] = diff, -diff
        sig.loc[a, b] = sig.loc[b, a] = bool(r[9])
    order = m.mean(axis=1).sort_values().index
    return m.loc[order, order], sig.loc[order, order]


def _dunn_block(var: str, fig_file: str, key: str):
    d = D.load_table(f"Dunn_{var}")
    n_sig = int(d["Signifikan Holm"].sum())
    c = st.columns(3)
    c[0].metric("Pasangan dibandingkan", f"{len(d):,}")
    c[1].metric("Signifikan (Holm, α = 0,05)", f"{n_sig:,}")
    c[2].metric("Tidak signifikan", f"{len(d) - n_sig:,}")
    st.markdown(
        "**Cara membaca:** *Selisih mean rank (A−B)* positif berarti kelompok A memiliki peringkat rating rata-rata "
        "<b>lebih tinggi</b> daripada B (cenderung rating lebih tinggi); negatif sebaliknya. Pada heatmap, tanda <b>*</b> (VisitMode) atau <b>lingkaran kecil</b> (AttractionType) = signifikan setelah koreksi Holm.",
        unsafe_allow_html=True)
    mat, sig = _dunn_matrix(d)
    text = mat.copy().astype(object)
    for r in mat.index:
        for cc in mat.columns:
            v = mat.loc[r, cc]
            text.loc[r, cc] = "" if pd.isna(v) else f"{v:,.0f}{'*' if sig.loc[r, cc] else ''}"
    lim = float(np.nanmax(np.abs(mat.values)))
    fig = V.heatmap(mat, text, f"Selisih mean rank (baris − kolom) — Dunn, {var}",
                    "Selisih mean rank", colorscale=V.DIVERGING, fmt=",.0f", height=420 if len(mat) <= 6 else 780, zmid=0,
                    show_text=len(mat) <= 6)
    if len(mat) > 6:  # tandai signifikan dengan simbol (tidak hanya warna)
        ys, xs = np.where(sig.values)
        fig.add_trace(go.Scatter(x=mat.columns[xs], y=mat.index[ys], mode="markers", name="Signifikan (Holm)",
                                 marker=dict(symbol="circle-open", size=5, color=C.INK), hoverinfo="skip"))
        fig.update_layout(showlegend=True, margin=dict(l=10, r=20, t=96, b=36), legend=dict(orientation="h", y=1.04, x=0))
    fig.update_traces(selector=dict(type="heatmap"), zmin=-lim, zmax=lim)
    st.plotly_chart(fig, width="stretch")

    st.markdown("**Tabel pasangan**")
    c1, c2, c3 = st.columns([2, 2, 1])
    only_sig = c3.checkbox("Hanya signifikan", value=False, key=f"{key}_sig")
    groups = sorted(set(d["Kelompok A"]) | set(d["Kelompok B"]))
    pick = c1.multiselect("Tampilkan pasangan yang memuat kelompok", groups, key=f"{key}_g")
    sort_by = c2.selectbox("Urutkan", ["|Z| terbesar", "p-value Holm terkecil"], key=f"{key}_s")
    v = d.copy()
    if only_sig:
        v = v[v["Signifikan Holm"]]
    if pick:
        v = v[v["Kelompok A"].isin(pick) | v["Kelompok B"].isin(pick)]
    v = v.reindex(v["Z"].abs().sort_values(ascending=False).index) if sort_by.startswith("|Z|") else v.sort_values("p-value Holm")
    show = pd.DataFrame({
        "Kelompok A": v["Kelompok A"], "Kelompok B": v["Kelompok B"], "n A": v["n_A"], "n B": v["n_B"],
        "Selisih mean rank (A−B)": v["Selisih Mean Rank (A-B)"], "Z": v["Z"],
        "p-value": v["p-value"].map(H.fmt_p), "p-value Holm": v["p-value Holm"].map(H.fmt_p),
        "Keputusan (Holm)": np.where(v["Signifikan Holm"], "✔ Signifikan", "✖ Tidak signifikan"),
    })
    st.dataframe(show, hide_index=True, width="stretch", height=360, column_config={
        "Selisih mean rank (A−B)": st.column_config.NumberColumn(format="%.1f"), "Z": st.column_config.NumberColumn(format="%.2f")})
    H.download_df(d, f"dunn_holm_{var.lower()}.csv", "⬇️ Unduh tabel Dunn–Holm lengkap (CSV)", key=f"{key}_dl")
    with st.expander("Grafik asli dari notebook"):
        p = D.figure_path(fig_file)
        if p:
            st.image(p, width="stretch")


def render():
    H.page_header("🧪", "Statistical Testing",
                  "Uji non-parametrik untuk perbedaan distribusi/peringkat rating antar kelompok: Kruskal–Wallis dan post-hoc Dunn dengan koreksi Holm.")
    H.inferential_notice()
    kw = D.load_table("Kruskal_Wallis")

    H.section("Hasil Kruskal–Wallis", "Uji omnibus untuk VisitMode dan AttractionType (α = 0,05).", "🧮")
    for col, r in zip(st.columns(len(kw)), kw.itertuples(index=False)):
        sig = r[4] < C.ALPHA
        e = r[5]
        col.markdown(
            H.card(f"{r[0]}",
                   f"<p>{H.sig_badge(sig)}&nbsp; <b>{r[6]}</b></p>"
                   f"<p>Statistik H = <b>{r[3]:,.2f}</b> &nbsp;|&nbsp; df = <b>{int(r[1]) - 1}</b> &nbsp;|&nbsp; N = <b>{int(r[2]):,}</b><br>"
                   f"p-value: <b>{H.fmt_p(r[4])}</b> (ekspor: {H.fmt_p_exact(r[4])})<br>"
                   f"ε² = <b>{e:.4f}</b> → ukuran efek <b>{eps_label(e)}</b></p>",
                   f"{int(r[1])} kelompok"), unsafe_allow_html=True)

    tabs = st.tabs(["📌 Hipotesis & interpretasi", "📊 Perbandingan rating", "🔗 Dunn–Holm: VisitMode", "🔗 Dunn–Holm: AttractionType", "📋 Tabel hasil"])

    with tabs[0]:
        a, b = st.columns(2)
        a.markdown(H.card("Hipotesis", "<p><b>H0:</b> distribusi/peringkat Rating sama pada seluruh kelompok.<br>"
                          "<b>H1:</b> minimal satu kelompok memiliki distribusi/peringkat Rating yang berbeda.</p>"
                          "<p>Post-hoc Dunn (koreksi Holm) menguji tiap pasangan kelompok: H0 = peringkat rata-rata kedua kelompok sama.</p>",
                          "Dasar pengujian"), unsafe_allow_html=True)
        b.markdown(H.card("Cara membaca", "<p><b>Statistik H</b>: makin besar, makin besar perbedaan peringkat antar kelompok.<br>"
                          "<b>p-value</b> &lt; 0,05 → tolak H0.<br><b>ε² (epsilon-squared)</b>: ukuran efek; p-value sangat kecil dapat muncul pada sampel besar "
                          "walau perbedaannya kecil.</p>", "Panduan"), unsafe_allow_html=True)
        for r in kw.itertuples(index=False):
            sig = r[4] < C.ALPHA
            with st.expander(f"Interpretasi — {r[0]}", expanded=True):
                st.markdown(
                    f"- **Keputusan:** {'Tolak H0' if sig else 'Gagal menolak H0'} (p-value {H.fmt_p(r[4])} {'<' if sig else '≥'} 0,05).\n"
                    f"- **Makna:** {'terdapat bukti bahwa distribusi/peringkat Rating berbeda antar kelompok ' + r[0] if sig else 'belum cukup bukti perbedaan antar kelompok ' + r[0]}.\n"
                    f"- **Ukuran efek:** ε² = {r[5]:.4f} ({eps_label(r[5])}) — "
                    f"{'perbedaan signifikan secara statistik namun kecil secara praktis.' if r[5] < 0.04 else 'perbedaan berukuran sedang, jauh lebih besar dibanding VisitMode.'}")
        H.callout("⚠️ <b>Keterbatasan:</b> Kruskal–Wallis dan Dunn standar <b>tidak memperhitungkan klaster pengguna</b> "
                  "(satu pengguna dapat memiliki banyak transaksi). Hasilnya diperlakukan sebagai analisis pendukung dan dibaca bersama "
                  "bootstrap level pengguna pada halaman Diagnostics & Robustness. Hasil menunjukkan asosiasi, bukan sebab-akibat.", "warn")

    with tabs[1]:
        sel = st.radio("Kelompok", ["VisitMode", "AttractionType"], horizontal=True, key="ts_cmp")
        t = D.load_table("Rating_VisitMode" if sel == "VisitMode" else "Rating_Attraction")
        t = t.rename(columns={f"pct_Rating_{r}": f"pct{r}" for r in C.RATINGS} | {f"n_Rating_{r}": f"n{r}" for r in C.RATINGS})
        t = t.rename(columns={"Total": "Transaksi", "Pct_Rating_4_5": "Pct_4_5"})
        fig = V.rating_stack(t, sel, f"Komposisi rating menurut {sel} (seluruh data)")
        st.plotly_chart(fig, width="stretch")
        show = D.load_table("Rating_VisitMode" if sel == "VisitMode" else "Rating_Attraction")
        keep = [sel, "Total", "Median_Rating", "Pct_Rating_4_5"] + [f"pct_Rating_{r}" for r in C.RATINGS]
        st.dataframe(show[keep].sort_values("Pct_Rating_4_5", ascending=False), hide_index=True, width="stretch")
        p = D.figure_path("11a_mean_rank_visitmode.png" if sel == "VisitMode" else "11b_mean_rank_attractiontype.png")
        with st.expander("Peringkat rata-rata (mean rank) per kelompok — grafik notebook"):
            if p:
                st.image(p, width="stretch")
        p2 = D.figure_path("10_kruskal_wallis_ukuran_efek.png")
        with st.expander("Ukuran efek Kruskal–Wallis — grafik notebook"):
            if p2:
                st.image(p2, width="stretch")

    with tabs[2]:
        _dunn_block("VisitMode", "12_dunn_visitmode.png", "dn_vm")
    with tabs[3]:
        _dunn_block("AttractionType", "13_dunn_attractiontype.png", "dn_at")
    with tabs[4]:
        st.markdown("**Kruskal–Wallis**")
        st.dataframe(kw, hide_index=True, width="stretch")
        H.download_df(kw, "kruskal_wallis.csv", key="dl_kw")
        st.caption("p-value AttractionType tercatat 0.0 pada ekspor; dibaca sebagai p < 0.001.")
