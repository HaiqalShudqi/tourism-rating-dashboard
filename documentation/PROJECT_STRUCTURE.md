# Dokumentasi Struktur Proyek

Lihat `README.md` di root untuk cara menjalankan dan daftar halaman.

**Alur data:** `data/dataset_analysis.csv` → `utils/data_loader.py` (cache) → filter global (`app.py`) → halaman deskriptif (`views/overview.py`, `dataset.py`, `eda.py`).
`tables/*.csv` → `utils/data_loader.py` → halaman inferensial (`views/testing.py`, `regression.py`, `interaction.py`, `diagnostics.py`, `conclusion.py`) tanpa perhitungan ulang model.

**Menambah halaman:** buat modul baru di `views/` dengan fungsi `render(...)`, tambahkan entri di `utils/config.PAGES`, dan rute di `app.py`.
