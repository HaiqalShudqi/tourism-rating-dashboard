"""PAGE 7 — Diagnostics & Robustness."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils import config as C
from utils import data_loader as D
from utils import helpers as H
from utils import visualizations as V


def _po_label(raw: str) -> str:
    d = D.parse_predictor(raw)
    return f"{d['Blok']}: {d['Kategori']}"


def render():
    H.page_header("🩺", "Diagnostics & Robustness",
                  "Pemeriksaan kelayakan model dan kekokohan hasil: proportional odds (indikatif), sel jarang, kecocokan model, bootstrap level pengguna, dan kualitas data.")
    H.inferential_notice()
    tabs = st.tabs(["⚖️ Proportional odds", "🧩 Sel jarang", "📉 Model fit", "🔁 Bootstrap pengguna", "🧾 Kualitas data"])

    # ------------------------------------------------ Proportional odds
    with tabs[0]:
        po = D.load_table("PO_Diagnostic").copy()
        po["Prediktor (label)"] = po["Prediktor"].map(_po_label)
        n_flip, n_all = int(po["Arah Berubah antar-Batas"].sum()), len(po)
        H.callout("<b>Tujuan:</b> asumsi proportional odds menyatakan efek tiap prediktor sama pada keempat batas kumulatif (Rating &gt;1, &gt;2, &gt;3, &gt;4). "
                  "Notebook mengestimasi empat regresi logistik biner terpisah dan membandingkan koefisiennya antar-batas.<br>"
                  "<b>⚠️ Ini pemeriksaan indikatif — bukan uji Brant formal</b> dan tidak menghasilkan keputusan lulus/gagal.", "warn")
        H.kpi_row([
            ("🧮", "Prediktor diperiksa", str(n_all), "koefisien Model 2 (tanpa threshold)", False),
            ("🔄", "Arah koefisien berubah", f"{n_flip} / {n_all}", f"{n_flip / n_all * 100:.0f}% prediktor", True),
            ("📏", "SD antar-batas terbesar", f"{po['SD Koefisien antar-Batas'].max():.3f}", po.loc[po['SD Koefisien antar-Batas'].idxmax(), 'Prediktor (label)'], False),
        ])
        st.write("")
        c1, c2, c3 = st.columns([2, 2, 1.4])
        blok = c1.multiselect("Blok variabel", sorted(set(po["Prediktor"].map(lambda r: D.parse_predictor(r)["Blok"]))), key="po_blk", placeholder="Semua blok")
        only_flip = c2.checkbox("Hanya prediktor dengan arah berubah", key="po_flip")
        topn = c3.slider("Tampilkan N teratas (SD)", 5, n_all, min(20, n_all), key="po_top")
        v = po.copy()
        v["Blok"] = v["Prediktor"].map(lambda r: D.parse_predictor(r)["Blok"])
        if blok:
            v = v[v["Blok"].isin(blok)]
        if only_flip:
            v = v[v["Arah Berubah antar-Batas"]]
        v = v.sort_values("SD Koefisien antar-Batas", ascending=False).head(topn)
        if v.empty:
            st.info("Tidak ada prediktor yang cocok.")
        else:
            vv = v.iloc[::-1]
            fig = go.Figure()
            for _, r in vv.iterrows():
                flip = bool(r["Arah Berubah antar-Batas"])
                fig.add_trace(go.Scatter(
                    x=[r["Koefisien Minimum"], r["Koefisien Maksimum"]], y=[r["Prediktor (label)"]] * 2, mode="lines+markers",
                    line=dict(color=C.ORCHID if flip else C.PRIMARY, width=3, dash="dot" if flip else "solid"),
                    marker=dict(size=9, symbol="diamond" if flip else "circle", color=C.ORCHID if flip else C.PRIMARY),
                    showlegend=False, customdata=[[r["SD Koefisien antar-Batas"], r["Jumlah Arah Positif"], r["Jumlah Arah Negatif"]]] * 2,
                    hovertemplate="<b>%{y}</b><br>Koef: %{x:.3f}<br>SD antar-batas: %{customdata[0]:.3f}"
                                  "<br>Arah +/−: %{customdata[1]} / %{customdata[2]}<extra></extra>"))
            fig.add_vline(x=0, line_dash="dash", line_color=C.MUTED)
            for nm, col, sym in (("Arah konsisten", C.PRIMARY, "circle"), ("Arah berubah antar-batas", C.ORCHID, "diamond")):
                fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=nm, marker=dict(color=col, symbol=sym, size=10)))
            fig.update_xaxes(title="Rentang koefisien pada empat batas kumulatif (min – maks)")
            fig.update_yaxes(automargin=True)
            st.plotly_chart(V.finish(fig, max(380, 26 * len(vv) + 130), "Rentang koefisien antar-batas (garis putus-putus/berlian = arah berubah)"), width="stretch")
        with st.expander("Tabel diagnostik lengkap"):
            show = po.drop(columns=["Prediktor"]).rename(columns={"Prediktor (label)": "Prediktor"})
            show["Arah berubah"] = np.where(show["Arah Berubah antar-Batas"], "✔ Ya", "✖ Tidak")
            st.dataframe(show.drop(columns="Arah Berubah antar-Batas")[["Prediktor", "Koefisien Minimum", "Koefisien Maksimum", "SD Koefisien antar-Batas",
                                                                     "Jumlah Arah Positif", "Jumlah Arah Negatif", "Arah berubah"]],
                         hide_index=True, width="stretch")
            H.download_df(po.drop(columns="Prediktor (label)"), "po_diagnostic.csv", key="dl_po")
        with st.expander("💬 Cara membaca hasil", expanded=True):
            st.markdown(
                f"- **{n_flip} dari {n_all}** prediktor menunjukkan koefisien yang berganti arah antar-batas kumulatif — sinyal untuk meninjau asumsi proportional odds.\n"
                "- Arah yang konsisten **tidak membuktikan** proportional odds terpenuhi; arah yang berubah bukan keputusan formal gagal.\n"
                "- Sesuai Research Design, bila asumsi dianggap kurang memadai, pertimbangkan *partial proportional odds* atau *generalized ordered logit* (tidak dijalankan pada penelitian ini).")
        for nm in ("20a_po_heatmap_koefisien.png", "20b_po_profil_visitmode_destination.png"):
            p = D.figure_path(nm)
            if p:
                with st.expander(f"Grafik notebook: {nm}"):
                    st.image(p, width="stretch")

    # ------------------------------------------------ Sel jarang
    with tabs[1]:
        sc = D.load_table("Sparse_Cells")
        H.callout(f"<b>Tujuan:</b> Model 3 memuat interaksi VisitMode × Destination; sel dengan sedikit transaksi dapat membuat koefisien dan SE tidak stabil. "
                  f"Ambang sel jarang pada notebook: n &lt; {C.SMALL_CELL_THRESHOLD}.")
        z = sc.pivot(index="VisitMode", columns="Destination", values="Jumlah Transaksi")
        text = z.map(lambda x: f"{x:,}{' ⚠' if x <= C.SMALL_CELL_THRESHOLD else ''}")
        a, b = st.columns([3, 2])
        fig = V.heatmap(np.log10(z), text, "Jumlah transaksi per sel (warna = skala log)", "log10(n)", fmt=".1f", custom=z, height=380)
        a.plotly_chart(fig, width="stretch")
        sc2 = sc.copy()
        sc2["Catatan"] = np.where(sc2["Jumlah Transaksi"] <= C.SMALL_CELL_THRESHOLD, "⚠ tepat di/di bawah ambang", "—")
        b.dataframe(sc2.sort_values("Jumlah Transaksi"), hide_index=True, width="stretch", height=380)
        n_sparse = int((sc["Jumlah Transaksi"] < C.SMALL_CELL_THRESHOLD).sum())
        st.markdown(f"**Hasil:** {n_sparse} dari {len(sc)} sel berada di bawah ambang (n < {C.SMALL_CELL_THRESHOLD}). "
                    f"Sel terkecil: **{sc.loc[sc['Jumlah Transaksi'].idxmin(), 'VisitMode']} × {sc.loc[sc['Jumlah Transaksi'].idxmin(), 'Destination']}** "
                    f"(n = {int(sc['Jumlah Transaksi'].min())}) — tepat pada batas, sehingga estimasi untuk sel ini sebaiknya dibaca hati-hati.")
        H.download_df(sc, "sparse_cells.csv", key="dl_sc")

    # ------------------------------------------------ Model fit
    with tabs[2]:
        fit = D.load_table("Model_Fit")
        H.callout("<b>Tujuan:</b> memastikan optimisasi konvergen dan membandingkan kecocokan model. <b>Cara membaca:</b> konvergen belum berarti seluruh asumsi terpenuhi; "
                  "AIC/BIC lebih kecil lebih baik pada data yang sama.")
        st.dataframe(fit, hide_index=True, width="stretch")
        H.kpi_row([("✅", "Model konvergen", f"{int(fit['Konvergen'].sum())} / {len(fit)}", "tanpa peringatan optimisasi" if (fit["Peringatan"] == "-").all() else "ada peringatan — lihat tabel", True),
                   ("🅰️", "AIC terendah", fit.loc[fit["AIC"].idxmin(), "Nama Model"], "", False),
                   ("🅱️", "BIC terendah", fit.loc[fit["BIC"].idxmin(), "Nama Model"], "", False)])
        st.caption("Perbandingan lebih rinci (ΔAIC, ΔBIC, LRT, joint Wald) ada pada halaman Ordinal Regression → Perbandingan model.")
        H.download_df(fit, "model_fit.csv", key="dl_fit")

    # ------------------------------------------------ Bootstrap
    with tabs[3]:
        bt = D.load_table("Bootstrap")
        H.callout("<b>Tujuan:</b> robustness terhadap ketergantungan transaksi dalam pengguna yang sama. Pengguna diambil ulang (resampling) beserta seluruh transaksinya, "
                  "lalu interval kepercayaan 95% dibentuk untuk <b>proporsi rating 4–5</b> per kelompok.<br>"
                  "<b>⚠️ Ini bukan bootstrap koefisien regresi ordinal</b> — SE model ordinal tetap mengasumsikan transaksi independen.", "warn")
        var = st.radio("Variabel pengelompokan", sorted(bt["Variabel"].unique()), horizontal=True, key="bt_var")
        s = bt[bt["Variabel"] == var].rename(columns={"Kelompok": "Kelompok"})
        ro = D.load_table("Rating_Overall")
        overall = float(ro.loc[ro["Rating"] >= 4, "Persentase (%)"].sum())
        st.plotly_chart(V.forest_prop(s, f"Proporsi rating 4–5 dengan CI bootstrap 95% — {var}", overall), width="stretch")
        small = s[s["Jumlah Transaksi"] < 100]
        st.caption("Berlian magenta = kelompok < 100 transaksi (interval lebar/tidak stabil). Garis putus-putus = proporsi 4–5 seluruh data (dari tabel Rating_Overall).")
        if len(small):
            names = ", ".join(f"{r['Kelompok']} (n={int(r['Jumlah Transaksi'])})" for _, r in small.iterrows())
            H.callout(f"Interval lebar pada kelompok kecil: {names}.", "warn")
        st.dataframe(s.assign(**{"CI 95%": s.apply(lambda r: f"{r['Batas Bawah 95% (%)']:.2f} – {r['Batas Atas 95% (%)']:.2f}", axis=1)})
                     [["Kelompok", "Jumlah Transaksi", "Proporsi Rating 4–5 (%)", "CI 95%", "Bootstrap Berhasil"]],
                     hide_index=True, width="stretch", column_config={"Proporsi Rating 4–5 (%)": st.column_config.NumberColumn(format="%.2f")})
        H.download_df(bt, "bootstrap_proporsi_rating_4_5.csv", key="dl_bt")
        with st.expander("💬 Cara membaca"):
            st.markdown("- Interval **pendek** → estimasi stabil (kelompok besar); **panjang** → ketidakpastian besar (kelompok kecil).\n"
                        "- Interval dua kelompok yang tidak saling tumpang tindih mengindikasikan perbedaan proporsi yang cukup jelas pada tingkat pengguna; tumpang tindih tidak otomatis berarti sama.\n"
                        "- Hasil mendukung pembacaan deskriptif; bukan pengganti inferensi model.")

    # ------------------------------------------------ Kualitas data
    with tabs[4]:
        st.markdown("Pemeriksaan kualitas data dari tahap audit notebook.")
        t = st.tabs(["Validasi", "Audit struktur", "Primary key", "Foreign key", "Missing values"])
        for tt, nm in zip(t, ["Validation", "Audit_Struktur", "Primary_Key", "Foreign_Key", "Missing_Values"]):
            with tt:
                d = D.load_table(nm)
                st.dataframe(d, hide_index=True, width="stretch")
                H.download_df(d, f"{nm.lower()}.csv", key=f"dl_q_{nm}")
        st.caption("Missing value hanya tercatat pada tabel sumber User.CityId (4) dan City.CityName (1); tidak ada missing pada variabel analisis.")
