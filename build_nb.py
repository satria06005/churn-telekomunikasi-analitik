import nbformat as nbf
nb = nbf.v4.new_notebook()
C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Pemodelan dan Segmentasi Churn Pelanggan Telekomunikasi (Tahap UAS)

Notebook ini melanjutkan `EDA_Awal_Churn_Telekomunikasi.ipynb` dan mencakup tahap berikutnya dalam proposal: praproses dalam **Scikit-Learn Pipeline**, pelatihan **Random Forest** dan **Logistic Regression**, evaluasi pada data uji, uji sensitivitas, interpretasi fitur (koefisien dan SHAP), serta segmentasi pelanggan dengan **K-Means**.

**Pertanyaan penelitian**
1. Fitur apa saja yang paling berkaitan dengan churn?
2. Berapa F1-score kelas churn dan ROC-AUC Random Forest pada data uji, dan apakah lebih tinggi dari Logistic Regression?
3. Berapa segmen yang terbentuk dengan K-Means, dan berapa tingkat churn pada tiap segmen?

**Keputusan yang diterapkan dari tahap EDA**
- Kolom `Age` dibuang (setiap `Age Group` hanya memiliki satu nilai `Age`).
- 300 baris duplikat dihapus, sehingga data berisi 2.850 pelanggan.
- Outlier pada variabel pemakaian dipertahankan karena merupakan perilaku pelanggan yang valid.
- Metrik utama adalah F1-score kelas churn dan ROC-AUC, karena data tidak seimbang.

Seluruh langkah dapat dijalankan ulang dengan urutan sel dari atas ke bawah.
""")

md("## 1. Impor pustaka dan konfigurasi")
code("""
import warnings, json
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import shap

from sklearn.model_selection import train_test_split, StratifiedKFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.cluster import KMeans
from sklearn.metrics import (f1_score, roc_auc_score, average_precision_score, precision_score,
                             recall_score, accuracy_score, confusion_matrix, ConfusionMatrixDisplay,
                             roc_curve, silhouette_score)

SEED = 42
np.random.seed(SEED)
sns.set_theme(style='whitegrid')
pd.set_option('display.width', 160)
pd.set_option('display.max_columns', 30)

OUT = 'outputs'
import os
os.makedirs(OUT, exist_ok=True)
print('Versi pandas:', pd.__version__, '| versi shap:', shap.__version__)
""")

md("""
## 2. Memuat dan membersihkan data

Langkah pembersihan di bawah ini mengikuti keputusan pada notebook EDA. Kami memeriksa hasilnya dengan `assert` agar setiap perubahan terdeteksi jika data berubah.
""")
code("""
df_raw = pd.read_csv('Customer Churn.csv')
df_raw.columns = [' '.join(c.split()) for c in df_raw.columns]   # merapikan spasi ganda pada nama kolom

df_clean = df_raw.drop(columns=['Age']).drop_duplicates().reset_index(drop=True)

assert df_raw.shape == (3150, 14)
assert df_clean.shape == (2850, 13)
assert int(df_clean['Churn'].sum()) == 446
print('Data mentah   :', df_raw.shape)
print('Data bersih   :', df_clean.shape)
print('Jumlah churn  : %d (%.2f%%)' % (df_clean['Churn'].sum(), df_clean['Churn'].mean() * 100))
""")

md("""
## 3. Definisi fitur dan pembagian data

Pembagian data dilakukan **sebelum transformasi apa pun** agar informasi dari data uji tidak bocor ke data latih. Pembagian 80:20 dibuat berstrata pada label `Churn`.

Fitur dibagi menjadi tiga kelompok:
- **Variabel pemakaian** yang condong ke kanan (skewness 1,0 sampai 2,0) ditransformasi dengan `log1p`, lalu distandardisasi.
- **Variabel numerik lain** hanya distandardisasi.
- **Customer Value** dianggap variabel turunan (R² ≈ 0,96 terhadap variabel pemakaian). Variabel ini tetap ada di model utama, tetapi diuji dikeluarkan pada analisis sensitivitas.
- **Status** dianggap mungkin diukur sebelum label churn, sehingga juga diuji dikeluarkan.
""")
code("""
TARGET = 'Churn'
FEATURES = ['Call Failure', 'Complains', 'Subscription Length', 'Charge Amount',
            'Seconds of Use', 'Frequency of use', 'Frequency of SMS', 'Distinct Called Numbers',
            'Age Group', 'Tariff Plan', 'Status', 'Customer Value']
LOG_COLS = ['Seconds of Use', 'Frequency of use', 'Frequency of SMS', 'Distinct Called Numbers', 'Customer Value']

X = df_clean[FEATURES]
y = df_clean[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, stratify=y, random_state=SEED)

print('Data latih:', X_train.shape, '| churn =', int(y_train.sum()), '(%.2f%%)' % (y_train.mean() * 100))
print('Data uji  :', X_test.shape,  '| churn =', int(y_test.sum()),  '(%.2f%%)' % (y_test.mean() * 100))
""")

md("""
## 4. Membangun pipeline praproses dan model

Seluruh praproses berada di dalam `Pipeline`, sehingga parameter scaler hanya dihitung dari data latih setiap kali validasi silang berjalan.

- **Random Forest** dipilih karena mampu menangkap hubungan non-linear. Kedua model memakai `class_weight='balanced'` untuk mengatasi ketidakseimbangan kelas.
- **Logistic Regression** dipakai sebagai pembanding karena koefisiennya mudah dijelaskan kepada tim retensi.
""")
code("""
def build_preprocessor(feature_list):
    log_cols = [c for c in feature_list if c in LOG_COLS]
    num_cols = [c for c in feature_list if c not in LOG_COLS]
    transformers = [
        ('log', Pipeline([('log1p', FunctionTransformer(np.log1p, feature_names_out='one-to-one')),
                          ('scale', StandardScaler())]), log_cols),
        ('num', StandardScaler(), num_cols),
    ]
    return ColumnTransformer(transformers)

def build_models(feature_list):
    pre = build_preprocessor(feature_list)
    rf = Pipeline([('pre', pre),
                   ('clf', RandomForestClassifier(class_weight='balanced', random_state=SEED, n_jobs=-1))])
    lr = Pipeline([('pre', build_preprocessor(feature_list)),
                   ('clf', LogisticRegression(class_weight='balanced', max_iter=5000))])
    return rf, lr

rf_pipe, lr_pipe = build_models(FEATURES)
rf_pipe
""")

md("""
## 5. Penyetelan hiperparameter

Hiperparameter dipilih dengan **validasi silang 5-lipatan berstrata** hanya pada data latih. Metrik seleksi adalah F1-score kelas churn, sesuai metrik utama proposal. Data uji tidak dipakai untuk memilih parameter.
""")
code("""
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

rf_grid = {
    'clf__n_estimators': [200, 400],
    'clf__max_depth': [None, 6, 10],
    'clf__min_samples_leaf': [1, 5],
}
lr_grid = {'clf__C': [0.01, 0.1, 1, 10]}

gs_rf = GridSearchCV(rf_pipe, rf_grid, cv=cv, scoring='f1', n_jobs=-1, refit=True).fit(X_train, y_train)
gs_lr = GridSearchCV(lr_pipe, lr_grid, cv=cv, scoring='f1', n_jobs=-1, refit=True).fit(X_train, y_train)

tuning = pd.DataFrame([
    {'model': 'Random Forest', 'cv_f1_churn': gs_rf.best_score_, 'parameter_terbaik': json.dumps(gs_rf.best_params_)},
    {'model': 'Logistic Regression', 'cv_f1_churn': gs_lr.best_score_, 'parameter_terbaik': json.dumps(gs_lr.best_params_)},
]).round(4)
tuning.to_csv(f'{OUT}/hasil_tuning_cv.csv', index=False)
tuning
""")

md("""
## 6. Evaluasi pada data uji

Data uji hanya digunakan sekali untuk evaluasi akhir. Sebagai pembanding dasar, ditampilkan model yang selalu menebak "tidak churn". Model ini mendapat akurasi sekitar 84%, tetapi F1-score kelas churn-nya nol. Inilah alasan akurasi tidak dipakai sebagai metrik utama.
""")
code("""
def evaluate(model, X_eval, y_eval, name):
    proba = model.predict_proba(X_eval)[:, 1]
    pred = (proba >= 0.5).astype(int)
    return {
        'model': name,
        'F1 churn': f1_score(y_eval, pred),
        'ROC-AUC': roc_auc_score(y_eval, proba),
        'PR-AUC': average_precision_score(y_eval, proba),
        'Precision churn': precision_score(y_eval, pred),
        'Recall churn': recall_score(y_eval, pred),
        'Akurasi': accuracy_score(y_eval, pred),
    }, proba, pred

best_rf = gs_rf.best_estimator_
best_lr = gs_lr.best_estimator_

res_rf, proba_rf, pred_rf = evaluate(best_rf, X_test, y_test, 'Random Forest')
res_lr, proba_lr, pred_lr = evaluate(best_lr, X_test, y_test, 'Logistic Regression')

# Pembanding dasar: selalu memprediksi 'tidak churn'
baseline_pred = np.zeros_like(y_test)
res_base = {'model': 'Baseline (selalu tidak churn)', 'F1 churn': f1_score(y_test, baseline_pred),
            'ROC-AUC': 0.5, 'PR-AUC': y_test.mean(),
            'Precision churn': 0.0, 'Recall churn': 0.0, 'Akurasi': accuracy_score(y_test, baseline_pred)}

results = pd.DataFrame([res_rf, res_lr, res_base]).set_index('model').round(4)
results.to_csv(f'{OUT}/hasil_evaluasi_uji.csv')
results
""")

code("""
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

for ax, (name, pred) in zip(axes[:2], [('Random Forest', pred_rf), ('Logistic Regression', pred_lr)]):
    ConfusionMatrixDisplay(confusion_matrix(y_test, pred), display_labels=['Tidak churn', 'Churn']).plot(
        ax=ax, cmap='Blues', colorbar=False)
    ax.set_title(f'Matriks konfusi: {name}')

fpr_rf, tpr_rf, _ = roc_curve(y_test, proba_rf)
fpr_lr, tpr_lr, _ = roc_curve(y_test, proba_lr)
axes[2].plot(fpr_rf, tpr_rf, color='#1f3a5f', lw=2, label=f"Random Forest (AUC={res_rf['ROC-AUC']:.3f})")
axes[2].plot(fpr_lr, tpr_lr, color='#e4572e', lw=2, label=f"Logistic Regression (AUC={res_lr['ROC-AUC']:.3f})")
axes[2].plot([0, 1], [0, 1], 'k--', lw=1)
axes[2].set_xlabel('False Positive Rate'); axes[2].set_ylabel('True Positive Rate')
axes[2].set_title('Kurva ROC pada data uji'); axes[2].legend(loc='lower right')
plt.tight_layout(); plt.savefig(f'{OUT}/evaluasi_uji.png', dpi=150); plt.show()
""")

md("""
## 7. Uji sensitivitas

Proposal menyebut dua uji sensitivitas:

1. **Tanpa Status dan Customer Value.** Menguji apakah performa model bergantung pada dua variabel yang dicurigai.
2. **Dilatih pada data sebelum deduplikasi.** Menguji apakah keputusan menghapus 300 baris duplikat memengaruhi hasil.

Setiap uji memakai grid hiperparameter yang sama dengan model utama.
""")
code("""
# Uji 1: tanpa Status dan Customer Value
FEAT_NO_LEAK = [f for f in FEATURES if f not in ['Status', 'Customer Value']]
rf_ns, lr_ns = build_models(FEAT_NO_LEAK)
Xtr_ns, Xte_ns = X_train[FEAT_NO_LEAK], X_test[FEAT_NO_LEAK]

gs_rf_ns = GridSearchCV(rf_ns, rf_grid, cv=cv, scoring='f1', n_jobs=-1).fit(Xtr_ns, y_train)
gs_lr_ns = GridSearchCV(lr_ns, lr_grid, cv=cv, scoring='f1', n_jobs=-1).fit(Xtr_ns, y_train)

r1, _, _ = evaluate(gs_rf_ns.best_estimator_, Xte_ns, y_test, 'RF tanpa Status & Customer Value')
r2, _, _ = evaluate(gs_lr_ns.best_estimator_, Xte_ns, y_test, 'LR tanpa Status & Customer Value')
sens1 = pd.DataFrame([r1, r2]).set_index('model').round(4)

# Uji 2: dilatih pada data sebelum deduplikasi (3.150 baris)
df_nodedup = df_raw.drop(columns=['Age']).reset_index(drop=True)
Xa, ya = df_nodedup[FEATURES], df_nodedup[TARGET]
Xa_tr, Xa_te, ya_tr, ya_te = train_test_split(Xa, ya, test_size=0.20, stratify=ya, random_state=SEED)
rf_nd, lr_nd = build_models(FEATURES)
gs_rf_nd = GridSearchCV(rf_nd, rf_grid, cv=cv, scoring='f1', n_jobs=-1).fit(Xa_tr, ya_tr)
gs_lr_nd = GridSearchCV(lr_nd, lr_grid, cv=cv, scoring='f1', n_jobs=-1).fit(Xa_tr, ya_tr)

r3, _, _ = evaluate(gs_rf_nd.best_estimator_, Xa_te, ya_te, 'RF data sebelum dedup')
r4, _, _ = evaluate(gs_lr_nd.best_estimator_, Xa_te, ya_te, 'LR data sebelum dedup')
sens2 = pd.DataFrame([r3, r4]).set_index('model').round(4)

sensitivitas = pd.concat([results.iloc[:2], sens1, sens2])
sensitivitas.to_csv(f'{OUT}/uji_sensitivitas.csv')
sensitivitas
""")

md("""
**Catatan membaca hasil uji 2.** Data sebelum deduplikasi mengandung 300 baris identik. Sebagian salinan baris dapat muncul di data latih dan data uji sekaligus, sehingga angka pada uji 2 cenderung terlalu tinggi. Karena itu, uji 2 digunakan untuk mengetahui seberapa besar keputusan deduplikasi memengaruhi hasil, bukan sebagai performa model yang direkomendasikan.
""")

md("""
## 8. Interpretasi fitur

### 8.1 Koefisien Logistic Regression
Setiap fitur sudah distandardisasi, sehingga besar koefisien dapat dibandingkan langsung. Nilai positif berarti fitur menaikkan peluang churn.
""")
code("""
feat_names = best_lr.named_steps['pre'].get_feature_names_out()
coef = pd.Series(best_lr.named_steps['clf'].coef_[0], index=feat_names)
coef.index = [c.split('__', 1)[1] for c in coef.index]
coef_sorted = coef.reindex(coef.abs().sort_values(ascending=False).index)
coef_sorted.round(3).to_csv(f'{OUT}/koefisien_logreg.csv', header=['koefisien'])

plt.figure(figsize=(8, 6))
colors = ['#e4572e' if v > 0 else '#1f3a5f' for v in coef_sorted.values]
plt.barh(coef_sorted.index[::-1], coef_sorted.values[::-1], color=colors[::-1])
plt.axvline(0, color='black', lw=0.8)
plt.title('Koefisien Logistic Regression (fitur distandardisasi)')
plt.xlabel('Koefisien (merah = menaikkan churn, biru = menurunkan churn)')
plt.tight_layout(); plt.savefig(f'{OUT}/koefisien_logreg.png', dpi=150); plt.show()
coef_sorted.round(3)
""")

md("""
### 8.2 Nilai SHAP pada Random Forest
SHAP menunjukkan kontribusi setiap fitur terhadap prediksi setiap pelanggan. Analisis dilakukan pada data uji. Untuk klasifikasi biner, `shap_values` berbentuk (jumlah sampel, jumlah fitur, 2) dan kelas churn berada pada indeks 1.
""")
code("""
X_test_t = best_rf.named_steps['pre'].transform(X_test)
X_test_t = pd.DataFrame(X_test_t, columns=[c.split('__', 1)[1] for c in feat_names])

explainer = shap.TreeExplainer(best_rf.named_steps['clf'])
sv = explainer.shap_values(X_test_t)
sv_churn = sv[:, :, 1] if np.ndim(sv) == 3 else sv

shap_imp = pd.Series(np.abs(sv_churn).mean(axis=0), index=X_test_t.columns).sort_values(ascending=False)
shap_imp.round(4).to_csv(f'{OUT}/shap_importance_rf.csv', header=['mean_abs_shap'])

plt.figure()
shap.summary_plot(sv_churn, X_test_t, show=False, max_display=12)
plt.title('SHAP summary: Random Forest (kelas churn)')
plt.tight_layout(); plt.savefig(f'{OUT}/shap_summary_rf.png', dpi=150, bbox_inches='tight'); plt.show()
shap_imp.round(4)
""")

md("""
## 9. Segmentasi pelanggan dengan K-Means

Segmentasi dilakukan pada seluruh pelanggan. Variabel yang dipakai adalah variabel perilaku dan kontrak, **tanpa `Customer Value`** (variabel turunan) dan **tanpa label `Churn`**, sehingga churn rate pada tiap segmen dihitung setelah segmen terbentuk dan tidak memengaruhi pembentukannya.

Jumlah klaster ditentukan dengan silhouette score dan inersia (metode siku). Silhouette dihitung pada subsampel 2.000 data agar cepat dan stabil.
""")
code("""
SEG_FEATURES = [f for f in FEATURES if f != 'Customer Value']
seg_pre = build_preprocessor(SEG_FEATURES)
Z = seg_pre.fit_transform(df_clean[SEG_FEATURES])

rows = []
for k in range(2, 9):
    km = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit(Z)
    sil = silhouette_score(Z, km.labels_, sample_size=2000, random_state=SEED)
    rows.append({'k': k, 'inersia': km.inertia_, 'silhouette': sil})
k_eval = pd.DataFrame(rows).round(4)
k_eval.to_csv(f'{OUT}/pemilihan_k_kmeans.csv', index=False)

fig, ax1 = plt.subplots(figsize=(7, 4))
ax1.plot(k_eval['k'], k_eval['inersia'], 'o-', color='#1f3a5f', label='Inersia')
ax1.set_xlabel('Jumlah klaster (k)'); ax1.set_ylabel('Inersia')
ax2 = ax1.twinx()
ax2.plot(k_eval['k'], k_eval['silhouette'], 's--', color='#e4572e', label='Silhouette')
ax2.set_ylabel('Silhouette score')
plt.title('Pemilihan jumlah klaster K-Means')
plt.tight_layout(); plt.savefig(f'{OUT}/pemilihan_k_kmeans.png', dpi=150); plt.show()
k_eval
""")

md("""
**Pilihan k = 4.** Silhouette tertinggi memang pada k = 3 (0,278), tetapi selisihnya dengan k = 4 (0,269) kecil. Pada k = 4 pembagian segmen lebih mudah dijelaskan secara bisnis: segmen dengan pemakaian tinggi dan segmen dengan pemakaian rendah terpisah, dan satu segmen dengan pemakaian nol terpisah sendiri. Karena itu, k = 4 dipilih sebagai solusi yang dilaporkan.
""")
code("""
K_FINAL = 4
km_final = KMeans(n_clusters=K_FINAL, n_init=20, random_state=SEED).fit(Z)
seg = df_clean.copy()
seg['Segmen'] = km_final.labels_

profil = seg.groupby('Segmen').agg(
    jumlah=('Churn', 'size'),
    churn_rate_pct=('Churn', lambda s: s.mean() * 100),
    jumlah_churn=('Churn', 'sum'),
    pernah_mengeluh_pct=('Complains', lambda s: s.mean() * 100),
    tidak_aktif_pct=('Status', lambda s: (s == 2).mean() * 100),
    tarif_kontrak_pct=('Tariff Plan', lambda s: (s == 2).mean() * 100),
    median_detik_pemakaian=('Seconds of Use', 'median'),
    median_frek_sms=('Frequency of SMS', 'median'),
    median_nomor_tujuan=('Distinct Called Numbers', 'median'),
    median_lama_langganan=('Subscription Length', 'median'),
    median_call_failure=('Call Failure', 'median'),
    median_charge=('Charge Amount', 'median'),
).round(2)
profil['porsi_pelanggan_pct'] = (profil['jumlah'] / profil['jumlah'].sum() * 100).round(1)
profil.to_csv(f'{OUT}/profil_segmen.csv')
profil.sort_values('churn_rate_pct', ascending=False)
""")

code("""
seg_plot = profil.sort_values('churn_rate_pct', ascending=False)
plt.figure(figsize=(8, 4.5))
bars = plt.bar([f'Segmen {i}' for i in seg_plot.index], seg_plot['churn_rate_pct'],
               color=['#e4572e' if r > 20 else '#1f3a5f' for r in seg_plot['churn_rate_pct']])
for b, v, n in zip(bars, seg_plot['churn_rate_pct'], seg_plot['jumlah']):
    plt.text(b.get_x() + b.get_width() / 2, v + 1, f'{v:.1f}%\\n(n={n})', ha='center', fontsize=9)
plt.ylabel('Churn rate (%)'); plt.ylim(0, seg_plot['churn_rate_pct'].max() * 1.25)
plt.title('Tingkat churn per segmen K-Means')
plt.tight_layout(); plt.savefig(f'{OUT}/churn_per_segmen.png', dpi=150); plt.show()
""")

md("""
### Interpretasi segmen

Nama segmen di bawah ini adalah label deskriptif yang kami berikan berdasarkan profil. Label tersebut bukan hasil algoritma. Angka pastinya bergantung pada keluaran sel sebelumnya.

- **Segmen dengan churn tertinggi dan pemakaian rendah** (sekitar 43% churn, sekitar 79% berstatus tidak aktif, dan 22% pernah mengeluh): kelompok prioritas utama untuk intervensi retensi aktif.
- **Segmen tanpa pemakaian sama sekali** (sekitar 52% churn, sekitar 73% berstatus tidak aktif, dan pemakaian nol): kelompok tidak aktif yang perlu ditinjau ulang, apakah mereka sudah berhenti menggunakan layanan atau hanya belum tercatat.
- **Segmen pemakaian tinggi dan tarif kontrak** (churn sekitar 2,6%): pelanggan loyal yang cukup dipertahankan dengan program standar.
- **Segmen pemakaian tinggi lain** (churn sekitar 3,1%): pelanggan stabil dengan tarif pay as you go.

Rekomendasi per segmen ditulis dalam naskah paper.
""")

md("## 10. Ringkasan dan penyimpanan model")
code("""
joblib.dump(best_rf, f'{OUT}/model_random_forest.joblib')
joblib.dump(best_lr, f'{OUT}/model_logistic_regression.joblib')
joblib.dump(km_final, f'{OUT}/model_kmeans.joblib')

ringkasan = {
    'data_bersih': [int(df_clean.shape[0]), int(df_clean.shape[1])],
    'data_latih': int(len(X_train)), 'data_uji': int(len(X_test)),
    'rf_test_f1_churn': float(res_rf['F1 churn']), 'rf_test_roc_auc': float(res_rf['ROC-AUC']),
    'lr_test_f1_churn': float(res_lr['F1 churn']), 'lr_test_roc_auc': float(res_lr['ROC-AUC']),
    'k_kmeans': K_FINAL,
}
with open(f'{OUT}/ringkasan_hasil.json', 'w') as f:
    json.dump(ringkasan, f, indent=2)
ringkasan
""")

nb['cells'] = C
nb['metadata']['kernelspec'] = {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'}
nbf.write(nb, '/home/claude/churn-uas/Modeling_Churn_Telekomunikasi.ipynb')
print('ok', len(C), 'cells')
