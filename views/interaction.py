"""PAGE 6 — Interaction Analysis (VisitMode × Destination)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V

PCOLS = [f"P(Rating={r})" for r in C.RATINGS]


def _outcome_options():
    return {**{f"Peluang Rating {r}": f"P(Rating={r})" for r in C.RATINGS[::-1]}, "Peluang Rating 4–5 (P4 + P5)": "P45"}


def render():
    H.page_header("🔀", "Interaction Analysis",
                  "Apakah asosiasi VisitMode dengan rating berbeda menurut Destination? Pengujian interaksi VisitMode × Destination (Model 3 vs Model 2) dan probabilitas prediksi.")
    H.inferential_notice()

    lrt = D.load_table("LRT_M2_vs_M3").iloc[0]
    wald = D.load_table("Interaction_Wald").iloc[0]
    fit = D.load_table("Model_Fit").set_index("Nama Model")

    H.section("Hasil pengujian interaksi", icon="🧪")
    c1, c2, c3 = st.columns(3)
    c1.markdown(H.card("Likelihood Ratio Test", f"<p>{H.sig_badge(lrt['p-value'] < C.ALPHA)}<br>Model 2 vs Model 3<br>"
                       f"χ² = <b>{lrt['Statistik LRT']:.3f}</b>, df = <b>{int(lrt['df'])}</b><br>p = <b>{lrt['p-value']:.2e}</b><br>"
                       f"LogLik: {lrt['LogLik Model 2']:,.1f} → {lrt['LogLik Model 3']:,.1f}</p>", "Uji utama"), unsafe_allow_html=True)
    c2.markdown(H.card("Wald test (blok interaksi)", f"<p>{H.sig_badge(wald['p-value'] < C.ALPHA)}<br>{wald['Blok Variabel']}<br>"
                       f"χ² = <b>{wald['Wald Chi-square']:.3f}</b>, df = <b>{int(wald['df'])}</b><br>p = <b>{wald['p-value']:.2e}</b><br>"
                       f"{int(wald['Jumlah Parameter'])} parameter interaksi</p>", "Uji pendukung"), unsafe_allow_html=True)
    aic_d = fit.loc["Model 2", "AIC"] - fit.loc["Model 3", "AIC"]
    bic_d = fit.loc["Model 2", "BIC"] - fit.loc["Model 3", "BIC"]
    c3.markdown(H.card("AIC / BIC (M2 − M3)", f"<p>ΔAIC = <b>{aic_d:+.1f}</b> ({'Model 3 lebih baik' if aic_d > 0 else 'Model 2 lebih baik'})<br>"
                       f"ΔBIC = <b>{bic_d:+.1f}</b> ({'Model 3 lebih baik' if bic_d > 0 else 'Model 2 lebih baik'})<br>"
                       "<span style='font-size:12px;color:#77738A'>selisih dihitung dari tabel Model_Fit</span></p>", "Kriteria informasi"), unsafe_allow_html=True)

    sig = lrt["p-value"] < C.ALPHA
    st.markdown("")
    with st.expander("💬 Interpretasi: apakah interaksi meningkatkan model?", expanded=True):
        st.markdown(
            f"- **LRT {'signifikan' if sig else 'tidak signifikan'}** (χ² = {lrt['Statistik LRT']:.2f}; df = {int(lrt['df'])}; p = {lrt['p-value']:.2e}): "
            + ("menambahkan interaksi VisitMode × Destination **meningkatkan kecocokan model secara signifikan** dibanding Model 2. "
               "Terdapat bukti bahwa asosiasi VisitMode dengan rating **berbeda menurut Destination**.\n" if sig else
               "belum ada bukti bahwa interaksi meningkatkan kecocokan model.\n")
            + f"- Uji Wald blok interaksi memberi kesimpulan yang sejalan (p = {wald['p-value']:.2e}).\n"
            f"- Kriteria informasi tidak seragam: AIC {'memilih Model 3' if aic_d > 0 else 'memilih Model 2'}, BIC {'memilih Model 3' if bic_d > 0 else 'memilih Model 2'} — "
            "BIC lebih menghukum jumlah parameter. Signifikansi statistik tidak otomatis berarti perbedaan besar secara substantif; lihat probabilitas prediksi di bawah.\n"
            "- Semua hasil berupa asosiasi (bukan kausal).")

    H.section("Probabilitas prediksi (Model 3)", "Rata-rata prediksi terstandarisasi: seluruh baris diprediksi dengan mengganti kombinasi VisitMode/Destination, kovariat lain tetap pada nilai observasi.", "🎲")
    pp = D.load_table("Pred_Prob_ModeDest").copy()
    pp["P45"] = pp["P(Rating=4)"] + pp["P(Rating=5)"]
    f1, f2, f3 = st.columns([2, 2, 2])
    modes = f1.multiselect("VisitMode", sorted(pp["VisitMode"].unique()), default=sorted(pp["VisitMode"].unique()), key="ia_mode")
    dests = f2.multiselect("Destination", sorted(pp["Destination"].unique()), default=sorted(pp["Destination"].unique()), key="ia_dest")
    opts = _outcome_options()
    outcome_lbl = f3.selectbox("Probabilitas yang ditampilkan", list(opts), key="ia_out")
    col = opts[outcome_lbl]
    v = pp[pp["VisitMode"].isin(modes) & pp["Destination"].isin(dests)]
    if v.empty:
        st.info("Pilih minimal satu VisitMode dan satu Destination.")
    else:
        small = v[v["Jumlah Aktual"] <= C.SMALL_CELL_THRESHOLD]
        if len(small):
            names = ", ".join(f"{r['VisitMode']} × {r['Destination']} (n={int(r['Jumlah Aktual'])})" for _, r in small.iterrows())
            H.callout(f"⚠️ Sel dengan jumlah transaksi aktual kecil (n ≤ {C.SMALL_CELL_THRESHOLD}; ambang notebook: n &lt; {C.SMALL_CELL_THRESHOLD}): "
                      f"{names}. Interpretasikan dengan hati-hati.", "warn")
        tabs = st.tabs(["📊 Grouped bar", "📈 Profil interaksi", "🔥 Heatmap", "🧱 Komposisi rating", "📋 Tabel"])
        hover = (f"<b>%{{customdata[0]}} × %{{customdata[1]}}</b><br>{outcome_lbl}: %{{y:.1%}}"
                 "<br>Transaksi aktual: %{customdata[2]:,}<extra></extra>")
        with tabs[0]:
            fig = go.Figure()
            for m in modes:
                s = v[v["VisitMode"] == m].sort_values("Destination")
                fig.add_bar(x=s["Destination"], y=s[col], name=m, marker_color=C.MODE_COLORS.get(m),
                            customdata=np.c_[s["VisitMode"], s["Destination"], s["Jumlah Aktual"]], hovertemplate=hover)
            fig.update_layout(barmode="group")
            fig.update_yaxes(tickformat=".0%", title=outcome_lbl)
            st.plotly_chart(V.finish(fig, 430, f"{outcome_lbl} menurut Destination dan VisitMode"), width="stretch")
        with tabs[1]:
            fig = go.Figure()
            for m in modes:
                s = v[v["VisitMode"] == m].sort_values("Destination")
                fig.add_trace(go.Scatter(x=s["Destination"], y=s[col], mode="lines+markers", name=m,
                                         line=dict(color=C.MODE_COLORS.get(m), width=3), marker=dict(size=10),
                                         customdata=np.c_[s["VisitMode"], s["Destination"], s["Jumlah Aktual"]], hovertemplate=hover))
            fig.update_yaxes(tickformat=".0%", title=outcome_lbl)
            st.plotly_chart(V.finish(fig, 430, "Profil interaksi: garis tidak sejajar = asosiasi VisitMode berbeda antar destinasi"), width="stretch")
            st.caption("Garis yang kira-kira sejajar menunjukkan pola VisitMode yang sama di semua destinasi; garis yang menyilang/berbeda kemiringan menunjukkan interaksi.")
        with tabs[2]:
            z = v.pivot(index="VisitMode", columns="Destination", values=col)
            n = v.pivot(index="VisitMode", columns="Destination", values="Jumlah Aktual")
            st.plotly_chart(V.heatmap(z * 100, None, f"{outcome_lbl} (%)", "%", fmt=".1f", custom=n), width="stretch")
        with tabs[3]:
            lab = (v["VisitMode"] + " × " + v["Destination"]).tolist()
            fig = go.Figure()
            for r in C.RATINGS:
                fig.add_bar(y=lab, x=v[f"P(Rating={r})"] * 100, orientation="h", name=f"Rating {r}",
                            marker=dict(color=C.RATING_COLORS[r], line=dict(color="#fff", width=1)),
                            text=[f"{x:.0f}%" if x >= 5 else "" for x in v[f"P(Rating={r})"] * 100],
                            textfont=dict(color=V._text_color(C.RATING_COLORS[r])),
                            hovertemplate="<b>%{y}</b><br>" + f"Rating {r}" + ": %{x:.1f}%<extra></extra>")
            fig.update_layout(barmode="stack")
            fig.update_xaxes(title="Probabilitas prediksi (%)", range=[0, 100])
            fig.update_yaxes(autorange="reversed")
            st.plotly_chart(V.finish(fig, max(360, 32 * len(v) + 120), "Komposisi probabilitas prediksi rating 1–5"), width="stretch")
        with tabs[4]:
            show = v.drop(columns="P45").rename(columns={"Jumlah Aktual": "Transaksi aktual"})
            st.dataframe(show, hide_index=True, width="stretch", column_config={c: st.column_config.NumberColumn(format="%.4f") for c in PCOLS})
            H.download_df(pp.drop(columns="P45"), "probabilitas_prediksi_visitmode_destination.csv", key="dl_pp")
            st.caption("P(Rating 4–5) pada grafik = P(Rating=4) + P(Rating=5), dijumlahkan dari tabel ekspor.")

    H.section("Koefisien interaksi (Model 3)", "Delapan parameter VisitMode × Destination; dibaca bersama LRT dan probabilitas prediksi.", "🧬")
    coef = D.load_coefficients(3)
    inter = coef[coef["Jenis"] == "Interaksi"].reset_index(drop=True)
    a, b = st.columns([3, 2])
    a.plotly_chart(V.forest_or(inter, "Odds ratio interaksi (Model 3)", height=420), width="stretch")
    show = pd.DataFrame({"Interaksi": inter["Kategori"], "Koefisien": inter["Koefisien"], "SE": inter["Std. Error"],
                         "z (Wald)": inter["z (Wald)"], "p-value": inter["p-value"].map(H.fmt_p), "OR": inter["OR"],
                         "Keputusan": np.where(inter["Signifikan"], "✔ Signifikan", "✖ Tidak signifikan")})
    b.dataframe(show, hide_index=True, width="stretch", height=380, column_config={
        c: st.column_config.NumberColumn(format="%.3f") for c in ("Koefisien", "SE", "z (Wald)", "OR")})
    st.caption("Kategori referensi: VisitMode = Couples, Destination = Bali. Koefisien interaksi = selisih asosiasi VisitMode pada destinasi tsb dibanding Bali.")

    with st.expander("Pembanding: probabilitas prediksi per VisitMode (Model 2)"):
        pm = D.load_table("Pred_Prob_Mode")
        fig = go.Figure()
        for r in C.RATINGS:
            fig.add_bar(y=pm["VisitMode"], x=pm[f"P(Rating={r})"] * 100, orientation="h", name=f"Rating {r}",
                        marker=dict(color=C.RATING_COLORS[r], line=dict(color="#fff", width=1)),
                        hovertemplate="<b>%{y}</b><br>" + f"Rating {r}" + ": %{x:.1f}%<extra></extra>")
        fig.update_layout(barmode="stack")
        fig.update_xaxes(title="Probabilitas prediksi (%)", range=[0, 100])
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(V.finish(fig, 360, "Model 2 — probabilitas prediksi terstandarisasi menurut VisitMode"), width="stretch")
    with st.expander("Grafik asli dari notebook"):
        for nm in ("18_likelihood_ratio_test.png", "19_forest_or_interaksi.png", "22a_interaksi_peluang_rating5.png", "22b_komposisi_prediksi_per_destinasi.png"):
            p = D.figure_path(nm)
            if p:
                st.image(p, width="stretch")
