# Prediksi dan Segmentasi Churn Pelanggan Telekomunikasi

**Studi Kasus / Domain:** Telecom Customer Churn Prediction dan Customer Segmentation

**Mata Kuliah:** Data Analytics

**Program Studi / Institusi:** Teknik Informatika, Fakultas Sains dan Teknologi, Universitas Muhammadiyah Bandung

## Anggota Kelompok

Kelompok 04, Kelas IF-7-A. Peran disusun berdasarkan rencana kerja pada proposal.

| NIM | Nama Lengkap | Peran / Tanggung Jawab Utama | Email |
|---|---|---|---|
| 230102028 | Azka Nail AA | Data Engineer, pembersihan data dan EDA awal | azksnail30@gmail.com |
| 230102045 | Faridz Yogaswara Pratama | Lead ML, pelatihan Random Forest dan Logistic Regression dengan validasi silang | faridzzyp@gmail.com |
| 230102122 | Satria Fajar Nuralim | Evaluasi model, uji sensitivitas, penulisan dan pengumpulan paper | satrianuralim17@gmail.com |
| 230102043 | Fahmy Muhammad Nurfadilah | Interpretasi SHAP, segmentasi K-Means, integrasi naskah | fahmimuhammadnurfadilah@gmail.com |

## Ringkasan Eksekutif

Churn pelanggan, yaitu berhentinya pelanggan dari sebuah layanan, merugikan operator telekomunikasi karena mendapatkan pelanggan baru umumnya jauh lebih mahal daripada mempertahankan pelanggan lama. Proyek ini bertujuan membantu tim retensi menentukan pelanggan yang perlu didahulukan dan strategi yang sesuai untuk tiap kelompok. Penelitian ini menggunakan Iranian Churn Dataset dari UCI Machine Learning Repository, yang berisi 3.150 pelanggan selama 12 bulan. Setelah 300 baris duplikat dihapus, tersisa 2.850 pelanggan, dengan 446 di antaranya churn (15,65%).

Metode yang digunakan meliputi pembersihan data, EDA, praproses dalam Scikit-Learn Pipeline, dan pelatihan Random Forest dan Logistic Regression dengan validasi silang berstrata. Interpretasi fitur dilakukan dengan koefisien Logistic Regression dan SHAP, lalu pelanggan disegmentasi dengan K-Means. Random Forest memperoleh F1-score kelas churn 0,863 dan ROC-AUC 0,981 pada data uji, lebih tinggi dibanding Logistic Regression (0,638 dan 0,925). Segmentasi K-Means tanpa fitur `Status` dan `Customer Value` menghasilkan tiga klaster (k = 3). Klaster pemakaian rendah memiliki churn 37,9% dan memuat 42,8% dari seluruh pelanggan churn, sedangkan klaster pemakaian tinggi berkontrak memiliki churn 2,6%.

## Struktur Repositori

```
├── data/
│   ├── raw/                      # Dataset mentah original
│   │   └── Customer Churn.csv
│   └── processed/                # Dataset bersih hasil wrangling (dibuat oleh notebook 01)
│       └── churn_clean.csv
├── docs/
│   ├── Proposal_UTS.pdf          # Laporan proposal proyek (Evaluasi UTS)
│   ├── Paper_Final_UAS.pdf       # Naskah paper ilmiah final (format IMRaD)
│   ├── Proof_Submission.pdf      # Bukti pengiriman paper (belum tersedia, diunggah setelah submission)
│   └── figures/                  # Gambar yang dipakai di README dan naskah
├── notebooks/
│   ├── 01_preliminary_eda.ipynb          # Analisis eksploratif awal dan data cleaning
│   ├── 02_advanced_eda_visual.ipynb      # Visualisasi data multivariat (Seaborn/Matplotlib)
│   └── 03_machine_learning_pipeline.ipynb # Modeling, Pipeline Scikit-Learn, dan tuning
├── .gitignore                    # Berkas yang dikecualikan dari Git
├── LICENSE                       # Lisensi MIT
├── README.md                     # Dokumentasi utama repositori
└── requirements.txt              # Daftar dependency package Python
```

## Informasi Dataset

- **Sumber Data:** Iranian Churn Dataset, UCI Machine Learning Repository, [doi:10.24432/C5JW3Z](https://doi.org/10.24432/C5JW3Z), lisensi CC BY 4.0
- **Ukuran Data:** 2.850 baris × 13 kolom setelah pembersihan (berkas mentah 3.150 baris × 14 kolom)
- **Variabel Target:** `Churn` (Klasifikasi biner, 1 = churn, 0 = tidak churn)
- **Tipe Variabel:**
  - Numerik: `Call Failure`, `Subscription Length`, `Charge Amount`, `Seconds of Use`, `Frequency of use`, `Frequency of SMS`, `Distinct Called Numbers`, `Customer Value`
  - Kategorikal: `Complains`, `Status`, `Tariff Plan`, `Age Group`

Kolom `Age` dibuang karena setiap `Age Group` hanya memiliki satu nilai `Age`. Catatan lain tentang data tercantum di notebook 01.

## Panduan Memulai & Reproduksibilitas (Getting Started)

Ikuti langkah berikut untuk menjalankan kode pada lingkungan lokal Anda.

**1. Klon Repositori**

```bash
git clone https://github.com/satria06005/churn-telekomunikasi-analitik.git
cd churn-telekomunikasi-analitik
```

**2. Buat Virtual Environment & Install Dependency**

```bash
# Membuat environment baru (opsional)
python -m venv venv
source venv/bin/activate        # Untuk Mac/Linux
# venv\Scripts\activate         # Untuk Windows

# Menginstal library pendukung
pip install -r requirements.txt
```

**3. Jalankan Jupyter Notebook**

```bash
jupyter notebook notebooks/
```

Jalankan notebook secara berurutan dari atas ke bawah: `01` lalu `02` lalu `03`. Notebook 01 membuat `data/processed/churn_clean.csv` yang dipakai notebook 02. Notebook 03 menulis hasil ke folder `outputs/`. Folder ini tidak disertakan di repositori (tercantum di `.gitignore`) dan dibuat otomatis saat notebook dijalankan. Seed acak dikunci pada `random_state=42`.

## Temuan Utama & Visualisasi (Key Insights)

![Churn rate menurut segmen K-Means](docs/figures/churn_per_segmen.png)

- **Wawasan 1: Keluhan dan status tidak aktif adalah sinyal terkuat.** Pelanggan yang pernah mengeluh memiliki churn rate 82,6%, dibanding 9,8% pada pelanggan yang tidak pernah mengeluh. Pelanggan berstatus tidak aktif memiliki churn rate 47,5%, dibanding 5,6% pada pelanggan aktif.
- **Wawasan 2: Klaster pemakaian rendah menjadi prioritas retensi.** Klaster pemakaian rendah (n = 504, 17,7% pelanggan) memiliki churn 37,9% dan memuat 42,8% pelanggan churn. Klaster ini cocok untuk program intervensi dini atau reaktivasi setelah status layanannya diverifikasi.
- **Catatan sensitivitas.** Sub-klaster pemakaian nol (k = 4, churn 52,5%) dan segmentasi yang memasukkan `Status` (churn 52,2% dan 43,2%) dilaporkan sebagai sensitivitas. Angka ini tidak dijadikan temuan utama karena `Status` kemungkinan merupakan bagian dari proses churn.

## Performa Pemodelan Machine Learning

Evaluasi dilakukan pada data uji (570 pelanggan). Metrik utama adalah F1-score kelas churn.

| Model / Algoritma | Accuracy | Precision | Recall | F1-Score | Status / Catatan |
|---|---|---|---|---|---|
| Baseline (selalu tidak churn) | 0.844 | 0.000 | 0.000 | 0.000 | Model dasar, akurasi tinggi tetapi tidak mengenali churn |
| Logistic Regression | 0.851 | 0.514 | 0.843 | 0.638 | Model pembanding, ROC-AUC 0,925 |
| **Random Forest (Tuned)** | **0.956** | **0.840** | **0.888** | **0.863** | **Model terbaik (selected), ROC-AUC 0,981** |

Random Forest dituning dengan validasi silang 5-lipatan berstrata (`n_estimators=200`, `max_depth=None`, `min_samples_leaf=1`). Uji sensitivitas tanpa variabel `Status` dan `Customer Value` tidak mengubah F1-score Random Forest (0,863).

## Luaran Lain (Deliverables & Paper Submission)

- **Naskah Paper Final (PDF):** [docs/Paper_Final_UAS.pdf](docs/Paper_Final_UAS.pdf)
- **Bukti Pengiriman Paper (Proof of Submission):** belum tersedia, akan diunggah sebagai `docs/Proof_Submission.pdf` setelah naskah dikirim
- **Jurnal / Konferensi Sasaran:** JUISI

## Lisensi

Proyek ini dilisensikan di bawah MIT License. Lihat berkas [LICENSE](LICENSE) untuk rincian lebih lanjut. Dataset asal tetap mengikuti lisensi CC BY 4.0 dari UCI.
