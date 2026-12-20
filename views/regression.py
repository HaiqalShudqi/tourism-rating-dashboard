"""PAGE 5 — Ordinal Logistic Regression (Model 1–3; hasil tetap dari notebook)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V

MODEL_LABEL = {1: "Model 1", 2: "Model 2", 3: "Model 3"}
MODEL_DESC = {
    1: "VisitMode + AttractionType",
    2: "VisitMode + AttractionType + Destination + Continent + VisitYear + VisitMonth",
    3: "Model 2 + interaksi VisitMode × Destination",
}
MODEL_ROLE = {1: "Model dasar (prediktor utama saja)", 2: "Model utama (dengan variabel kontrol)", 3: "Model dengan interaksi (untuk RQ4)"}


def interpret(row) -> str:
    """Kalimat interpretasi dibangun dari OR/CI/p pada tabel — mengikuti parameterisasi cumulative logit notebook."""
    or_, lo, hi, p = row["OR"], row["OR CI 95% Bawah"], row["OR CI 95% Atas"], row["p-value"]
    stat = f"OR = {or_:.3f}, CI 95% {lo:.3f}–{hi:.3f}, p {('< 0.001' if p < 0.001 else '= ' + format(p, '.3f'))}"
    if row["Jenis"] == "Interaksi":
        return (f"**{row['Blok']}: {row['Kategori']}** ({stat}). Ini koefisien *interaksi*: selisih asosiasi VisitMode "
                f"(relatif ke kategori referensinya) pada destinasi tersebut dibanding destinasi referensi. "
                f"{'Signifikan' if p < C.ALPHA else 'Tidak signifikan'} pada α = 0,05. Koefisien interaksi tidak dibaca sendirian — "
                "lihat LRT dan probabilitas prediksi pada halaman Interaction Analysis.")
    ref = row["Referensi"].split("=", 1)[1]
    var, cat = row["Blok"], row["Kategori"]
    if p >= C.ALPHA:
        return (f"Dibanding **{ref}**, kategori **{cat}** pada **{var}** **tidak menunjukkan asosiasi yang signifikan** dengan "
                f"rating pada α = 0,05 ({stat}; CI memuat 1), dengan prediktor lain dikendalikan.")
    arah = "lebih besar" if or_ > 1 else "lebih kecil"
    pct = abs(or_ - 1) * 100
    return (f"Dibanding **{ref}**, kategori **{cat}** pada **{var}** berasosiasi dengan odds berada pada kategori rating **lebih tinggi** "
            f"yang **{arah}** — sekitar **{pct:.1f}% {'lebih tinggi' if or_ > 1 else 'lebih rendah'}** ({stat}), dengan prediktor lain "
            "dikendalikan. Ini asosiasi, bukan efek kausal.")


def _display(d: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "Blok variabel": d["Blok"], "Kategori": d["Kategori"], "Referensi": d["Referensi"],
        "Koefisien (log-odds)": d["Koefisien"], "Std. Error": d["Std. Error"], "z (Wald)": d["z (Wald)"],
        "p-value": d["p-value"].map(H.fmt_p), "OR": d["OR"], "OR CI 95% bawah": d["OR CI 95% Bawah"],
        "OR CI 95% atas": d["OR CI 95% Atas"],
        "Keputusan 5%": np.where(d["Signifikan"], "✔ Signifikan", "✖ Tidak signifikan"),
    })


def _model_tab(n: int):
    coef = D.load_coefficients(n)
    fit = D.load_table("Model_Fit").set_index("Nama Model").loc[MODEL_LABEL[n]]
    pred = coef[coef["Jenis"] != "Threshold"]
    thr = coef[coef["Jenis"] == "Threshold"]

    st.markdown(f'<div class="callout"><b>{MODEL_LABEL[n]} — {MODEL_ROLE[n]}</b><br>Spesifikasi: {MODEL_DESC[n]}</div>', unsafe_allow_html=True)
    H.kpi_row([
        ("🧮", "Jumlah prediktor", str(int(fit["Jumlah Prediktor"])), f"N = {int(fit['Jumlah Observasi']):,}", True),
        ("📉", "Log-likelihood", f"{fit['Log-Likelihood']:,.1f}", "lebih mendekati 0 = lebih baik", False),
        ("🅰️", "AIC", f"{fit['AIC']:,.0f}", "lebih kecil = lebih baik", False),
        ("🅱️", "BIC", f"{fit['BIC']:,.0f}", "lebih kecil = lebih baik", False),
        ("✅", "Konvergensi", "Ya ✔" if fit["Konvergen"] else "Tidak ✖", f"konvergen • {int(fit['Iterasi'])} iterasi" if fit["Konvergen"] else "tidak konvergen", False),
    ])
    st.write("")
    ref = D.load_metadata()["analysis"]["kategori_referensi"]
    st.markdown("**Kategori referensi:** " + H.chips([f"{k} = {v}" for k, v in ref.items()]), unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns([2.2, 1.2, 2, 1.6])
    blocks = c1.multiselect("Blok variabel", list(dict.fromkeys(pred["Blok"])), key=f"m{n}_blk", placeholder="Semua blok")
    only_sig = c2.checkbox("Hanya signifikan", key=f"m{n}_sig")
    q = c3.text_input("Cari kategori", key=f"m{n}_q", placeholder="mis. Water Parks")
    order = c4.selectbox("Urutkan", ["Urutan model", "p-value terkecil", "OR terbesar", "OR terkecil"], key=f"m{n}_ord")
    v = pred.copy()
    if blocks:
        v = v[v["Blok"].isin(blocks)]
    if only_sig:
        v = v[v["Signifikan"]]
    if q.strip():
        v = v[v["Kategori"].str.contains(q.strip(), case=False, regex=False) | v["Blok"].str.contains(q.strip(), case=False, regex=False)]
    if order == "p-value terkecil":
        v = v.sort_values("p-value")
    elif order == "OR terbesar":
        v = v.sort_values("OR", ascending=False)
    elif order == "OR terkecil":
        v = v.sort_values("OR")
    st.caption(f"Menampilkan {len(v)} dari {len(pred)} prediktor. "
               f"Signifikan pada α = 0,05: {int(pred['Signifikan'].sum())} prediktor.")
    if v.empty:
        st.info("Tidak ada prediktor yang cocok dengan filter.")
        return

    t_forest, t_table, t_interp = st.tabs(["🌲 Forest plot odds ratio", "📋 Tabel koefisien", "💬 Interpretasi"])
    with t_forest:
        st.plotly_chart(V.forest_or(v.reset_index(drop=True), f"{MODEL_LABEL[n]} — odds ratio & CI 95%"), width="stretch")
        H.callout("<b>Membaca OR (cumulative logit):</b> OR &gt; 1 → odds berada pada kategori rating <i>lebih tinggi</i> lebih besar "
                  "dibanding kategori referensi; OR &lt; 1 → lebih kecil. Jika CI 95% memuat 1, asosiasi tidak signifikan. "
                  "Arah ditentukan oleh OR/CI terhadap kategori referensi, bukan oleh tanda koefisien semata.")
    with t_table:
        st.dataframe(_display(v), hide_index=True, width="stretch", height=440, column_config={
            "Koefisien (log-odds)": st.column_config.NumberColumn(format="%.4f"),
            "Std. Error": st.column_config.NumberColumn(format="%.4f"),
            "z (Wald)": st.column_config.NumberColumn(format="%.2f", help="Dihitung = koefisien / standard error"),
            "OR": st.column_config.NumberColumn(format="%.3f"),
            "OR CI 95% bawah": st.column_config.NumberColumn(format="%.3f"),
            "OR CI 95% atas": st.column_config.NumberColumn(format="%.3f")})
        raw = D.load_table(f"Coef_Model_{n}")
        H.download_df(raw, f"koefisien_model_{n}.csv", "⬇️ Unduh tabel koefisien asli (CSV)", key=f"dl_coef{n}")
        st.caption("z (Wald) = koefisien ÷ standard error (dihitung dari tabel ekspor). p-value 0 pada ekspor ditampilkan sebagai “< 0.001”.")
        with st.expander("Parameter threshold (cut-point) — bukan prediktor"):
            st.dataframe(thr[["Kategori", "Koefisien", "Std. Error", "p-value"]], hide_index=True, width="stretch")
            st.caption("Threshold menentukan batas antar-kategori rating; bukan karakteristik wisatawan/atraksi sehingga OR-nya tidak diinterpretasikan.")
    with t_interp:
        pick = st.selectbox("Pilih prediktor untuk dijelaskan", v.index, key=f"m{n}_pick",
                            format_func=lambda i: f"{v.loc[i, 'Blok']}: {v.loc[i, 'Kategori']}")
        row = v.loc[pick]
        st.markdown(f"{H.sig_badge(bool(row['Signifikan']))}", unsafe_allow_html=True)
        st.markdown(interpret(row))
        top = pred[pred["Signifikan"]].sort_values("OR")
        with st.expander("Ringkasan arah asosiasi signifikan", expanded=False):
            if top.empty:
                st.write("Tidak ada koefisien signifikan.")
            else:
                hi_ = top.iloc[-1]; lo_ = top.iloc[0]
                st.markdown(f"- OR signifikan **terbesar**: {hi_['Blok']} – {hi_['Kategori']} (OR = {hi_['OR']:.3f}).\n"
                            f"- OR signifikan **terkecil**: {lo_['Blok']} – {lo_['Kategori']} (OR = {lo_['OR']:.3f}).")
        with st.expander("Catatan parameterisasi & asumsi"):
            st.markdown(
                "- Model: **regresi logistik ordinal (cumulative logit)** dengan asumsi proportional odds; satu OR berlaku untuk semua batas kumulatif.\n"
                "- OR dibandingkan dengan **kategori referensi** dan dengan prediktor lain dikendalikan.\n"
                "- Standard error mengasumsikan transaksi independen; pengguna dengan banyak transaksi dapat membuat SE terlalu optimistis.\n"
                "- Hasil adalah **asosiasi**, bukan sebab-akibat.")


def _compare_tab():
    fit = D.load_table("Model_Fit").copy()
    fit["ΔAIC"] = fit["AIC"] - fit["AIC"].min()
    fit["ΔBIC"] = fit["BIC"] - fit["BIC"].min()
    fit["Δ Log-lik vs Model 1"] = fit["Log-Likelihood"] - fit["Log-Likelihood"].iloc[0]
    best_aic = fit.loc[fit["AIC"].idxmin(), "Nama Model"]
    best_bic = fit.loc[fit["BIC"].idxmin(), "Nama Model"]
    H.callout(f"AIC terendah: <b>{best_aic}</b> • BIC terendah: <b>{best_bic}</b> • "
              f"seluruh model konvergen: <b>{'ya' if fit['Konvergen'].all() else 'tidak'}</b>. "
              "BIC memberi penalti kompleksitas lebih besar daripada AIC sehingga kedua kriteria dapat memilih model berbeda.")
    st.dataframe(fit, hide_index=True, width="stretch", column_config={
        "Log-Likelihood": st.column_config.NumberColumn(format="%.1f"), "AIC": st.column_config.NumberColumn(format="%.1f"),
        "BIC": st.column_config.NumberColumn(format="%.1f"), "ΔAIC": st.column_config.NumberColumn(format="%.1f"),
        "ΔBIC": st.column_config.NumberColumn(format="%.1f"), "Δ Log-lik vs Model 1": st.column_config.NumberColumn(format="%.1f")})
    st.caption("Kolom Δ dihitung dari tabel Model_Fit (selisih terhadap nilai terbaik/Model 1); nilai dasar AIC/BIC/LL tidak diubah.")
    fig = make_subplots(rows=1, cols=3, subplot_titles=["Selisih AIC (0 = terbaik)", "Selisih BIC (0 = terbaik)", "Tambahan log-lik vs Model 1"])
    for i, col in enumerate(["ΔAIC", "ΔBIC", "Δ Log-lik vs Model 1"], 1):
        vals = fit[col]
        best = vals.idxmin() if i < 3 else vals.idxmax()
        fig.add_trace(go.Bar(x=fit["Nama Model"], y=vals, marker_color=[C.DEEP if j == best else C.SOFT for j in vals.index],
                             text=[f"{x:,.0f}" + (" ★" if j == best else "") for j, x in zip(vals.index, vals)], textposition="outside",
                             hovertemplate="%{x}: %{y:,.1f}<extra></extra>", showlegend=False), row=1, col=i)
    fig.update_yaxes(rangemode="tozero")
    st.plotly_chart(V.finish(fig, 400, "Perbandingan kecocokan Model 1, 2, dan 3", False), width="stretch")

    c1, c2 = st.columns(2)
    lrt = D.load_table("LRT_M2_vs_M3").iloc[0]
    c1.markdown(H.card("LRT Model 2 vs Model 3",
                       f"<p>{H.sig_badge(lrt['p-value'] < C.ALPHA)}<br>χ² = <b>{lrt['Statistik LRT']:.3f}</b>, df = <b>{int(lrt['df'])}</b>, "
                       f"p = <b>{lrt['p-value']:.2e}</b><br>Keputusan ekspor: <b>{lrt['Keputusan']}</b></p>", "Uji bersarang"), unsafe_allow_html=True)
    c2.markdown(H.card("LRT Model 1 vs Model 2", "<p>Informasi tidak tersedia pada hasil ekspor. Model 1 dan 2 dibandingkan melalui log-likelihood, AIC, dan BIC.</p>", "Tidak tersedia"), unsafe_allow_html=True)

    H.section("Joint Wald test (Model 2)", "Uji signifikansi seluruh kategori dalam satu blok variabel.", "🧷")
    w = D.load_table("Joint_Wald_M2").copy()
    w["Wald χ² / df"] = w["Wald Chi-square"] / w["df"]
    a, b = st.columns([3, 2])
    fig2 = go.Figure(go.Bar(y=w["Blok Variabel"], x=w["Wald χ² / df"], orientation="h", marker_color=C.PRIMARY,
                            customdata=np.c_[w["Wald Chi-square"], w["df"], w["p-value"].map(H.fmt_p)],
                            hovertemplate="<b>%{y}</b><br>Wald χ² = %{customdata[0]:,.1f} (df %{customdata[1]})<br>p-value: %{customdata[2]}<extra></extra>"))
    fig2.update_yaxes(autorange="reversed")
    fig2.update_xaxes(title="Wald χ² ÷ df (agar blok berdf berbeda dapat dibandingkan)", type="log")
    a.plotly_chart(V.finish(fig2, 340, "Kekuatan bukti per blok variabel", False), width="stretch")
    w_show = w.assign(**{"p-value": w["p-value"].map(H.fmt_p)})
    w_show["Keputusan"] = np.where(w["p-value"] < C.ALPHA, "✔ Signifikan", "✖ Tidak signifikan")
    b.dataframe(w_show, hide_index=True, width="stretch")
    H.download_df(w, "joint_wald_model2.csv", key="dl_wald")
    for nm, cap in (("15_perbandingan_model.png", "Grafik perbandingan model (notebook)"), ("17_joint_wald_test.png", "Grafik joint Wald (notebook)")):
        p = D.figure_path(nm)
        if p:
            with st.expander(cap):
                st.image(p, width="stretch")


def render():
    H.page_header("📈", "Ordinal Logistic Regression",
                  "Regresi logistik ordinal (cumulative logit) untuk rating 1–5 pada tiga spesifikasi model. Seluruh angka berasal dari hasil notebook — tanpa fitting ulang.")
    H.inferential_notice()
    H.callout("<b>Parameterisasi:</b> koefisien positif / OR &gt; 1 berarti odds berada pada kategori rating <b>lebih tinggi</b> cenderung "
              "<b>lebih besar</b> dibanding kategori referensi (prediktor lain dikendalikan); OR &lt; 1 sebaliknya. "
              "Hasil adalah asosiasi, bukan kausal.")
    tabs = st.tabs(["Model 1", "Model 2 ★ utama", "Model 3", "⚖️ Perbandingan model"])
    with tabs[0]:
        _model_tab(1)
    with tabs[1]:
        _model_tab(2)
    with tabs[2]:
        _model_tab(3)
    with tabs[3]:
        _compare_tab()
    with st.expander("Forest plot dari notebook (gambar asli)"):
        for nm in ("16a_forest_or_attractiontype.png", "16b_forest_or_mode_destination_continent.png", "16c_forest_or_tahun_bulan.png"):
            p = D.figure_path(nm)
            if p:
                st.image(p, width="stretch")
