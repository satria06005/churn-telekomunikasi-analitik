from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = '/home/claude/churn-uas/outputs'
d = Document()
for s in d.sections:
    s.top_margin = s.bottom_margin = Inches(1)
    s.left_margin = s.right_margin = Inches(1)

st = d.styles['Normal']
st.font.name = 'Times New Roman'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
st.paragraph_format.line_spacing = 1.15
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
for name, size in [('Heading 1', 13), ('Heading 2', 11.5)]:
    h = d.styles[name]
    h.font.name = 'Times New Roman'; h.font.size = Pt(size); h.font.bold = True
    h.font.color.rgb = RGBColor(0, 0, 0)
    rf = h.element.rPr.rFonts
    for att in ['w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme','w:cstheme']:
        if rf.get(qn(att)) is not None: del rf.attrib[qn(att)]
    rf.set(qn('w:ascii'), 'Times New Roman'); rf.set(qn('w:hAnsi'), 'Times New Roman'); rf.set(qn('w:eastAsia'), 'Times New Roman')
    h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(4)
    h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

def P(text, bold=False, italic=False, align=None, size=None, after=None):
    p = d.add_paragraph()
    r = p.add_run(text); r.bold = bold; r.italic = italic
    if size: r.font.size = Pt(size)
    if align == 'c': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def H1(t): d.add_heading(t, level=1)
def H2(t): d.add_heading(t, level=2)

def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def T(caption, header, rows, widths=None):
    cap = P(caption, bold=True, align='c', size=10, after=3)
    t = d.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ''
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9.5)
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shade(c, 'D9E2F3')
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            r = cells[i].paragraphs[0].add_run(str(v)); r.font.size = Pt(9.5)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if i == 0 else WD_ALIGN_PARAGRAPH.CENTER
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(0); p.paragraph_format.alignment = p.alignment
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Inches(w)
    d.add_paragraph().paragraph_format.space_after = Pt(2)

def FIG(path, caption, width=5.8):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Inches(width))
    P(caption, italic=True, align='c', size=9.5)

# ---------- Judul ----------
P('Prediksi dan Segmentasi Churn Pelanggan Telekomunikasi Menggunakan Random Forest dan K-Means', bold=True, align='c', size=15, after=2)
P('Studi kasus pada Iranian Churn Dataset', italic=True, align='c', size=11, after=10)
P('Azka Nail AA¹, Faridz Yogaswara Pratama¹, Satria Fajar Nuralim¹*, Fahmy Muhammad Nurfadilah¹', align='c', size=10.5, after=2)
P('¹ Program Studi Teknik Informatika, Fakultas Sains dan Teknologi, Universitas Muhammadiyah Bandung', align='c', size=9.5, after=2)
P('* Penulis korespondensi: [isi alamat surel]', align='c', size=9.5, after=12)

# ---------- Abstrak ----------
H1('Abstrak')
P('Churn pelanggan, yaitu berhentinya pelanggan dari sebuah layanan, merugikan perusahaan telekomunikasi karena biaya mendapatkan pelanggan baru umumnya jauh lebih besar daripada biaya mempertahankan pelanggan lama. Penelitian ini menggunakan Iranian Churn Dataset dari UCI Machine Learning Repository yang berisi 3.150 pelanggan, dengan 300 baris duplikat dihapus sehingga tersisa 2.850 pelanggan dan 446 pelanggan churn (15,65%). Kami membandingkan Random Forest dengan Logistic Regression dalam Scikit-Learn Pipeline dengan validasi silang 5-lipatan berstrata. Pada data uji, Random Forest memperoleh F1-score kelas churn 0,863 dan ROC-AUC 0,981, sedangkan Logistic Regression memperoleh 0,638 dan 0,925. Interpretasi SHAP menunjukkan bahwa status keaktifan, keluhan pelanggan, dan frekuensi pemakaian merupakan fitur yang paling berpengaruh. Segmentasi K-Means dengan empat klaster menghasilkan satu segmen dengan churn 52,2% dan satu segmen dengan churn 43,2%, dibandingkan dengan 2,6% sampai 3,1% pada dua segmen lain. Hasil ini dapat menjadi dasar prioritas tindakan retensi, dengan catatan bahwa dataset berasal dari satu operator dan satu periode pengamatan.', after=6)
P('Kata kunci: churn pelanggan, Random Forest, Logistic Regression, K-Means, SHAP, telekomunikasi', italic=True)

# ---------- 1 ----------
H1('1. Pendahuluan')
H2('1.1 Latar Belakang')
P('Dalam industri telekomunikasi, pelanggan yang berhenti berlangganan berarti hilangnya pendapatan berulang. Mendapatkan pelanggan baru biasanya lebih mahal daripada mempertahankan pelanggan yang sudah ada, sehingga banyak operator menjalankan program retensi. Program semacam ini hanya efektif jika tim retensi tahu pelanggan mana yang perlu didahulukan dan tindakan apa yang sesuai untuk tiap kelompok. Tanpa prediksi yang terukur, tindakan retensi cenderung menyasar pelanggan secara acak atau terlalu luas.')
P('Sejumlah penelitian telah memakai pembelajaran mesin untuk memprediksi churn. Chang dkk. (2024) membandingkan Decision Tree, Boosted Tree, dan Random Forest pada data telekomunikasi berskala besar, tetapi tidak melakukan segmentasi pelanggan. Bilal dkk. (2022) mengelompokkan pelanggan dengan klasterisasi sebelum klasifikasi, namun tidak memberikan rekomendasi retensi untuk tiap kelompok. Abdelhady dan Mohamed (2025) menggabungkan Random Forest dan K-Means pada data UCI yang berbeda dari data penelitian ini. Zerine dkk. (2026) menjelaskan model dengan SHAP tanpa membentuk segmen pelanggan. Dengan demikian, penghubungan antara prediksi churn, perbandingan model, dan segmentasi seluruh pelanggan pada satu dataset publik masih terbatas.')
H2('1.2 Rumusan Masalah')
P('Penelitian ini menjawab tiga pertanyaan berikut.')
for t in ['Fitur apa saja yang paling berkaitan dengan churn pelanggan?',
          'Berapa F1-score kelas churn dan ROC-AUC Random Forest pada data uji, dan apakah nilainya lebih tinggi daripada Logistic Regression?',
          'Berapa jumlah segmen pelanggan yang terbentuk dengan K-Means, dan berapa tingkat churn pada tiap segmen?']:
    d.add_paragraph(t, style='List Number')
H2('1.3 Kontribusi')
P('Kontribusi penelitian ini adalah (1) perbandingan model yang terukur dengan metrik yang sesuai untuk data tidak seimbang, (2) interpretasi fitur melalui koefisien dan SHAP, (3) segmentasi K-Means pada seluruh pelanggan beserta profil dan tingkat churn tiap segmen, dan (4) langkah praproses yang dicatat dan dapat diulang melalui notebook.')

# ---------- 2 ----------
H1('2. Tinjauan Pustaka')
P('Tabel 1 merangkum penelitian terdahulu yang menjadi acuan. Setiap penelitian memberikan bagian yang berguna, tetapi belum ada yang menggabungkan keempat unsur berikut dalam satu alur: klasifikasi churn, perbandingan model linear dan non-linear, interpretasi fitur, dan segmentasi seluruh pelanggan dengan rekomendasi per segmen.')
T('Tabel 1. Ringkasan penelitian terdahulu',
  ['Penulis (tahun)', 'Metode dan data', 'Temuan utama', 'Celah yang disasar'],
  [['Chang dkk. (2024)', 'Decision Tree, Boosted Tree, Random Forest; data telekomunikasi berskala besar', 'Random Forest memiliki akurasi tinggi', 'Tidak ada segmentasi pelanggan'],
   ['Bilal dkk. (2022)', 'Klasterisasi dan klasifikasi ensemble; GitHub (5.000 data) dan Bigml (3.333 data)', 'Akurasi tertinggi 94,7% pada GitHub', 'Tidak ada rekomendasi per kelompok; tabel hasil tidak memuat ROC-AUC'],
   ['Abdelhady & Mohamed (2025)', 'Random Forest untuk churn dan K-Means untuk segmentasi; UCI (2.668 pelanggan)', 'Akurasi 95,13%, AUC 0,89, recall kelas churn 0,68', 'Dataset berbeda, pola segmen belum diuji pada data lain'],
   ['Zerine dkk. (2026)', 'LR, SVM, RF, XGBoost, MLP; Kaggle Telco (8.093 pelanggan)', 'MLP akurasi 92,28%; SHAP menjelaskan faktor risiko', 'Segmen dibentuk dengan aturan, bukan clustering']],
  widths=[1.25, 2.1, 1.8, 1.85])
P('Random Forest dipilih karena membangun banyak pohon keputusan yang dilatih pada sampel acak, sehingga mampu menangkap hubungan non-linear dan interaksi antarfitur dengan variansi prediksi yang lebih rendah dibanding satu pohon tunggal (Breiman, 2001). Logistic Regression dipilih sebagai pembanding karena koefisiennya mudah dipahami oleh tim non-teknis. Untuk interpretasi, SHAP memberikan kontribusi setiap fitur pada prediksi tiap pelanggan dengan dasar teori permainan kooperatif (Lundberg & Lee, 2017). Segmentasi memakai K-Means (MacQueen, 1967), dan kualitas pemisahan klaster dinilai dengan silhouette score (Rousseeuw, 1987).')

# ---------- 3 ----------
H1('3. Metode')
H2('3.1 Dataset')
P('Dataset yang digunakan adalah Iranian Churn Dataset dari UCI Machine Learning Repository (doi: 10.24432/C5JW3Z) dengan lisensi CC BY 4.0. Menurut dokumentasinya, data dikumpulkan secara acak dari basis data sebuah perusahaan telekomunikasi di Iran. Setiap baris merepresentasikan satu pelanggan, dan atribut pemakaian merupakan agregat sembilan bulan pertama, sedangkan label churn menunjukkan status pelanggan pada akhir bulan ke-12. Berkas CSV memuat 3.150 baris dan 14 kolom. Tabel 2 menyajikan variabel yang dipakai dalam penelitian.')
T('Tabel 2. Variabel yang digunakan dalam penelitian',
  ['Variabel', 'Jenis', 'Keterangan'],
  [['Churn', 'Target biner', '1 = churn, 0 = tidak churn'],
   ['Complains', 'Biner', '1 = pernah mengajukan keluhan'],
   ['Status', 'Biner (1/2)', '1 = aktif, 2 = tidak aktif'],
   ['Tariff Plan', 'Biner (1/2)', '1 = pay as you go, 2 = kontrak'],
   ['Age Group', 'Ordinal (1–5)', 'Kelompok usia'],
   ['Call Failure, Subscription Length, Charge Amount', 'Numerik', 'Gagal panggil, lama berlangganan, kategori tagihan'],
   ['Seconds of Use, Frequency of use, Frequency of SMS, Distinct Called Numbers', 'Numerik', 'Durasi, frekuensi panggilan, frekuensi SMS, dan jumlah nomor tujuan berbeda'],
   ['Customer Value', 'Numerik', 'Nilai pelanggan'],
   ['Age', 'Numerik', 'Dibuang karena setiap Age Group hanya memiliki satu nilai Age']],
  widths=[2.4, 1.2, 2.9])

H2('3.2 Pembersihan Data')
P('Dataset tidak memiliki nilai kosong, dan seluruh variabel bertipe numerik. Pemeriksaan menunjukkan tiga hal yang perlu ditangani. Pertama, kolom Age dibuang karena setiap kelompok usia hanya memuat satu nilai usia. Kedua, terdapat 300 baris duplikat yang berasal dari 165 kelompok baris identik dengan 465 baris terlibat. Karena berkas tidak memiliki kolom ID pelanggan, kecocokan seluruh 13 kolom, termasuk Customer Value yang bernilai desimal, dianggap sebagai indikasi salinan. Penghapusan ini membuat data berisi 2.850 pelanggan, dan proporsi churn berubah sangat kecil, dari 15,71% menjadi 15,65%. Ketiga, tujuh baris Charge Amount bernilai 10, padahal dokumentasi menyebut rentang 0 sampai 9. Baris ini dipertahankan karena jumlahnya kecil dan tidak ada yang churn, dan selisih ini dicatat sebagai keterbatasan.')
P('Outlier pada variabel pemakaian diidentifikasi dengan aturan 1,5 kali IQR. Seluruh outlier pada variabel pemakaian berasal dari pelanggan yang tidak churn, yaitu pelanggan dengan pemakaian sangat tinggi, sehingga dipertahankan sebagai perilaku yang valid. Variabel pemakaian condong ke kanan dengan skewness antara 1,0 sampai 2,0, sehingga ditransformasi dengan log(1 + x) sebelum standardisasi.')

H2('3.3 Pembagian Data dan Praproses')
P('Data dibagi menjadi 2.280 data latih dan 570 data uji dengan pembagian 80:20 berstrata pada label churn. Pembagian dilakukan sebelum transformasi apa pun agar informasi dari data uji tidak masuk ke data latih. Seluruh praproses dijalankan dalam Scikit-Learn Pipeline (Pedregosa dkk., 2011), sehingga parameter scaler hanya dihitung dari data latih pada setiap lipatan validasi silang. Encoding tidak diperlukan karena seluruh variabel sudah numerik.')

H2('3.4 Pemodelan dan Validasi')
P('Kedua model memakai class_weight = balanced untuk mengatasi ketidakseimbangan kelas. Hiperparameter dipilih dengan validasi silang 5-lipatan berstrata pada data latih, memakai F1-score kelas churn sebagai metrik seleksi. Ruang pencarian Random Forest mencakup jumlah pohon (200 dan 400), kedalaman maksimum (tanpa batas, 6, dan 10), dan jumlah minimum sampel per daun (1 dan 5). Ruang pencarian Logistic Regression mencakup parameter regularisasi C (0,01; 0,1; 1; dan 10).')
P('Metrik evaluasi pada data uji adalah F1-score kelas churn sebagai metrik utama dan ROC-AUC sebagai metrik pendukung. Kami juga melaporkan PR-AUC, precision, recall, dan akurasi sebagai pelengkap. Akurasi tidak dijadikan metrik utama karena model yang selalu menebak "tidak churn" sudah mencapai akurasi 84,39% pada data uji tanpa mengenali satu pun pelanggan yang churn.')

H2('3.5 Segmentasi dengan K-Means')
P('Segmentasi dilakukan pada seluruh 2.850 pelanggan. Variabel yang digunakan adalah seluruh variabel kecuali Customer Value dan label Churn. Customer Value dikeluarkan karena R² regresinya terhadap variabel pemakaian lain mencapai 0,96, sehingga variabel ini tidak membawa informasi baru. Label Churn tidak dipakai agar tingkat churn tiap segmen dapat diukur secara independen setelah segmen terbentuk. Variabel pemakaian ditransformasi dengan log dan distandardisasi, dan jumlah klaster k dipilih dari rentang 2 sampai 8 dengan silhouette score dan inersia.')

H2('3.6 Uji Sensitivitas')
P('Terdapat dua uji sensitivitas. Uji pertama melatih ulang kedua model tanpa Status dan Customer Value untuk memeriksa apakah performa bergantung pada dua variabel yang dicurigai. Status mungkin diukur sebelum label churn ditetapkan, dan Customer Value merupakan variabel turunan. Uji kedua melatih ulang model pada data sebelum deduplikasi (3.150 baris), untuk melihat seberapa besar keputusan menghapus duplikat memengaruhi hasil. Kedua uji memakai grid hiperparameter yang sama dengan model utama.')

# ---------- 4 ----------
H1('4. Hasil')
H2('4.1 Karakteristik Data')
P('Dari 2.850 pelanggan, 446 pelanggan (15,65%) churn. Churn rate pada pelanggan yang pernah mengeluh mencapai 82,6%, dibanding 9,8% pada pelanggan yang tidak pernah mengeluh. Pada pelanggan berstatus tidak aktif, churn rate mencapai 47,5%, dibanding 5,6% pada pelanggan aktif. Churn rate juga menurun seiring naiknya kuartil pemakaian: 34,6% pada kuartil Seconds of Use terendah dan 0% pada kuartil tertinggi (lihat Gambar 1 pada proposal). Median durasi pemakaian (Seconds of Use) pelanggan churn sekitar 2,9 kali lebih rendah dibanding pelanggan tidak churn. Selisih rata-rata terbesar terlihat pada frekuensi SMS, yang sekitar 5 kali lebih rendah, dan pada Customer Value, yang sekitar 4 kali lebih rendah.')
P('Korelasi antara Seconds of Use dan Frequency of use mencapai 0,95, sementara Customer Value dapat dijelaskan oleh variabel pemakaian lain dengan R² sebesar 0,96. Kondisi ini perlu diperhatikan saat menafsirkan koefisien model linear.')

H2('4.2 Performa Model pada Data Uji')
P('Tabel 3 menyajikan performa kedua model. Random Forest unggul pada seluruh metrik utama. Selisih F1-score kelas churn konsisten pada validasi silang (0,869 berbanding 0,658) dan pada data uji (0,863 berbanding 0,638).')
T('Tabel 3. Performa model pada data uji (n = 570)',
  ['Model', 'F1 churn', 'ROC-AUC', 'PR-AUC', 'Precision', 'Recall', 'Akurasi'],
  [['Random Forest', '0,863', '0,981', '0,859', '0,840', '0,888', '0,956'],
   ['Logistic Regression', '0,638', '0,925', '0,767', '0,514', '0,843', '0,851'],
   ['Baseline (selalu tidak churn)', '0,000', '0,500', '0,156', '0,000', '0,000', '0,844']],
  widths=[2.0, 0.7, 0.8, 0.8, 0.8, 0.7, 0.8])
P('Logistic Regression memiliki recall yang hampir setara dengan Random Forest (0,843 berbanding 0,888), tetapi precision-nya jauh lebih rendah (0,514 berbanding 0,840). Artinya, model linear banyak menandai pelanggan yang sebenarnya tidak churn. Dalam konteks retensi, hal ini berarti biaya intervensi terbuang pada pelanggan yang sebenarnya aman. Random Forest menghasilkan sekitar 84 dari 100 pelanggan yang ditandai sebagai churn benar-benar churn, sehingga lebih efisien untuk dijadikan dasar penargetan.')
FIG(f'{OUT}/evaluasi_uji.png', 'Gambar 1. Matriks konfusi dan kurva ROC kedua model pada data uji.')

H2('4.3 Hasil Uji Sensitivitas')
T('Tabel 4. Hasil uji sensitivitas',
  ['Skenario', 'F1 churn', 'ROC-AUC', 'PR-AUC'],
  [['RF model utama', '0,863', '0,981', '0,859'],
   ['LR model utama', '0,638', '0,925', '0,767'],
   ['RF tanpa Status & Customer Value', '0,863', '0,976', '0,813'],
   ['LR tanpa Status & Customer Value', '0,593', '0,905', '0,713'],
   ['RF data sebelum deduplikasi', '0,900', '0,985', '0,887'],
   ['LR data sebelum deduplikasi', '0,636', '0,924', '0,779']],
  widths=[3.0, 1.0, 1.0, 1.0])
P('Ketika Status dan Customer Value dikeluarkan, F1-score Random Forest tidak berubah (0,863), dan ROC-AUC turun sedikit dari 0,981 menjadi 0,976. Model tetap kuat tanpa kedua variabel tersebut, sehingga keputusan untuk mempertahankannya dalam model utama tidak membuat hasil bergantung pada variabel yang meragukan. Sebaliknya, Logistic Regression turun lebih jauh (F1 0,593), yang menunjukkan bahwa model linear lebih bergantung pada kedua variabel tersebut.')
P('Pada data sebelum deduplikasi, F1-score Random Forest naik menjadi 0,900. Kenaikan ini kemungkinan besar bukan peningkatan kemampuan model yang sebenarnya. Salinan baris yang identik dapat muncul di data latih dan data uji sekaligus, sehingga model tampak lebih akurat daripada kemampuan generalisasinya yang sebenarnya. Hal ini mendukung keputusan menghapus duplikat sebelum pemodelan.')

H2('4.4 Fitur yang Berkaitan dengan Churn')
P('Untuk menjawab pertanyaan pertama, kami menggunakan dua sumber bukti: koefisien Logistic Regression dan nilai SHAP pada Random Forest. Dari sisi SHAP (Gambar 2), rata-rata nilai absolut kontribusi tertinggi dimiliki oleh Status (0,130), diikuti Complains (0,099), Frequency of use (0,064), Customer Value (0,050), Seconds of Use (0,044), dan Subscription Length (0,039). Pada Complains, nilai 1 mendorong prediksi churn secara kuat. Pada Frequency of use dan Seconds of Use, nilai rendah cenderung mendorong prediksi churn. Tarif berlangganan hampir tidak berkontribusi, sedangkan Distinct Called Numbers, Frequency of SMS, Age Group, dan Charge Amount berada pada kisaran kontribusi yang kecil.')
FIG(f'{OUT}/shap_summary_rf.png', 'Gambar 2. Ringkasan SHAP untuk kelas churn pada Random Forest. Warna merah menunjukkan nilai fitur yang tinggi dan biru menunjukkan nilai yang rendah.')
P('Koefisien Logistic Regression memberikan pola yang serupa untuk Complains (koefisien 1,118), Status (0,659), dan Call Failure (1,147). Namun, koefisien pemakaian menunjukkan tanda yang berlawanan, yaitu Seconds of Use positif (0,929) dan Frequency of use negatif (−1,678). Ini adalah akibat multikolinearitas antara kedua variabel tersebut, sehingga koefisiennya tidak dapat ditafsirkan secara terpisah. Karena itu, untuk variabel pemakaian, kami lebih mengandalkan SHAP dan hanya menafsirkan arah umumnya, yaitu pemakaian yang rendah berkaitan dengan churn yang lebih tinggi.')

H2('4.5 Segmentasi Pelanggan')
P('Silhouette score tertinggi tercatat pada k = 3 (0,278), disusul k = 4 (0,269) dan k = 7 (0,258). Selisih antara k = 3 dan k = 4 kecil, sehingga pemilihan k didasarkan juga pada keterbacaan segmen. Pada k = 4, pelanggan terbagi menjadi dua kelompok dengan pemakaian tinggi yang berbeda tarif, satu kelompok pemakaian rendah, dan satu kelompok tanpa pemakaian sama sekali. Tabel 5 menyajikan profil keempat segmen.')
T('Tabel 5. Profil dan tingkat churn tiap segmen K-Means (k = 4)',
  ['Segmen', 'Jumlah (porsi)', 'Churn', 'Tidak aktif', 'Pernah mengeluh', 'Tarif kontrak', 'Median detik pemakaian'],
  [['0', '229 (8,0%)', '2,6%', '0,4%', '8,3%', '100%', '6.518'],
   ['1', '757 (26,6%)', '43,2%', '79,3%', '22,5%', '0%', '1.135'],
   ['2', '113 (4,0%)', '52,2%', '73,5%', '11,5%', '0%', '0'],
   ['3', '1.751 (61,4%)', '3,1%', '0,0%', '1,6%', '0%', '4.400']],
  widths=[0.6, 1.1, 0.7, 0.9, 1.0, 0.9, 1.3])
P('Dua segmen memiliki churn yang sangat tinggi, yaitu segmen 2 (52,2%) dan segmen 1 (43,2%). Keduanya didominasi pelanggan berstatus tidak aktif, yaitu 73,5% dan 79,3%. Dua segmen lain memiliki churn di kisaran 3%. Segmen 1 dan 2 bersama-sama hanya mencakup 30,6% pelanggan, tetapi menyumbang 386 dari 446 pelanggan churn atau sekitar 86,5%. Angka ini menunjukkan bahwa penargetan retensi yang berfokus pada kedua segmen tersebut dapat mencakup sebagian besar churn yang terjadi.')
FIG(f'{OUT}/churn_per_segmen.png', 'Gambar 3. Tingkat churn per segmen K-Means.', width=4.8)

# ---------- 5 ----------
H1('5. Pembahasan')
P('Hasil penelitian menunjukkan bahwa churn pada dataset ini lebih mudah diprediksi dengan model non-linear. Random Forest dapat menangkap hubungan non-linear dan interaksi antarvariabel, misalnya kombinasi keluhan dan status, yang sulit dinyatakan dengan satu kombinasi bobot linear. Selisih precision yang besar antara kedua model menjadi indikator paling praktis: untuk program retensi yang anggarannya terbatas, model dengan precision tinggi lebih berharga daripada model yang hanya menangkap sebagian besar churn tetapi dengan banyak false positive.')
P('Temuan bahwa keluhan dan status tidak aktif adalah sinyal terkuat sejalan dengan logika bisnis, tetapi keduanya perlu dibaca dengan hati-hati. Dataset tidak mencantumkan waktu pencatatan status relatif terhadap label churn. Jika status sudah mencerminkan sebagian proses churn, maka model memberi peringatan yang terlambat. Hasil uji sensitivitas menunjukkan bahwa tanpa Status pun Random Forest tetap berkinerja baik, sehingga pola pemakaian dan keluhan tetap memberi sinyal yang kuat. Namun, untuk penerapan nyata, perlu dipastikan bahwa variabel keluhan dan status tersedia sebelum pelanggan benar-benar pergi.')
P('Segmentasi memperlihatkan bahwa risiko churn tidak terdistribusi merata. Segmen 2 yang tidak memiliki pemakaian sama sekali perlu ditinjau terlebih dahulu, karena belum jelas apakah pelanggan ini sudah berhenti menggunakan layanan atau sebenarnya hanya belum tercatat. Segmen ini kecil (4%) tetapi churn-nya lebih dari separuh pelanggan. Segmen 1 lebih besar (26,6%) dan memiliki pola pemakaian rendah dengan sebagian besar (79%) berstatus tidak aktif, sehingga cocok untuk program reaktivasi yang menawarkan insentif pemakaian. Segmen 0 dan 3 memiliki churn rendah. Segmen 0 terdiri dari pelanggan kontrak dengan pemakaian tertinggi, sehingga layak dipertahankan dengan program loyalitas. Segmen 3 adalah kelompok terbesar dan stabil, cukup dipantau melalui keluhan.')
P('Rekomendasi per segmen yang diusulkan adalah sebagai berikut. Segmen 1 dan 2 menjadi prioritas utama dengan tindakan reaktivasi dan pemeriksaan status layanan. Segmen 0 dipertahankan melalui program loyalitas pelanggan kontrak. Segmen 3 dipantau dengan pengukuran keluhan secara berkala. Rekomendasi ini bersifat usulan berdasarkan pola data, dan efektivitasnya perlu diuji melalui eksperimen terkontrol pada operator yang bersangkutan.')
H2('5.1 Keterbatasan')
for t in [
 'Dataset berasal dari satu operator di Iran dan satu periode 12 bulan. Hasil tidak dapat digeneralisasi ke operator atau wilayah lain, termasuk Indonesia.',
 'Dataset tidak memuat ID pelanggan, sehingga penghapusan duplikat bergantung pada asumsi bahwa baris identik merupakan salinan. Uji sensitivitas menunjukkan bahwa keputusan ini memengaruhi angka evaluasi.',
 'Dataset tidak memuat alasan churn, sehingga penelitian ini tidak menjawab hubungan sebab-akibat maupun dampak program retensi.',
 'Evaluasi menggunakan satu pembagian data latih dan uji. Perbedaan performa antara Random Forest dan Logistic Regression konsisten pada validasi silang dan data uji, tetapi uji signifikansi statistik dan pengulangan pembagian data belum dilakukan.',
 'Ambang keputusan 0,5 dipakai tanpa optimasi. Pemilihan ambang yang berbeda akan mengubah keseimbangan precision dan recall.',
 'Silhouette score pada K-Means berada di kisaran 0,27, yang menunjukkan struktur klaster yang sedang dan tidak tegas. Nama segmen merupakan label deskriptif dan bukan hasil algoritma.',
 'Koefisien Logistic Regression untuk variabel pemakaian tidak stabil karena multikolinearitas.',
]:
    d.add_paragraph(t, style='List Bullet')

# ---------- 6 ----------
H1('6. Kesimpulan')
P('Penelitian ini membandingkan Random Forest dan Logistic Regression untuk memprediksi churn pada 2.850 pelanggan telekomunikasi. Random Forest memperoleh F1-score kelas churn 0,863 dan ROC-AUC 0,981 pada data uji, lebih tinggi daripada Logistic Regression yang memperoleh 0,638 dan 0,925. Keluhan pelanggan, status keaktifan, dan frekuensi pemakaian merupakan fitur yang paling berkaitan dengan churn. Segmentasi K-Means dengan empat klaster memisahkan dua segmen dengan churn sekitar 43% sampai 52% dari dua segmen dengan churn sekitar 3%. Penelitian lanjutan dapat menguji ambang keputusan yang disesuaikan dengan biaya retensi, validasi pada data dari operator lain, dan eksperimen intervensi untuk mengukur dampak tindakan retensi secara langsung.')

# ---------- Daftar pustaka ----------
H1('Daftar Pustaka')
refs = [
 'Abdelhady, M. G., & Mohamed, K. A. (2025). Leveraging artificial intelligence for predictive customer churn modeling in telecommunications: A framework for enhanced customer relationship management. Scientific Reports, 15, Article 43826. https://doi.org/10.1038/s41598-025-30108-z',
 'Bilal, S. F., Almazroi, A. A., Bashir, S., Khan, F. H., & Almazroi, A. A. (2022). An ensemble based approach using a combination of clustering and classification algorithms to enhance customer churn prediction in telecom industry. PeerJ Computer Science, 8, e854. https://doi.org/10.7717/peerj-cs.854',
 'Breiman, L. (2001). Random forests. Machine Learning, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324',
 'Chang, V., Hall, K., Xu, Q. A., Amao, F. O., Ganatra, M. A., & Benson, V. (2024). Prediction of customer churn behavior in the telecommunication industry using machine learning models. Algorithms, 17(6), 231. https://doi.org/10.3390/a17060231',
 'Iranian Churn [Dataset]. (2020). UCI Machine Learning Repository. https://doi.org/10.24432/C5JW3Z',
 'Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems, 30, 4765–4774.',
 'MacQueen, J. (1967). Some methods for classification and analysis of multivariate observations. Proceedings of the Fifth Berkeley Symposium on Mathematical Statistics and Probability, 1, 281–297.',
 'Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. Journal of Machine Learning Research, 12, 2825–2830.',
 'Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics, 20, 53–65. https://doi.org/10.1016/0377-0427(87)90125-7',
 'Zerine, I., Islam, M. M., Khan, M. A. U., Chy, M. A. R., Saimon, A. S. M., Manik, M. M. T. G., & Wata, C. (2026). Explainable churn prediction in telecom with tabular ML: Five model benchmark and SHAP analysis. Discover Artificial Intelligence, 6, Article 263. https://doi.org/10.1007/s44163-026-00983-0',
]
for r in refs:
    p = d.add_paragraph(r); p.paragraph_format.left_indent = Inches(0.4); p.paragraph_format.first_line_indent = Inches(-0.4)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

out = '/home/claude/churn-uas/paper/Paper_Churn_Telekomunikasi.docx'
d.save(out); print('saved', out)
