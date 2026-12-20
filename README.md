# 🟣 Dashboard Final Project — Rating Wisatawan (Regresi Logistik Ordinal)

Dashboard interaktif **Streamlit + Plotly** untuk Final Project *Analisis Data Statistik*:
**Pemodelan Rating Wisatawan Berdasarkan Karakteristik Perjalanan dan Atraksi Wisata Menggunakan Regresi Logistik Ordinal**.

Dashboard membaca **hasil analisis yang sudah diekspor notebook** (tabel CSV + grafik PNG + dataset final).
Model **tidak diestimasi ulang** dan tidak ada angka inferensial yang dibuat di aplikasi.

## Menjalankan

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka http://localhost:8501. Tidak diperlukan koneksi internet kecuali untuk font Google (jika offline, font sistem dipakai).

## Halaman

| # | Halaman | Isi utama |
|---|---------|-----------|
| 1 | Overview | Judul, tujuan (RQ1–RQ4), KPI dinamis, distribusi rating, alur penelitian, temuan utama |
| 2 | Dataset Exploration | Pencarian, pagination, missing values, jumlah kategori, statistik deskriptif, unduh CSV terfilter |
| 3 | EDA | 7 tab interaktif (rating, VisitMode, AttractionType, Destination, waktu, heatmap, lanjutan) |
| 4 | Statistical Testing | Kruskal–Wallis, Dunn–Holm (heatmap + tabel filter), H0/H1 & interpretasi |
| 5 | Ordinal Regression | Model 1/2/3 (forest plot OR, tabel koefisien, interpretasi), perbandingan model, joint Wald |
| 6 | Interaction Analysis | LRT M2 vs M3, Wald interaksi, probabilitas prediksi (grouped bar, profil, heatmap, komposisi) |
| 7 | Diagnostics & Robustness | Proportional odds (indikatif), sel jarang, model fit, bootstrap pengguna, kualitas data |
| 8 | Research Conclusion | Key Findings, Statistical Insights, Limitations, Recommendations, unduh tabel |

## Perilaku filter (penting secara metodologis)

Filter global di sidebar (Destination, VisitMode, AttractionType, tahun, bulan; tombol **Reset filter**) hanya memengaruhi analisis
**deskriptif** yang aman dihitung ulang: Overview (KPI & grafik), Dataset Exploration, dan EDA. Halaman 4–8 menampilkan hasil
inferensial **tetap** dari notebook.

## Struktur proyek

```
streamlit-dashboard/
├── app.py                  # entry point: sidebar, navigasi, filter global, routing
├── requirements.txt
├── README.md
├── .streamlit/config.toml  # tema dasar
├── data/dataset_analysis.csv         # 52.930 baris × 15 kolom
├── tables/*.csv                      # 30 tabel hasil analisis (sumber kebenaran inferensial)
├── figures/*.png                     # 33 grafik notebook (ditampilkan pada expander)
├── documentation/                    # research_design_summary.md, dashboard_metadata.json, executive_summary.txt
├── utils/
│   ├── config.py           # path relatif, palet warna, konstanta
│   ├── data_loader.py      # pemuatan ter-cache, parser nama prediktor, filter
│   ├── helpers.py          # KPI card, badge, format angka, ringkasan rating, unduhan
│   ├── theme.py            # CSS Modern Purple + template Plotly
│   └── visualizations.py   # fungsi grafik Plotly
└── views/                  # satu modul per halaman (overview … conclusion)
```

## Catatan statistik (dipatuhi di seluruh aplikasi)

- Rating = variabel **ordinal** 1–5; model = **regresi logistik ordinal (cumulative logit)** dengan asumsi proportional odds.
- OR > 1 → odds berada pada kategori rating **lebih tinggi** lebih besar dibanding kategori referensi (prediktor lain dikendalikan).
  Referensi: VisitMode = Couples, AttractionType = Nature & Wildlife Areas, Destination = Bali, Continent = Asia, VisitYear = 2013, VisitMonth = 1.
- Hasil = **asosiasi**, bukan sebab-akibat.
- Observasi (52.930 transaksi) ≠ pengguna unik (33.530); transaksi berulang tidak dihapus.
- Kruskal–Wallis/Dunn standar tidak memperhitungkan klaster pengguna.
- Diagnostik proportional odds = pemeriksaan **indikatif**, bukan uji Brant formal.
- Bootstrap = proporsi rating 4–5 level pengguna, **bukan** bootstrap koefisien ordinal.
- p-value yang tercatat `0.0` pada ekspor ditampilkan sebagai “< 0.001”; nilai asli tetap ada di tabel unduhan.
- Statistik turunan sederhana yang dihitung dari tabel ekspor dan diberi label di UI: z (Wald) = koefisien/SE, ΔAIC/ΔBIC, P(Rating 4–5) = P4 + P5, Wald χ²/df.

## Memperbarui hasil
Jalankan ulang notebook, ekspor paket handoff, lalu ganti isi `data/`, `tables/`, dan `figures/` dengan nama file yang sama.
