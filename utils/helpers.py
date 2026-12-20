"""Komponen UI & fungsi bantu (KPI, badge, format angka, unduhan, ringkasan data)."""
from __future__ import annotations

import html
import textwrap

import numpy as np
import pandas as pd
import streamlit as st

from . import config as C


# ---------------- format angka ----------------
def fmt_int(x) -> str:
    return "tidak tersedia" if x is None or pd.isna(x) else f"{int(round(x)):,}"


def fmt_num(x, d: int = 3) -> str:
    return "tidak tersedia" if x is None or pd.isna(x) else f"{x:,.{d}f}"


def fmt_pct(x, d: int = 1) -> str:
    return "tidak tersedia" if x is None or pd.isna(x) else f"{x:.{d}f}%"


def fmt_p(p) -> str:
    """p-value ringkas. p=0 pada ekspor dibaca sebagai '< 0.001'."""
    if p is None or pd.isna(p):
        return "tidak tersedia"
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def fmt_p_exact(p) -> str:
    if p is None or pd.isna(p):
        return "tidak tersedia"
    return "0 (dilaporkan 0.0)" if p == 0 else f"{p:.3e}"


# ---------------- HTML helper ----------------
def _h(s: str) -> str:
    return textwrap.dedent(s).strip().replace("\n", " ")


def page_header(icon: str, title: str, subtitle: str) -> None:
    st.markdown(
        _h(f"""<div class="page-head"><div class="ico">{icon}</div><h1>{html.escape(title)}</h1></div>
        <p class="page-sub">{subtitle}</p>"""),
        unsafe_allow_html=True,
    )


def section(title: str, subtitle: str = "", icon: str = "") -> None:
    st.markdown(f'<div class="sec-title">{icon} {title}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="sec-sub">{subtitle}</p>', unsafe_allow_html=True)


def kpi_card(icon: str, label: str, value: str, sub: str = "", accent: bool = False) -> str:
    cls = "kpi accent" if accent else "kpi"
    return _h(f"""<div class="{cls}"><div class="ic">{icon}</div><div>
        <div class="lb">{html.escape(label)}</div><div class="vl">{value}</div>
        <div class="sb">{sub}</div></div></div>""")


def kpi_row(items: list[tuple]) -> None:
    cols = st.columns(len(items))
    for col, it in zip(cols, items):
        col.markdown(kpi_card(*it), unsafe_allow_html=True)


def badge(text: str, kind: str = "ok") -> str:
    icon = {"ok": "✔", "no": "✖", "warn": "⚠"}[kind]
    return f'<span class="badge {kind}">{icon} {html.escape(text)}</span>'


def sig_badge(sig: bool) -> str:
    return badge("Signifikan", "ok") if sig else badge("Tidak signifikan", "no")


def callout(text: str, kind: str = "") -> None:
    st.markdown(f'<div class="callout {kind}">{text}</div>', unsafe_allow_html=True)


def card(title: str, body: str, tag: str = "") -> str:
    t = f'<div class="tag">{tag}</div>' if tag else ""
    return f'<div class="card">{t}<h4>{title}</h4>{body}</div>'


def chips(items: list[str]) -> str:
    return "".join(f'<span class="chip">{html.escape(str(i))}</span>' for i in items)


def numbered(items: list[str]) -> None:
    for i, t in enumerate(items, 1):
        st.markdown(f'<div class="finding"><div class="n">{i}</div><div class="tx">{t}</div></div>',
                    unsafe_allow_html=True)


def inferential_notice() -> None:
    callout("🔒 <b>Hasil inferensial bersifat tetap.</b> Halaman ini membaca hasil yang diekspor dari notebook "
            "(tanpa estimasi ulang model). Filter global di sidebar <b>tidak</b> memengaruhi angka di sini.")


# ---------------- unduhan ----------------
def download_df(df: pd.DataFrame, filename: str, label: str = "⬇️ Unduh CSV", key: str | None = None) -> None:
    st.download_button(label, df.to_csv(index=False).encode("utf-8-sig"), file_name=filename,
                       mime="text/csv", key=key or f"dl_{filename}")


# ---------------- ringkasan deskriptif ----------------
def rating_summary(df: pd.DataFrame, by: str | list[str]) -> pd.DataFrame:
    """Ringkasan rating per kelompok: transaksi, pengguna unik, % tiap rating, % 4–5, rata-rata."""
    by = [by] if isinstance(by, str) else by
    g = df.groupby(by, observed=True)
    out = g.agg(Transaksi=("Rating", "size"), Pengguna_unik=("UserId", "nunique"),
                Rata_rata=("Rating", "mean"), Median=("Rating", "median")).reset_index()
    cnt = (df.groupby(by + ["Rating"], observed=True).size().unstack(fill_value=0)
           .reindex(columns=C.RATINGS, fill_value=0))
    cnt.columns = [f"n{r}" for r in C.RATINGS]
    out = out.merge(cnt.reset_index(), on=by)
    for r in C.RATINGS:
        out[f"pct{r}"] = out[f"n{r}"] / out["Transaksi"] * 100
    out["Pct_4_5"] = (out["n4"] + out["n5"]) / out["Transaksi"] * 100
    return out.rename(columns={"Pengguna_unik": "Pengguna unik", "Rata_rata": "Rata-rata"})


def active_filter_chips(f: dict, df_all: pd.DataFrame) -> str:
    parts = []
    for key, label, col in (("dest", "Destinasi", "Destination"), ("mode", "VisitMode", "VisitMode"),
                            ("atype", "AttractionType", "AttractionType")):
        total = df_all[col].nunique()
        if len(f[key]) != total:
            parts.append(f"{label}: {len(f[key])}/{total}")
    if tuple(f["year"]) != (int(df_all.VisitYear.min()), int(df_all.VisitYear.max())):
        parts.append(f"Tahun: {f['year'][0]}–{f['year'][1]}")
    if len(f["month"]) != 12:
        parts.append(f"Bulan: {len(f['month'])}/12")
    return chips(parts) if parts else '<span class="chip">Tanpa filter (seluruh data)</span>'
