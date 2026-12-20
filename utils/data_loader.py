"""Pemuatan data & tabel hasil analisis (cache). Tidak ada fitting ulang model."""
from __future__ import annotations

import json
import re

import pandas as pd
import streamlit as st

from . import config as C


@st.cache_data(show_spinner="Memuat dataset…")
def load_dataset() -> pd.DataFrame:
    df = pd.read_csv(C.DATASET_FILE, encoding="utf-8-sig")
    for col in ["VisitMode", "AttractionType", "Destination", "Continent", "Attraction"]:
        df[col] = df[col].astype("category")
    return df


@st.cache_data(show_spinner=False)
def load_table(name: str) -> pd.DataFrame:
    """Baca tabel hasil analisis dari folder tables/ (tanpa .csv)."""
    path = C.TABLE_DIR / f"{name}.csv"
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def load_metadata() -> dict:
    with open(C.METADATA_FILE, encoding="utf-8-sig") as f:
        return json.load(f)


@st.cache_data(show_spinner=False)
def load_text(rel_path: str) -> str:
    p = C.ROOT / rel_path
    return p.read_text(encoding="utf-8") if p.exists() else "Informasi tidak tersedia."


def figure_path(filename: str):
    p = C.FIG_DIR / filename
    return str(p) if p.exists() else None


# ------------------------------------------------------------------
# Koefisien model: pembersihan nama prediktor (patsy → label ramah baca)
# ------------------------------------------------------------------
_TERM = re.compile(r"C\((\w+), Treatment\(reference='([^']*)'\)\)\[T\.([^\]]*)\]")
_THRESH = re.compile(r"^\d+/\d+$")


def parse_predictor(raw: str) -> dict:
    """Ubah nama patsy menjadi blok variabel, kategori, dan referensi."""
    if _THRESH.match(str(raw)):
        return {"Jenis": "Threshold", "Blok": "Threshold", "Kategori": f"Batas {raw}", "Referensi": "—"}
    terms = _TERM.findall(str(raw))
    if not terms:
        return {"Jenis": "Lainnya", "Blok": str(raw), "Kategori": str(raw), "Referensi": "—"}
    blok = " × ".join(t[0] for t in terms)
    kat = " × ".join(t[2] for t in terms)
    ref = "; ".join(f"{t[0]}={t[1]}" for t in terms)
    return {"Jenis": "Interaksi" if len(terms) > 1 else "Prediktor",
            "Blok": blok, "Kategori": kat, "Referensi": ref}


@st.cache_data(show_spinner=False)
def load_coefficients(model_no: int) -> pd.DataFrame:
    """Tabel koefisien yang sudah diberi label; kolom z = koef / SE (Wald)."""
    d = load_table(f"Coef_Model_{model_no}")
    if d.empty:
        return d
    parsed = pd.DataFrame([parse_predictor(x) for x in d["Prediktor"]])
    out = pd.concat([parsed, d.drop(columns=["Model"])], axis=1)
    out["z (Wald)"] = out["Koefisien"] / out["Std. Error"]
    out["Signifikan"] = out["p-value"] < C.ALPHA
    return out


# ------------------------------------------------------------------
# Filter global (hanya untuk analisis deskriptif)
# ------------------------------------------------------------------
def apply_filters(df: pd.DataFrame, f: dict) -> pd.DataFrame:
    m = (
        df["Destination"].isin(f["dest"])
        & df["VisitMode"].isin(f["mode"])
        & df["AttractionType"].isin(f["atype"])
        & df["VisitYear"].between(f["year"][0], f["year"][1])
        & df["VisitMonth"].isin(f["month"])
    )
    return df.loc[m]
