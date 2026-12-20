# Proyek Akhir: Menyelesaikan Permasalahan Jaya Jaya Institut

- Nama: Robert Varian
- Email: robertvarian7@gmail.com
- Id Dicoding: robertvarian

## Business Understanding

Jaya Jaya Institut sudah berdiri sejak tahun 2000 dan lulusannya punya reputasi yang baik. Tetapi jumlah mahasiswa yang dropout masih banyak. Institusi ingin tahu sedini mungkin siapa yang berisiko dropout supaya bisa diberi bimbingan khusus, dan ingin punya dashboard untuk memantau performa mahasiswa.

### Permasalahan Bisnis
1. Seberapa besar tingkat dropout, dan di kelompok mana paling banyak?
2. Faktor apa yang paling berkaitan dengan dropout?
3. Bagaimana cara mendeteksi mahasiswa berisiko dropout sejak dini?
4. Bagaimana cara memantau performa mahasiswa secara rutin?

### Cakupan Proyek
- Analisis data: `notebook.ipynb`
- Model prediksi dropout (Random Forest): folder `model/`
- Prototype Streamlit: `app.py`
- Dashboard Looker Studio: data ada di folder `dashboard/`
- Rekomendasi action items: di bagian bawah file ini

### Persiapan

Sumber data: [Students' Performance - Dicoding](https://github.com/dicodingacademy/dicoding_dataset/blob/main/students_performance/README.md), berisi 4.424 mahasiswa, 36 fitur, dan kolom `Status` (Graduate, Enrolled, Dropout). Salinannya ada di `data/data.csv`.

Setup environment:
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Struktur Direktori
```
submission
├── data/data.csv
├── dashboard/
│   ├── dashboard_data.csv
│   └── PANDUAN_LOOKER_STUDIO.md
├── model/
│   ├── model.joblib
│   └── metadata.json
├── notebook.ipynb
├── app.py
├── README.md
├── requirements.txt
├── robertvarian-dashboard-page1.png
└── robertvarian-dashboard-page2.png     (screenshot dashboard, ditambahkan sendiri)
```

## Ringkasan Hasil Analisis

| Temuan | Angka |
|---|---|
| Dropout rate institusi | 32,1% (1.421 dari 4.424) |
| Dropout bila SPP menunggak vs lunas | sekitar 87% vs 25% |
| Dropout penerima beasiswa vs bukan | sekitar 12% vs 39% |
| Dropout laki-laki vs perempuan | sekitar 45% vs 25% |
| Dropout kelas malam vs siang | sekitar 43% vs 31% |
| Rata-rata mata kuliah lulus semester 2 (Dropout vs Graduate) | sekitar 1,9 vs 6,2 |
| Program studi dropout tertinggi | Equinculture (55%), Informatics Engineering (54%), Management evening (51%) |
| Program studi dropout terendah | Nursing (15%), Social Service (18%) |

## Model Machine Learning

- Target: Dropout (1) dan bukan Dropout (0, yaitu Graduate dan Enrolled).
- Algoritma: Random Forest. Saya membandingkannya dengan Logistic Regression dan Gradient Boosting, lalu di-tuning dengan RandomizedSearchCV.
- Threshold: 0,29. Dipilih dengan memaksimalkan F2-score (recall diutamakan) pada prediksi out-of-fold data train.
- Hasil pada data test (20%):

| Metrik (kelas Dropout) | Nilai |
|---|---|
| ROC-AUC | 0,93 |
| Recall | 0,91 |
| Precision | 0,67 |
| F1 | 0,77 |
| Akurasi | 0,82 |

- Fitur terpenting: jumlah mata kuliah lulus semester 2, status SPP, nilai rata-rata semester 2, dan jumlah mata kuliah lulus semester 1.

## Dashboard

Dashboard dibuat dengan Looker Studio memakai `dashboard/dashboard_data.csv`. 

- Link dashboard: https://datastudio.google.com/reporting/b5d8f866-d557-4f5d-a956-53b5ab9f2848
- Screenshot: `robertvarian-dashboard-page1.png`,  `robertvarian-dashboard-page2.png`

Dashboard terdiri dari 2 halaman:
- Halaman 1 (monitoring performa dan faktor dropout): total mahasiswa (4.424), jumlah dropout (1.421), dropout rate (32,1%), rata-rata pass rate mata kuliah, komposisi status, dropout rate per program studi, status SPP, beasiswa, debitur, jenis kelamin, kelas siang/malam, perantau, kelompok usia, dan rata-rata mata kuliah lulus per status. Ada filter program studi, status, gender, kelas, dan usia.
- Halaman 2 (hasil model dan watchlist): jumlah mahasiswa per tingkat risiko (Rendah 2.581, Sedang 686, Tinggi 1.157), dropout aktual per tingkat risiko (sekitar 7%, 33%, 88%), confusion matrix (TP 1.245, FP 631, FN 176, TN 2.372), recall dan precision model, serta daftar mahasiswa berisiko tinggi yang masih aktif.

Catatan: metrik model di README dan notebook (recall 0,91 dan ROC-AUC 0,93) dihitung pada 20% data test. Dashboard memakai prediksi out-of-fold seluruh data (recall sekitar 0,88, precision sekitar 0,66, ROC-AUC sekitar 0,92). Model dan threshold-nya sama (0,29), hanya data yang dihitung yang berbeda.

## Menjalankan Prototype Sistem Machine Learning

### Secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```
Aplikasi terbuka di `http://localhost:8501`. Ada 3 tab: Prediksi Individu, Prediksi Massal (CSV), dan Tentang Model.

### Streamlit Community Cloud
1. Unggah isi folder ini ke repository GitHub publik. Pastikan `app.py`, `requirements.txt`, dan folder `model/` ikut.
2. Buka https://share.streamlit.io, pilih New app, pilih repo dan branch, isi file utama `app.py`, lalu Deploy.
3. Link prototype: https://datascience-6a3l6vecmz63sc796mqpna.streamlit.app/

### Menjalankan ulang notebook
```bash
jupyter notebook notebook.ipynb
```
Jalankan semua sel. Model dan data dashboard akan dibuat ulang.

## Conclusion

Sekitar 1 dari 3 mahasiswa Jaya Jaya Institut dropout. Dropout paling berkaitan dengan performa akademik di semester awal (jumlah mata kuliah yang lulus), masalah keuangan (SPP menunggak, debitur, tanpa beasiswa), usia yang lebih tua, jenis kelamin laki-laki, kelas malam, dan program studi tertentu.

Model Random Forest bisa mendeteksi sekitar 91% calon dropout (ROC-AUC 0,93). Konsekuensinya, sebagian peringatan adalah false alarm (precision 0,67). Skor risikonya juga masuk akal: kelompok risiko Rendah, Sedang, dan Tinggi punya dropout aktual sekitar 7%, 33%, dan 88%. Jadi model dan dashboard bisa dipakai untuk menentukan siapa yang didampingi lebih dulu, mulai dari akhir semester pertama.

Keterbatasan: deteksi paling awal baru bisa dilakukan setelah data semester 1 keluar. Skor hanya probabilitas, bukan vonis. Kelas Enrolled digabung ke bukan dropout karena status akhirnya belum diketahui.

## Rekomendasi Action Items

1. Buat sistem peringatan dini di akhir setiap semester. Jalankan model ke semua mahasiswa aktif, lalu mahasiswa dengan risiko Tinggi (60% ke atas) langsung masuk daftar pendampingan dosen wali atau konselor dalam 2 minggu.
2. Beri bantuan keuangan lebih awal. SPP menunggak adalah sinyal terkuat, jadi tawarkan cicilan, keringanan, atau beasiswa begitu ada keterlambatan pertama, jangan menunggu menumpuk.
3. Perbanyak beasiswa berdasarkan kebutuhan untuk debitur dan mahasiswa yang menunggak tetapi nilainya masih wajar.
4. Beri dukungan akademik di semester 1 dan 2, misalnya matrikulasi, tutor sebaya, dan remedial. Prioritaskan mahasiswa yang lulus kurang dari 50% mata kuliah di semester 1.
5. Beri perhatian khusus pada program studi dengan dropout tinggi (Equinculture, Informatics Engineering, Management evening, Agronomy). Evaluasi kurikulum, beban studi, dan cara mengajar bersama kepala program.
6. Sediakan layanan yang fleksibel untuk mahasiswa kelas malam dan mahasiswa yang lebih tua, seperti jadwal yang lebih luwes, konseling di luar jam kerja, dan materi daring.
7. Pantau dashboard setiap bulan (dropout rate per program studi, rasio kelulusan mata kuliah, jumlah mahasiswa risiko tinggi). Tetapkan target, misalnya menurunkan dropout rate dari 32% ke di bawah 25% dalam 2 tahun.
8. Catat intervensi yang diberikan dan hasilnya, latih ulang model tiap tahun, dan pakai skor hanya untuk membantu pendampingan, bukan untuk sanksi.
