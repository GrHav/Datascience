# Proyek Akhir: Menyelesaikan Permasalahan Perusahaan Edutech

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah meluluskan banyak alumni dengan reputasi baik. Namun, cukup banyak mahasiswa yang tidak menyelesaikan pendidikannya (*dropout*). Dari 4.424 mahasiswa pada dataset, 1.421 (32,1%) berstatus Dropout, 2.209 (49,9%) Graduate, dan 794 (17,9%) masih Enrolled. Tingkat dropout yang tinggi merugikan mahasiswa dan institusi, sehingga Jaya Jaya Institut ingin mendeteksi mahasiswa berisiko dropout sedini mungkin agar dapat diberi bimbingan khusus, serta memiliki dashboard untuk memahami data dan memantau performa mahasiswa.

### Permasalahan Bisnis

1. Seberapa besar tingkat dropout dan pada kelompok mahasiswa mana dropout paling banyak terjadi?
2. Faktor apa saja yang berkaitan dengan dropout (finansial, akademik, demografi, program studi)?
3. Bagaimana mendeteksi mahasiswa yang berisiko dropout sedini mungkin agar dapat diberi bimbingan khusus?
4. Bagaimana institusi dapat memantau performa mahasiswa dan daftar mahasiswa yang perlu diprioritaskan secara berkelanjutan?

### Cakupan Proyek

**Tahapan yang dikerjakan:** data understanding (inspeksi data, EDA per tema, uji statistik), data preparation, business dashboard, modeling, evaluation, dan deployment prototype.

**Tools:** Python (pandas, scikit-learn, scipy, matplotlib, seaborn), Looker Studio (dashboard), Streamlit dan Streamlit Community Cloud (prototype).

**Deliverable:** `notebook.ipynb`, dataset dashboard (`data/students_dashboard.csv`), business dashboard, model (`model/dropout_pipeline.joblib`), prototype Streamlit (`app.py`), dan rekomendasi action items.

**Batasan:**
- Mahasiswa berstatus **Enrolled tidak digunakan untuk melatih maupun menguji model**, karena hasil akhirnya belum diketahui. Mereka diprediksi sebagai data masa depan.
- Model dipakai pada **akhir semester 1**: hanya memakai data pendaftaran, finansial, dan hasil semester 1 (tidak memakai data semester 2).
- Target model: Dropout vs Graduate. Proporsi dropout pada seluruh dokumen ini dihitung sebagai Dropout ÷ (Dropout + Graduate) = 39,1%, kecuali disebut lain.
- Hubungan antar faktor dan dropout bersifat asosiasi, bukan sebab-akibat.

### Persiapan

**Sumber data:** [Students' Performance - Dicoding](https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/README.md) (4.424 mahasiswa, 36 fitur, dan kolom `Status`). Salinannya ada di `data/data.csv`.

**Struktur folder:**
```
submission
├── data/
│   ├── data.csv                      # dataset asli
│   └── students_dashboard.csv        # dataset untuk dashboard (label terbaca + skor risiko)
├── model/
│   ├── dropout_pipeline.joblib       # pipeline model (preprocessing + classifier)
│   └── metadata.json                 # daftar fitur, threshold, metrik
├── notebook.ipynb
├── app.py
├── README.md
├── requirements.txt
└── robertvarian_dicoding-dashboard-1.png, robertvarian_dicoding-dashboard-2.png
```

**Setup environment:**
```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Business Dashboard

Dashboard **Monitoring Performa dan Risiko Dropout Mahasiswa - Jaya Jaya Institut** dibuat dengan Looker Studio dari `data/students_dashboard.csv`. Tujuannya membantu institusi (1) memantau komposisi status dan performa mahasiswa, (2) melihat kelompok dengan proporsi dropout tinggi, dan (3) menemukan mahasiswa Enrolled yang perlu diprioritaskan.

- **Link dashboard:** https://datastudio.google.com/reporting/b5d8f866-d557-4f5d-a956-53b5ab9f2848

![Dashboard halaman 1](robertvarian_dicoding-dashboard-1.png)
![Dashboard halaman 2](robertvarian_dicoding-dashboard-2.png)

**Cara membaca.** "Proporsi dropout" pada grafik adalah Dropout ÷ (Dropout + Graduate); mahasiswa Enrolled tidak dihitung karena hasil akhirnya belum diketahui. Garis atau label *n* pada kategori menunjukkan jumlah mahasiswa berstatus final di kategori tersebut, sehingga kategori kecil dibaca dengan hati-hati. Seluruh angka di bawah adalah kondisi tanpa filter.

### Halaman 1: Ringkasan dan Faktor Dropout

| Komponen | Isi | Insight utama |
|---|---|---|
| KPI | Total mahasiswa, jumlah Dropout, proporsi dropout, rata-rata *pass rate* MK, dan jumlah mahasiswa risiko Tinggi | 4.424 mahasiswa; 1.421 Dropout; proporsi dropout **39,1%**; rata-rata pass rate MK 70,8%; 1.449 mahasiswa risiko Tinggi |
| Komposisi status (donut) | Jumlah dan proporsi Graduate, Dropout, Enrolled | 2.209 Graduate (49,9%), 1.421 Dropout (32,1%), 794 Enrolled (17,9%) |
| Proporsi dropout per program studi | 17 program studi, diurutkan | Tertinggi: Informatics Engineering (86,8%, n=106), Equinculture (65,0%, n=120), Management (evening) (63,6%, n=214). Terendah: Nursing (17,7%, n=666), Social Service (20,8%, n=313), Communication Design (27,7%, n=184) |
| Proporsi dropout per jalur pendaftaran | 18 jalur pendaftaran | Tertinggi: Over 23 years old (65,5%, n=664), Holders of other higher courses (64,4%, n=132). Terendah: 1st phase - general contingent (24,5%, n=1408) |
| Status SPP | SPP menunggak vs lunas | **94,0%** (n=486) vs 30,7% (n=3144) |
| Beasiswa | Penerima vs bukan | 13,8% (n=969) vs 48,4% (n=2661) |
| Status debitur | Debitur vs bukan | 75,5% (n=413) vs 34,5% (n=3217) |
| Jenis kelamin | Laki-laki vs perempuan | 56,1% (n=1249) vs 30,2% (n=2381) |
| Waktu kuliah | Kelas malam vs siang | 50,7% (n=408) vs 37,7% (n=3222) |
| Displaced | Ya vs tidak | 33,6% vs 45,9% |
| Kelompok usia saat mendaftar | <=19, 20-22, 23-25, 26-30, >30 tahun | Naik dari 25,2% (<=19) menjadi 70,2% (26-30) |
| Rata-rata MK lulus per status | Semester 1 dan 2 | Semester 1: Dropout 2,55, Enrolled 4,32, Graduate 6,23. Semester 2: 1,94, 4,06, 6,18 |
| Proporsi dropout menurut jumlah MK lulus di semester 1 | 0, 1-2, 3-4, 5-6, >=7 MK | 0 MK: 88,1%; 1-2 MK: 96,7%; 5-6 MK: 16,8%; >=7 MK: 11,7% |
| Filter | Program studi, waktu kuliah, jenis kelamin, kelompok usia | Menyaring seluruh grafik |

### Halaman 2: Risiko Dropout dan Daftar Prioritas

| Komponen | Isi | Insight utama |
|---|---|---|
| Jumlah mahasiswa per tingkat risiko (per status) | Rendah, Sedang, Tinggi | Rendah 2.128, Sedang 847, Tinggi 1.449 mahasiswa |
| Proporsi dropout aktual per tingkat risiko | Hanya mahasiswa berstatus final | Rendah 7,1%, Sedang 36,3%, Tinggi 93,5%, sehingga skor risiko memisahkan kelompok dengan baik |
| Proporsi dropout aktual vs rata-rata skor risiko per program studi | Dibandingkan berdampingan, hanya status final | Korelasi antar program studi 0,99: program studi dengan dropout aktual tinggi juga memiliki skor risiko rata-rata tinggi |
| Mahasiswa Enrolled per tingkat risiko | Prediksi model untuk Enrolled | Rendah 216, Sedang 285, Tinggi 293 |
| Daftar prioritas (watchlist) | Enrolled dengan risiko Tinggi, diurutkan menurut skor | 293 mahasiswa; 20 teratas ditampilkan |

Skor risiko untuk mahasiswa berstatus final dihitung dengan prediksi *out-of-fold* (5-fold), sedangkan skor Enrolled berasal dari model yang disimpan. Tingkat risiko: Rendah (skor < 0,21), Sedang (0,21 sampai < 0,60), Tinggi (>= 0,60).

## Menjalankan Sistem Machine Learning

### Model Machine Learning

**Model terpilih:** `Logistic Regression` dalam satu `Pipeline` (One-Hot Encoding untuk fitur nominal, scaling untuk fitur numerik, lalu classifier), disimpan di `model/dropout_pipeline.joblib`. Model dilatih **hanya pada mahasiswa Dropout dan Graduate** (2.904 mahasiswa latih, 726 mahasiswa uji, split stratified 80/20); mahasiswa Enrolled diprediksi sebagai data masa depan.

**Fitur model (15):** Course, Application_mode, Marital_status, Tuition_fees_up_to_date, Scholarship_holder, Debtor, Gender, Displaced, Daytime_evening_attendance, Age_at_enrollment, Admission_grade, serta MK diambil, dievaluasi, lulus, dan nilai rata-rata semester 1. Daftar yang sama dipakai sebagai isian form pada prototype.

**Titik waktu penggunaan:** akhir semester 1. Menambah fitur semester 2 hanya menaikkan PR-AUC validasi silang dari 0,926 menjadi 0,945, sedangkan model baru bisa dipakai setahun kemudian, sehingga fitur semester 2 tidak dipakai.

**Alasan pemilihan model.** Perbandingan 5-fold cross-validation pada data latih (PR-AUC rata-rata, setelah tuning dengan `GridSearchCV` berskor *average precision*):

| Model | PR-AUC CV (rata-rata ± std) |
|---|---|
| Dummy (baseline, tebak proporsi kelas) | 0,392 |
| Logistic Regression | 0,926 ± 0,004 |
| Random Forest | 0,926 ± 0,008 |
| Gradient Boosting | 0,927 ± 0,006 |

Ketiga model berkinerja hampir sama (selisih di bawah satu standard error). Dengan aturan *one-standard-error*, dipilih model paling sederhana yang masih setara, yaitu **Logistic Regression**: mudah dijelaskan kepada pihak akademik, cepat, dan ringan untuk prototype.

**Ambang keputusan (threshold) = 0,21.** Dipilih dari prediksi *out-of-fold* data latih sebagai ambang tertinggi yang masih menjaga recall Dropout minimal 0,90, karena melewatkan calon dropout lebih merugikan daripada memberi bimbingan ekstra. Ambang tidak ditentukan dari data uji.

### Hasil Evaluasi

Hasil pada **data uji** (726 mahasiswa, 284 Dropout, proporsi kelas asli), kelas Dropout, ambang 0,21. Angka sama persis dengan output terakhir `notebook.ipynb`:

| Metrik (kelas Dropout) | Data uji | Data latih |
|---|---|---|
| Recall | 0,933 | 0,913 |
| Precision | 0,707 | 0,750 |
| F1 | 0,804 | 0,823 |
| ROC-AUC | 0,948 | 0,938 |
| PR-AUC | 0,945 | 0,934 |
| Accuracy | 0,822 | 0,846 |

Confusion matrix data uji: TN 332, FP 110, FN 19, TP 265.

**Arti bagi institusi.** Model menemukan sekitar **9,3 dari 10** mahasiswa yang benar-benar dropout (recall). Dari 10 mahasiswa yang ditandai berisiko, sekitar **7,1** memang dropout (precision); sisanya adalah *false positive* yang akhirnya lulus dan hanya menerima bimbingan yang kurang dibutuhkan. Perbedaan metrik data latih dan data uji kecil, sehingga tidak ada indikasi *overfitting* yang berarti. Skor dipakai sebagai **daftar prioritas bimbingan, bukan keputusan otomatis**.

**Fitur yang paling berkontribusi pada prediksi** (permutation importance): `Curricular_units_1st_sem_approved`, `Curricular_units_1st_sem_enrolled`, `Tuition_fees_up_to_date`, `Course`, `Curricular_units_1st_sem_grade`. Ini menunjukkan kontribusi pada prediksi, bukan penyebab dropout.

**Prediksi mahasiswa Enrolled** (tidak ada metrik karena hasil akhir belum diketahui): dari 794 mahasiswa Enrolled, **578** diprediksi berisiko (skor >= 0,21) dan **293** berisiko Tinggi (skor >= 0,60), yang menjadi prioritas pertama bimbingan.

**Batasan model.** (1) Data uji berukuran terbatas (726 mahasiswa), sehingga metrik memiliki ketidakpastian. (2) Prediksi Enrolled tidak dapat dievaluasi. (3) Model disimpan dari pelatihan pada 80% data berlabel (tidak dilatih ulang pada seluruh data) agar metrik di atas identik dengan model yang dipakai. (4) Data berasal dari satu institusi dan periode tertentu; model perlu dievaluasi ulang secara berkala.

### Menjalankan Prototype

Prototype Streamlit memiliki tiga tab: **Prediksi Individu** (form 15 isian sesuai fitur model), **Prediksi Massal (CSV)**, dan **Tentang Model**.

**Secara lokal:**
```
pip install -r requirements.txt
streamlit run app.py
```
Aplikasi terbuka di `http://localhost:8501`.

**Streamlit Community Cloud:**
1. Unggah isi folder ini ke repository GitHub publik (pastikan `app.py`, `requirements.txt`, dan folder `model/` ikut).
2. Buka https://share.streamlit.io, pilih **New app**, pilih repository dan branch, isi file utama `app.py`, lalu **Deploy**.

**Link prototype:** https://datascience-6a3l6vecmz63sc796mqpna.streamlit.app/

**Menjalankan ulang notebook:** buka `notebook.ipynb`, pilih Restart & Run All. Notebook membuat ulang model, `data/students_dashboard.csv`, dan `requirements.txt`.

## Conclusion

Jawaban atas permasalahan bisnis:

1. **Besar masalah.** Dari 3.630 mahasiswa berstatus final, **39,1%** dropout (1.421 orang). Jika Enrolled ikut dihitung sebagai pembagi, dropout mencapai 32,1% dari seluruh 4.424 mahasiswa. Dropout terkonsentrasi pada program studi tertentu: Informatics Engineering (86,8%, n=106), Equinculture (65,0%, n=120), Management (evening) (63,6%, n=214).
2. **Faktor yang berkaitan dengan dropout** (uji chi-square dan Mann-Whitney pada notebook, semuanya asosiasi): (a) **performa semester 1**: mahasiswa yang lulus 0 MK di semester 1 memiliki proporsi dropout 88,1% dibanding 16,8% pada yang lulus 5-6 MK; (b) **finansial**: SPP menunggak 94,0% vs lunas 30,7%, debitur 75,5% vs 34,5%, penerima beasiswa 13,8% vs 48,4%; (c) **pendaftaran**: program studi dan jalur pendaftaran; (d) **demografi**: laki-laki 56,1% vs perempuan 30,2%, kelas malam 50,7% vs siang 37,7%, dan usia 26-30 tahun 70,2% vs <=19 tahun 25,2%.
3. **Profil mahasiswa dengan risiko tertinggi:** SPP menunggak dan lulus paling banyak 2 MK di semester 1 (proporsi dropout 98,9%, n=270), berbeda jauh dengan mahasiswa SPP lunas yang lulus 5 MK atau lebih (11,7%, n=2188). Mahasiswa laki-laki, usia lebih tua, dan kelas malam juga lebih berisiko.
4. **Deteksi dini.** Model `Logistic Regression` pada akhir semester 1 mencapai recall Dropout 0,933, precision 0,707, ROC-AUC 0,948, dan PR-AUC 0,945 pada data uji, sehingga dapat dipakai sebagai alat penyaringan awal untuk program pendampingan. Dari 794 mahasiswa Enrolled, 293 berisiko Tinggi dan menjadi prioritas bimbingan. Prototype Streamlit memungkinkan staf memeriksa satu mahasiswa atau mengunggah daftar mahasiswa untuk mendapatkan skor risiko.
5. **Pemantauan.** Dashboard menampilkan komposisi status, proporsi dropout per faktor, performa MK, distribusi tingkat risiko, dan daftar prioritas. Proporsi dropout aktual per tingkat risiko pada mahasiswa berstatus final adalah 7,1% (Rendah), 36,3% (Sedang), dan 93,5% (Tinggi).

### Rekomendasi Action Items

- **Sistem peringatan dini setiap akhir semester 1.** Jalankan model pada seluruh mahasiswa semester 1; mahasiswa berisiko Tinggi masuk daftar pendampingan dosen wali atau konselor dalam 2 minggu. Mulai dari 293 mahasiswa Enrolled berisiko Tinggi saat ini.
- **Intervensi finansial lebih awal.** SPP menunggak berasosiasi dengan proporsi dropout 94,0%. Tawarkan cicilan, keringanan, atau beasiswa begitu terjadi keterlambatan pertama, bukan setelah menumpuk.
- **Perluas beasiswa berbasis kebutuhan** untuk debitur dan mahasiswa yang menunggak tetapi masih memiliki capaian akademik wajar (penerima beasiswa dropout 13,8% vs 48,4%).
- **Dukungan akademik semester 1.** Sediakan matrikulasi, tutor sebaya, dan remedial; prioritaskan mahasiswa yang lulus kurang dari separuh MK di semester pertama.
- **Evaluasi program studi dan jalur pendaftaran berproporsi dropout tinggi** (Informatics Engineering (86,8%, n=106), Equinculture (65,0%, n=120), Management (evening) (63,6%, n=214)) bersama kepala program: beban studi, kurikulum, dan dukungan orientasi.
- **Layanan fleksibel untuk mahasiswa kelas malam dan mahasiswa dewasa**: jadwal luwes, konseling di luar jam kerja, dan materi daring.
- **Pantau dashboard setiap bulan dan tetapkan target**, misalnya menurunkan proporsi dropout dari 39,1% ke di bawah 30% dalam 2 tahun.
- **Catat intervensi dan hasilnya, lalu latih ulang model secara berkala.** Gunakan skor hanya sebagai alat bantu pendampingan, bukan dasar sanksi.
