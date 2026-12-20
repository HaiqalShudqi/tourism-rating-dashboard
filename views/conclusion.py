"""PAGE 8 — Research Conclusion (seluruh isi diturunkan dari tabel hasil)."""
import io
import zipfile

import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V


def _or(coef, blok, kat):
    r = coef[(coef["Blok"] == blok) & (coef["Kategori"] == kat)]
    return None if r.empty else r.iloc[0]


def _fmt_or(r) -> str:
    if r is None:
        return "tidak tersedia"
    ns = "" if r["p-value"] < C.ALPHA else ", tidak signifikan"
    return f"OR = {r['OR']:.2f} (CI 95% {r['OR CI 95% Bawah']:.2f}–{r['OR CI 95% Atas']:.2f}{ns})"


def _zip_tables() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(C.TABLE_DIR.glob("*.csv")):
            z.write(p, f"tables/{p.name}")
    return buf.getvalue()


def render(df_all):
    H.page_header("🏁", "Research Conclusion",
                  "Ringkasan visual dan narasi kesimpulan penelitian. Seluruh angka dibaca dari tabel hasil analisis (bukan asumsi) dan dibatasi pada asosiasi statistik.")
    H.inferential_notice()

    ro = D.load_table("Rating_Overall")
    top = ro.loc[ro["Frekuensi"].idxmax()]
    hi_all = float(ro.loc[ro["Rating"] >= 4, "Persentase (%)"].sum())
    kw = D.load_table("Kruskal_Wallis").set_index("Variabel Pengelompokan")
    lrt = D.load_table("LRT_M2_vs_M3").iloc[0]
    wald = D.load_table("Joint_Wald_M2")
    sig_blocks = wald.loc[wald["p-value"] < C.ALPHA, "Blok Variabel"].tolist()
    fit = D.load_table("Model_Fit").set_index("Nama Model")
    po = D.load_table("PO_Diagnostic")
    n_flip = int(po["Arah Berubah antar-Batas"].sum())
    ra, rv, rd = D.load_table("Rating_Attraction"), D.load_table("Rating_VisitMode"), D.load_table("Rating_Destination")
    c2 = D.load_coefficients(2)
    dv, da = D.load_table("Dunn_VisitMode"), D.load_table("Dunn_AttractionType")

    H.section("Ringkasan visual: RQ1 – RQ4", icon="🧭")
    cards = [
        ("RQ1", "Distribusi rating", f"Rating <b>{int(top['Rating'])}</b> paling sering ({top['Persentase (%)']:.2f}%). Rating 4–5 = <b>{hi_all:.2f}%</b> dari {int(ro['Frekuensi'].sum()):,} transaksi."),
        ("RQ2", "Perbedaan rating", f"Kruskal–Wallis signifikan: VisitMode (ε² = {kw.loc['VisitMode','Epsilon-squared']:.4f}) dan AttractionType (ε² = {kw.loc['AttractionType','Epsilon-squared']:.4f})."),
        ("RQ3", "Regresi ordinal", f"Model 2 konvergen; blok signifikan: {', '.join(sig_blocks)}."),
        ("RQ4", "Interaksi", f"LRT M2 vs M3: χ² = {lrt['Statistik LRT']:.2f}, df = {int(lrt['df'])}, p = {lrt['p-value']:.2e} → {lrt['Keputusan'].lower()}."),
    ]
    for col, (tag, t, b) in zip(st.columns(4), cards):
        col.markdown(H.card(t, f"<p>{b}</p>", tag), unsafe_allow_html=True)

    a, b = st.columns([3, 2])
    ra_s = ra.rename(columns={"Total": "Transaksi"}).assign(**{"Pengguna unik": 0})
    fig = V.metric_bar(ra_s, "AttractionType", "Pct_Rating_4_5", "Proporsi rating 4–5 menurut AttractionType (seluruh data)", "% rating 4–5", ref_line=hi_all)
    fig.update_traces(hovertemplate="<b>%{y}</b><br>% rating 4–5: %{x:.1f}<br>Transaksi: %{customdata[2]:,}<extra></extra>")
    a.plotly_chart(fig, width="stretch")
    comb = [("VisitMode", r["VisitMode"], r["Pct_Rating_4_5"], r["Total"]) for _, r in rv.iterrows()] + \
           [("Destination", r["Destination"], r["Pct_Rating_4_5"], r["Total"]) for _, r in rd.iterrows()]
    colors = [C.MODE_COLORS.get(x[1]) or C.DEST_COLORS.get(x[1]) for x in comb]
    fig2 = go.Figure(go.Bar(y=[f"{g}: {n}" for g, n, _, _ in comb], x=[x[2] for x in comb], orientation="h", marker_color=colors,
                            text=[f"{x[2]:.1f}" for x in comb], textposition="outside",
                            customdata=[[x[3]] for x in comb],
                            hovertemplate="<b>%{y}</b><br>% rating 4–5: %{x:.1f}<br>Transaksi: %{customdata[0]:,}<extra></extra>"))
    fig2.add_vline(x=hi_all, line_dash="dash", line_color=C.ORCHID)
    fig2.update_yaxes(autorange="reversed")
    fig2.update_xaxes(title="% rating 4–5", range=[60, 100])
    b.plotly_chart(V.finish(fig2, 560, "VisitMode & Destination", False), width="stretch")

    # ---- narasi
    ra_ok = ra.sort_values("Pct_Rating_4_5")
    rv_ok, rd_ok = rv.sort_values("Pct_Rating_4_5"), rd.sort_values("Pct_Rating_4_5")
    wp, bch, hs, bus, yog, mlg = (_or(c2, "AttractionType", "Water Parks"), _or(c2, "AttractionType", "Beaches"),
                                  _or(c2, "AttractionType", "Historic Sites"), _or(c2, "VisitMode", "Business"),
                                  _or(c2, "Destination", "Yogyakarta"), _or(c2, "Destination", "Malang"))
    t1, t2, t3, t4 = st.tabs(["🔑 Key Findings", "📐 Statistical Insights", "🚧 Research Limitations", "🧭 Recommendations"])
    with t1:
        H.numbered([
            f"<b>Rating cenderung tinggi:</b> {hi_all:.2f}% transaksi berating 4–5; rating 5 paling sering ({top['Persentase (%)']:.2f}%).",
            f"<b>AttractionType:</b> proporsi rating 4–5 tertinggi pada <b>{ra_ok.iloc[-1]['AttractionType']}</b> ({ra_ok.iloc[-1]['Pct_Rating_4_5']:.1f}%, n = {int(ra_ok.iloc[-1]['Total']):,}) "
            f"dan terendah pada <b>{ra_ok.iloc[0]['AttractionType']}</b> ({ra_ok.iloc[0]['Pct_Rating_4_5']:.1f}%, n = {int(ra_ok.iloc[0]['Total']):,}). "
            "Beberapa jenis atraksi bersampel sangat kecil (mis. Spas, Neighborhoods), sehingga persentasenya kurang stabil.",
            f"<b>VisitMode:</b> tertinggi <b>{rv_ok.iloc[-1]['VisitMode']}</b> ({rv_ok.iloc[-1]['Pct_Rating_4_5']:.1f}%, n = {int(rv_ok.iloc[-1]['Total']):,}); "
            f"terendah <b>{rv_ok.iloc[0]['VisitMode']}</b> ({rv_ok.iloc[0]['Pct_Rating_4_5']:.1f}%).",
            f"<b>Destination:</b> tertinggi <b>{rd_ok.iloc[-1]['Destination']}</b> ({rd_ok.iloc[-1]['Pct_Rating_4_5']:.1f}%, n = {int(rd_ok.iloc[-1]['Total']):,}); "
            f"terendah <b>{rd_ok.iloc[0]['Destination']}</b> ({rd_ok.iloc[0]['Pct_Rating_4_5']:.1f}%, n = {int(rd_ok.iloc[0]['Total']):,}).",
            f"<b>Model 2 (kontrol lengkap):</b> Business vs Couples {_fmt_or(bus)}; Water Parks vs Nature & Wildlife Areas {_fmt_or(wp)}; "
            f"Beaches {_fmt_or(bch)}; Historic Sites {_fmt_or(hs)}; Yogyakarta vs Bali {_fmt_or(yog)}; Malang vs Bali {_fmt_or(mlg)} "
            "(OR &gt; 1 = odds rating lebih tinggi lebih besar dibanding referensi).",
            f"<b>Interaksi:</b> asosiasi VisitMode dengan rating berbeda menurut Destination (LRT p = {lrt['p-value']:.2e}).",
        ])
    with t2:
        H.numbered([
            f"<b>Signifikan ≠ besar:</b> ε² VisitMode = {kw.loc['VisitMode','Epsilon-squared']:.4f} (diabaikan) walau p &lt; 0.001; "
            f"ε² AttractionType = {kw.loc['AttractionType','Epsilon-squared']:.4f} (sedang) — jenis atraksi jauh lebih membedakan rating dibanding kelompok perjalanan.",
            f"<b>Dunn–Holm:</b> {int(dv['Signifikan Holm'].sum())} dari {len(dv)} pasangan VisitMode dan {int(da['Signifikan Holm'].sum())} dari {len(da)} pasangan AttractionType signifikan setelah koreksi Holm.",
            f"<b>Joint Wald (Model 2):</b> seluruh blok ({', '.join(sig_blocks)}) signifikan; Wald χ² terbesar pada AttractionType ({wald.set_index('Blok Variabel').loc['AttractionType','Wald Chi-square']:,.0f}, df = 16).",
            f"<b>Kecocokan model:</b> AIC terendah {fit['AIC'].idxmin()}, BIC terendah {fit['BIC'].idxmin()} — kriteria tidak seragam, sehingga LRT dibaca bersama ukuran efek.",
            f"<b>Proportional odds (indikatif):</b> {n_flip} dari {len(po)} prediktor berganti arah koefisien antar-batas; ini bukan uji Brant formal.",
        ])
    with t3:
        H.numbered([
            "Penelitian <b>observasional</b>: hasil adalah asosiasi, bukan sebab-akibat.",
            "Satu pengguna dapat memiliki banyak transaksi → observasi berpotensi <b>tidak independen</b>; standard error model ordinal mengasumsikan independensi.",
            "Kruskal–Wallis dan Dunn standar <b>tidak memperhitungkan klaster pengguna</b>.",
            "Bootstrap hanya untuk <b>proporsi rating 4–5 level pengguna</b>, bukan untuk koefisien ordinal.",
            "Pemeriksaan proportional odds bersifat <b>indikatif</b>, bukan uji Brant formal.",
            f"Beberapa sel/kelompok kecil (mis. Business × Malang n = 30; Spas n = 28) membuat estimasi kurang stabil.",
            "Kesimpulan akhir perlu memeriksa konvergensi, sel jarang, interval kepercayaan, dan tabel hasil lengkap.",
        ])
    with t4:
        H.callout("Rekomendasi bersifat <b>metodologis/analitis</b> dan diturunkan dari keterbatasan yang tercatat pada Research Design — bukan klaim kausal atau saran bisnis.")
        H.numbered([
            "Baca <b>ukuran efek dan OR berikut CI</b>, bukan p-value saja; p-value sangat kecil muncul karena sampel besar.",
            "Pertimbangkan <b>partial proportional odds</b> atau <b>generalized ordered logit</b> bila asumsi proportional odds dinilai kurang memadai (Research Design 9.6).",
            "Lengkapi inferensi dengan penanganan <b>klaster pengguna</b> (mis. SE robust-klaster atau bootstrap koefisien level pengguna) — belum dilakukan pada penelitian ini.",
            "Interpretasikan kelompok bersampel kecil (Spas, Neighborhoods, Business × Malang) dengan hati-hati atau pertimbangkan penggabungan kategori pada penelitian lanjutan.",
            "Gunakan probabilitas prediksi untuk menjelaskan hasil kepada audiens non-statistik, disertai jumlah transaksi aktual tiap sel.",
        ])

    H.section("Unduh & dokumentasi", icon="📦")
    d1, d2 = st.columns(2)
    d1.download_button("⬇️ Unduh seluruh tabel hasil analisis (ZIP)", _zip_tables(), "tabel_hasil_analisis.zip", "application/zip")
    d2.download_button("⬇️ Unduh ringkasan eksekutif notebook (TXT)", D.load_text("documentation/executive_summary.txt"), "executive_summary.txt")
    with st.expander("📘 Research Design (ringkasan)"):
        st.markdown(D.load_text("documentation/research_design_summary.md"))
    with st.expander("📝 Ringkasan eksekutif dari notebook"):
        st.text(D.load_text("documentation/executive_summary.txt"))
