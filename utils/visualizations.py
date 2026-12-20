"""Fungsi pembuat grafik Plotly (konsisten dengan palet ungu notebook)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from . import config as C

PURPLE_SCALE = [[0, "#F6F0FC"], [0.25, "#D9C7F0"], [0.5, "#A27AD6"], [0.75, "#6B3FA0"], [1, "#2B1B45"]]
DIVERGING = [[0, "#B3347F"], [0.25, "#E39BC8"], [0.5, "#FAF7FD"], [0.75, "#B491E0"], [1, "#4A2480"]]


def finish(fig: go.Figure, height: int = 420, title: str | None = None, legend: bool = True) -> go.Figure:
    fig.update_layout(height=height, showlegend=legend,
                      margin=dict(l=10, r=20, t=96 if legend else 56, b=36))
    fig.update_xaxes(automargin=True)
    fig.update_yaxes(automargin=True)
    if title:
        fig.update_layout(title=title)
    return fig


def _text_color(hexcolor: str) -> str:
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.55 else C.INK


# ---------------------------------------------------------------
def rating_distribution(df: pd.DataFrame, kind: str = "Bar", title: str = "Distribusi rating") -> go.Figure:
    n = df["Rating"].value_counts().reindex(C.RATINGS, fill_value=0)
    pct = n / max(n.sum(), 1) * 100
    labels = [f"Rating {r}" for r in C.RATINGS]
    colors = [C.RATING_COLORS[r] for r in C.RATINGS]
    custom = np.c_[n.values, pct.values]
    ht = "<b>%{label}</b><br>Transaksi: %{customdata[0]:,}<br>Persentase: %{customdata[1]:.2f}%<extra></extra>"
    if kind == "Donut":
        fig = go.Figure(go.Pie(labels=labels, values=n.values, hole=0.58, customdata=custom,
                               marker=dict(colors=colors, line=dict(color="#fff", width=2)),
                               textinfo="label+percent", sort=False, hovertemplate=ht,
                               textfont=dict(color=[_text_color(c) for c in colors])))
        return finish(fig, 380, title, legend=False)
    fig = go.Figure(go.Bar(x=labels, y=n.values, customdata=custom, marker_color=colors,
                           marker_line=dict(color=C.DEEP, width=1),
                           text=[f"{p:.1f}%" for p in pct.values], textposition="outside",
                           hovertemplate="<b>%{x}</b><br>Transaksi: %{customdata[0]:,}<br>Persentase: %{customdata[1]:.2f}%<extra></extra>"))
    fig.update_yaxes(title="Jumlah transaksi", range=[0, n.max() * 1.15 if n.max() else 1])
    return finish(fig, 380, title, legend=False)


def rating_stack(summary: pd.DataFrame, cat: str, title: str, order: list | None = None,
                 height: int | None = None) -> go.Figure:
    """100% stacked horizontal bar untuk rating 1–5."""
    s = summary.set_index(cat)
    order = order or s.sort_values("Pct_4_5").index.tolist()
    s = s.loc[order]
    has_users = "Pengguna unik" in s.columns
    fig = go.Figure()
    for r in C.RATINGS:
        fig.add_bar(
            y=s.index.astype(str), x=s[f"pct{r}"], orientation="h", name=f"Rating {r}",
            marker=dict(color=C.RATING_COLORS[r], line=dict(color="#fff", width=1)),
            text=[f"{v:.0f}%" if v >= 5 else "" for v in s[f"pct{r}"]],
            textfont=dict(color=_text_color(C.RATING_COLORS[r])),
            customdata=np.c_[s[f"n{r}"], s["Transaksi"], s["Pengguna unik"] if has_users else s["Transaksi"]],
            hovertemplate=f"<b>%{{y}}</b><br>Rating {r}: %{{x:.1f}}% (%{{customdata[0]:,}} transaksi)"
                          "<br>Total transaksi: %{customdata[1]:,}"
                          + ("<br>Pengguna unik: %{customdata[2]:,}" if has_users else "") + "<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title="Persentase dalam kelompok (%)", range=[0, 100])
    h = height or max(300, 38 * len(s) + 120)
    return finish(fig, h, title)


def metric_bar(summary: pd.DataFrame, cat: str, metric: str, title: str, ytitle: str,
               color_map: dict | None = None, ref_line: float | None = None, horizontal: bool = True,
               fmt: str = ".1f", sort: bool = True) -> go.Figure:
    s = summary.sort_values(metric) if sort else summary
    colors = [color_map.get(str(v), C.PRIMARY) for v in s[cat]] if color_map else C.PRIMARY
    hover = ("<b>%{customdata[0]}</b><br>" + ytitle + ": %{customdata[1]:" + fmt + "}"
             "<br>Transaksi: %{customdata[2]:,}<br>Pengguna unik: %{customdata[3]:,}<extra></extra>")
    cd = np.c_[s[cat].astype(str), s[metric], s["Transaksi"], s["Pengguna unik"]]
    if horizontal:
        fig = go.Figure(go.Bar(y=s[cat].astype(str), x=s[metric], orientation="h", marker_color=colors, showlegend=False,
                               customdata=cd, hovertemplate=hover,
                               text=[f"{v:{fmt}}" for v in s[metric]], textposition="outside"))
        fig.update_xaxes(title=ytitle, range=[0, max(float(s[metric].max()) * 1.16, 1)])
        if ref_line is not None:
            fig.add_vline(x=ref_line, line_dash="dash", line_color=C.ORCHID)
            fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=C.ORCHID, dash="dash"),
                                     name=f"Seluruh data: {ref_line:.1f}"))
            return finish(fig, max(320, 34 * len(s) + 110), title, legend=True)
    else:
        fig = go.Figure(go.Bar(x=s[cat].astype(str), y=s[metric], marker_color=colors, customdata=cd,
                               hovertemplate=hover, text=[f"{v:{fmt}}" for v in s[metric]],
                               textposition="outside"))
        fig.update_yaxes(title=ytitle)
    h = max(320, 34 * len(s) + 110) if horizontal else 400
    return finish(fig, h, title, legend=False)


def heatmap(z: pd.DataFrame, text: pd.DataFrame | None, title: str, zlabel: str,
            colorscale=PURPLE_SCALE, fmt: str = ".1f", custom: pd.DataFrame | None = None,
            height: int = 380, zmid: float | None = None, show_text: bool = True) -> go.Figure:
    if not show_text:
        txt = np.full(z.shape, "", dtype=object)
    else:
        txt = text.values if text is not None else np.vectorize(lambda v: "" if pd.isna(v) else f"{v:{fmt}}")(z.values)
    fig = go.Figure(go.Heatmap(
        z=z.values, x=z.columns.astype(str), y=z.index.astype(str), text=txt, texttemplate="%{text}",
        colorscale=colorscale, zmid=zmid, colorbar=dict(title=zlabel, thickness=14),
        customdata=custom.values if custom is not None else None,
        hovertemplate="<b>%{y} × %{x}</b><br>" + zlabel + ": %{z:" + fmt + "}"
                      + ("<br>n transaksi: %{customdata:,}" if custom is not None else "") + "<extra></extra>",
        xgap=3, ygap=3))
    fig.update_yaxes(autorange="reversed")
    return finish(fig, height, title, legend=False)


def forest_or(df: pd.DataFrame, title: str, height: int | None = None) -> go.Figure:
    """Forest plot OR (skala log). Penanda & garis berbeda untuk signifikan/tidak (bukan hanya warna)."""
    d = df.copy().reset_index(drop=True)
    d["label"] = d["Blok"] + ": " + d["Kategori"]
    fig = go.Figure()
    groups = [
        ("Signifikan, OR > 1 (odds rating lebih tinggi ↑)", (d.Signifikan) & (d.OR > 1), C.DEEP, "circle"),
        ("Signifikan, OR < 1 (odds rating lebih tinggi ↓)", (d.Signifikan) & (d.OR < 1), C.ORCHID, "diamond"),
        ("Tidak signifikan (CI memuat 1)", ~d.Signifikan, "#9A95AD", "circle-open"),
    ]
    for name, mask, color, sym in groups:
        s = d[mask]
        if s.empty:
            continue
        fig.add_trace(go.Scatter(
            x=s["OR"], y=s["label"], mode="markers", name=name,
            marker=dict(color=color, size=9, symbol=sym, line=dict(width=1.6, color=color)),
            error_x=dict(type="data", symmetric=False, array=s["OR CI 95% Atas"] - s["OR"],
                         arrayminus=s["OR"] - s["OR CI 95% Bawah"], color=color, thickness=1.6, width=3),
            customdata=np.c_[s["OR CI 95% Bawah"], s["OR CI 95% Atas"], s["p-value"].map(lambda p: "< 0.001" if p < 0.001 else f"{p:.3f}"),
                             s["Referensi"]],
            hovertemplate="<b>%{y}</b><br>OR = %{x:.3f}<br>CI 95%: %{customdata[0]:.3f} – %{customdata[1]:.3f}"
                          "<br>p-value: %{customdata[2]}<br>Referensi: %{customdata[3]}<extra></extra>"))
    fig.add_vline(x=1, line_dash="dash", line_color=C.MUTED)
    fig.update_xaxes(type="log", title="Odds ratio (skala log) — 1 = tidak ada asosiasi")
    fig.update_yaxes(autorange="reversed", automargin=True)
    return finish(fig, height or max(380, 24 * len(d) + 130), title)


def forest_prop(df: pd.DataFrame, title: str, overall: float | None = None) -> go.Figure:
    d = df.sort_values("Proporsi Rating 4–5 (%)").reset_index(drop=True)
    p, lo, hi = d["Proporsi Rating 4–5 (%)"], d["Batas Bawah 95% (%)"], d["Batas Atas 95% (%)"]
    small = d["Jumlah Transaksi"] < 100
    fig = go.Figure(go.Scatter(
        x=p, y=d["Kelompok"], mode="markers", showlegend=False,
        marker=dict(color=[C.ORCHID if s else C.DEEP for s in small], size=9,
                    symbol=["diamond" if s else "circle" for s in small]),
        error_x=dict(type="data", symmetric=False, array=hi - p, arrayminus=p - lo, color=C.SOFT, thickness=2.2, width=4),
        customdata=np.c_[lo, hi, d["Jumlah Transaksi"], d["Bootstrap Berhasil"]],
        hovertemplate="<b>%{y}</b><br>Proporsi rating 4–5: %{x:.2f}%<br>CI bootstrap 95%: %{customdata[0]:.2f} – %{customdata[1]:.2f}%"
                      "<br>Transaksi: %{customdata[2]:,}<br>Replikasi berhasil: %{customdata[3]}<extra></extra>"))
    if overall is not None:
        fig.add_vline(x=overall, line_dash="dash", line_color=C.MUTED)
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=C.MUTED, dash="dash"),
                                 name=f"Seluruh data: {overall:.1f}%"))
    fig.update_xaxes(title="Proporsi rating 4–5 (%)", range=[max(0, lo.min() - 3), min(101, hi.max() + 3)])
    fig.update_yaxes(automargin=True)
    return finish(fig, max(320, 32 * len(d) + 120), title, legend=overall is not None)
