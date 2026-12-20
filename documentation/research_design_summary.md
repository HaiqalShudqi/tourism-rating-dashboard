# Research Design — Final Project Analisis Data Statistik

## Judul
Pemodelan Rating Wisatawan Berdasarkan Karakteristik Perjalanan dan Atraksi Wisata Menggunakan Regresi Logistik Ordinal.

## Desain penelitian
Penelitian kuantitatif observasional menggunakan data historis transaksi/ulasan wisata TripAdvisor. Unit analisis adalah satu baris transaksi/ulasan. Satu pengguna dapat memiliki lebih dari satu transaksi.

## Variabel
- Respons: Rating, ordinal 1–5.
- Prediktor utama: VisitMode dan AttractionType.
- Prediktor tambahan: Destination (Bali, Malang, Yogyakarta, sesuai hasil pemetaan yang telah diverifikasi).
- Variabel kontrol: Continent, VisitYear, VisitMonth.
- UserId: pengenal/klaster pengguna, bukan prediktor substantif.
- TransactionId: pengenal transaksi, bukan prediktor substantif.

## Research Questions
- RQ1: Bagaimana karakteristik distribusi rating wisatawan berdasarkan kelompok perjalanan, jenis atraksi, dan destinasi wisata?
- RQ2: Apakah terdapat perbedaan distribusi rating berdasarkan kelompok perjalanan dan jenis atraksi wisata?
- RQ3: Faktor-faktor apa saja yang berasosiasi dengan kemungkinan wisatawan memberikan rating yang lebih tinggi berdasarkan model Regresi Logistik Ordinal?
- RQ4: Apakah hubungan antara kelompok perjalanan dan rating wisatawan berbeda berdasarkan destinasi wisata?

## Metode analisis
1. Audit struktur tabel, key, missing values, duplikasi, kategori, dan relasi tabel.
2. Statistik deskriptif dan visualisasi distribusi rating.
3. Kruskal–Wallis untuk VisitMode dan AttractionType.
4. Dunn post-hoc dengan koreksi Holm apabila uji omnibus mendukung analisis lanjut.
5. Cumulative logit ordinal logistic regression dengan tiga model:
   - Model 1: VisitMode + AttractionType.
   - Model 2: VisitMode + AttractionType + Destination + Continent + VisitYear + VisitMonth.
   - Model 3: Model 2 + interaksi VisitMode × Destination.
6. Odds ratio, confidence interval 95%, p-value, joint Wald test, predicted probabilities.
7. Pemeriksaan proportional odds dan diagnostik model.
8. Likelihood Ratio Test untuk membandingkan Model 2 dan Model 3 jika syarat perbandingan terpenuhi.
9. User-level bootstrap sebagai pemeriksaan robustness untuk proporsi rating 4–5.

## Prinsip interpretasi
- Gunakan tingkat signifikansi 5%.
- Jangan menyimpulkan sebab-akibat.
- Bedakan jumlah transaksi dan jumlah pengguna unik.
- Jangan menghapus transaksi berulang hanya karena UserId sama.
- Jangan mengarang nilai statistik atau kesimpulan.
- Jika output tidak tersedia atau tidak dapat diuji, tampilkan keterangan bahwa hasil belum tersedia/tidak dapat diuji.
- Jelaskan bahwa Kruskal–Wallis/Dunn standar tidak secara otomatis memperhitungkan ketergantungan transaksi dalam pengguna yang sama.
- Bootstrap yang tersedia adalah bootstrap proporsi rating 4–5 berbasis pengguna, bukan bootstrap koefisien ordinal.
- Diagnostik proportional odds notebook merupakan pemeriksaan indikatif koefisien lintas batas kumulatif, bukan uji Brant formal.
