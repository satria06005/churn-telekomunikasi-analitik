# Prediksi dan Segmentasi Churn Pelanggan Telekomunikasi

Proyek Data Analitik, Kelompok 04, Kelas IF-7-A, Program Studi Teknik Informatika, FST Universitas Muhammadiyah Bandung (Gasal 2026/2027).

Studi kasus churn pelanggan menggunakan **Iranian Churn Dataset** (UCI Machine Learning Repository, doi: [10.24432/C5JW3Z](https://doi.org/10.24432/C5JW3Z), lisensi CC BY 4.0).

## Isi repositori

| Berkas | Keterangan |
|---|---|
| `Customer Churn.csv` | Data mentah (3.150 baris, 14 kolom) dari UCI |
| `EDA_Awal_Churn_Telekomunikasi.ipynb` | Tahap UTS: pembersihan data dan EDA awal |
| `Modeling_Churn_Telekomunikasi.ipynb` | Tahap UAS: pipeline, Random Forest vs Logistic Regression, uji sensitivitas, SHAP, dan K-Means |
| `outputs/` | Tabel hasil, grafik, dan model tersimpan (`.joblib`) |
| `paper/Paper_Churn_Telekomunikasi.docx` | Naskah paper |
| `Laporan_Akhir_Capstone_Churn_Telekomunikasi.pdf` | Laporan akhir capstone project (end-to-end) |
| `Proposal_Churn_Telekomunikasi.pdf` | Proposal proyek (tahap UTS) |
| `requirements.txt` | Daftar pustaka Python |

## Cara menjalankan ulang

1. Pasang pustaka: `pip install -r requirements.txt`
2. Letakkan `Customer Churn.csv` di folder yang sama dengan notebook.
3. Jalankan `EDA_Awal_Churn_Telekomunikasi.ipynb`, lalu `Modeling_Churn_Telekomunikasi.ipynb` dari atas ke bawah.

Seed acak dikunci pada `random_state=42`, sehingga hasil dapat direproduksi.

## Ringkasan hasil

| Model | F1 churn (uji) | ROC-AUC (uji) |
|---|---|---|
| Random Forest | 0,863 | 0,981 |
| Logistic Regression | 0,638 | 0,925 |

K-Means dengan k = 4 membentuk empat segmen. Dua segmen memiliki churn sekitar 43% sampai 52%, dan dua segmen lainnya sekitar 3%.

## Catatan

- Data berasal dari satu operator dan satu periode 12 bulan, sehingga hasil tidak dapat digeneralisasi ke operator lain.
- Dataset tidak memiliki ID pelanggan. Penghapusan 300 baris duplikat bergantung pada asumsi bahwa baris identik adalah salinan.
