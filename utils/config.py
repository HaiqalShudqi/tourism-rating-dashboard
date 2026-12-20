"""Konfigurasi global: path relatif proyek, palet warna, konstanta."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
TABLE_DIR = ROOT / "tables"
FIG_DIR = ROOT / "figures"
DOC_DIR = ROOT / "documentation"

DATASET_FILE = DATA_DIR / "dataset_analysis.csv"
METADATA_FILE = DOC_DIR / "dashboard_metadata.json"

ALPHA = 0.05
SMALL_CELL_THRESHOLD = 30  # sama dengan ambang pada notebook (n < 30 = sel jarang)

# ---- Palet (sesuai spesifikasi) ----
PRIMARY = "#6C3FC5"
DEEP = "#452080"
SOFT = "#A78BFA"
LAVENDER = "#F3EEFF"
BG = "#F8F7FC"
WHITE = "#FFFFFF"
INK = "#25213B"
MUTED = "#77738A"
# Warna pendukung (proporsional): aksen kontras & status
ORCHID = "#C0449B"   # arah negatif (konsisten dengan notebook)
TEAL = "#0F9D8A"
AMBER = "#D98A04"
GRID = "#E6DDF2"

# Warna rating 1..5 (identik dengan notebook: makin tinggi makin gelap)
RATING_COLORS = {1: "#EADCF8", 2: "#C9A9EA", 3: "#A27AD6", 4: "#7440B0", 5: "#3F1D73"}
# Warna destinasi (identik dengan notebook)
DEST_COLORS = {"Bali": "#4A2480", "Malang": "#A27AD6", "Yogyakarta": "#C0449B"}
MODE_COLORS = {
    "Business": "#452080", "Couples": "#6C3FC5", "Family": "#A78BFA",
    "Friends": "#C0449B", "Solo": "#0F9D8A",
}

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
RATINGS = [1, 2, 3, 4, 5]

PAGES = [
    ("🏠", "Overview"),
    ("🗂️", "Dataset Exploration"),
    ("📊", "EDA"),
    ("🧪", "Statistical Testing"),
    ("📈", "Ordinal Regression"),
    ("🔀", "Interaction Analysis"),
    ("🩺", "Diagnostics & Robustness"),
    ("🏁", "Research Conclusion"),
]
