# Spora — Klasifikasi Jamur (PjBL Machine Learning)

**Spora** adalah proyek **Project-Based Learning (PjBL) Mata Kuliah Machine Learning** (Dosen Pengampu: **Nurfalinda, S.T., M.Cs.**) yang menerapkan **Random Forest + Backpropagation Neural Network (MLP/BPNN)** untuk klasifikasi biner kelayakan konsumsi jamur berbasis ciri morfologi tabular (**UCI Secondary Mushroom Dataset**), dilengkapi aplikasi **Android APK (Plan A)** (Klasifikasi Ciri UCI + Evaluasi + Kamera Pengenal Foto 18 Spesies + Galeri 3D interaktif) serta dashboard **Streamlit (Plan B)**.

---

## Struktur Folder Pertahapan PjBL Machine Learning

| Folder | Tahap | Isi Utama |
|---|---|---|
| [`01_research/`](01_research/) | Riset & Teori | Analisis audit PjBL, roadmap proyek, landasan teori mendalam + rumus inti, dan daftar pustaka APA terverifikasi |
| [`02_dataset/`](02_dataset/) | Dataset & Data Dictionary | Kamus lengkap 21 kolom `secondary_data.csv` + `primary_data.csv`, metadata UCI, lisensi CC BY 4.0, tanggal akses, dan pernyataan kepatuhan UU PDP |
| [`03_eda_preprocessing/`](03_eda_preprocessing/) | EDA & Pra-pemrosesan | [`01_eda_dan_preprocessing.ipynb`](03_eda_preprocessing/01_eda_dan_preprocessing.ipynb), ringkasan JSON, dan 5 grafik EDA 300 DPI |
| [`04_modeling_tuning/`](04_modeling_tuning/) | Pemodelan & Tuning | [`02_pemodelan_dan_tuning.ipynb`](04_modeling_tuning/02_pemodelan_dan_tuning.ipynb) (uji ablasi fitur, baseline ML, `GridSearchCV` + `StratifiedGroupKFold`, BPNN *from scratch* NumPy), artefak `.joblib`/CSV, dan 5 grafik |
| [`05_evaluasi_analisis/`](05_evaluasi_analisis/) | Evaluasi & Error Analysis | [`03_evaluasi_dan_error_analysis.ipynb`](05_evaluasi_analisis/03_evaluasi_dan_error_analysis.ipynb) (Train vs CV vs Test 26 spesies, Confusion Matrix, ROC/PR Curve, Threshold Tuning, Error Analysis per spesies, ekspor ke `shared/`), dan 6 grafik |
| [`06_laporan_ppt/`](06_laporan_ppt/) | Pelaporan & Presentasi | Laporan proyek PjBL lengkap (DOCX), materi presentasi, dan lampiran resmi |
| `android/` & `shared/` | Aplikasi Android (Plan A) | Aplikasi APK Android offline: Kamera pengenal foto (`MobileNetV2 + BPNN 128`), **Klasifikasi Ciri UCI & Evaluasi (BPNN offline)**, dan Galeri 31 model 3D |
| `streamlit_app.py` | Aplikasi Web (Plan B) | Dashboard Streamlit interaktif yang membaca langsung `shared/model.json` dan `shared/metrics.json` yang sama |

---

## Cara Menjalankan & Mereproduksi Eksperimen

### 1. Siapkan Lingkungan Python

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Reproduksi Seluruh Pipeline ML (Berurutan, `RANDOM_STATE = 42`)

Jalankan ketiga notebook berikut dari awal sampai akhir (*Restart & Run All*):
1. `03_eda_preprocessing/01_eda_dan_preprocessing.ipynb`
2. `04_modeling_tuning/02_pemodelan_dan_tuning.ipynb`
3. `05_evaluasi_analisis/03_evaluasi_dan_error_analysis.ipynb` (otomatis memperbarui `shared/model.json` & `shared/metrics.json`)

*(Skrip pelatihan versi awal tetap tersedia di `ml/train.py` untuk referensi historis.)*

### 3. Plan A — Aplikasi Android (APK) & Pratinjau Tanpa HP

- **Pratinjau cepat antarmuka Android di browser (termasuk tombol Ciri UCI & Galeri 3D):**
  ```sh
  python -m http.server 8767 --bind 127.0.0.1
  ```
  Buka `http://127.0.0.1:8767/preview-android.html`. Tekan tombol **Ciri UCI** untuk membuka formulir klasifikasi BPNN offline & ringkasan evaluasi model, atau ikon **Katalog** untuk membuka 31 model 3D.
- **Build APK Android:**
  Buka `android/` di Android Studio (SDK 37.1) atau jalankan:
  ```sh
  cd android && ./gradlew :app:assembleDebug -PsporaArm64=true
  ```
  Gradle otomatis menyalin seluruh isi `shared/` (model BPNN UCI, model ONNX foto, dan 31 aset 3D) ke dalam aset offline APK.

### 4. Plan B — Aplikasi Web Streamlit

```sh
python -m streamlit run streamlit_app.py
```

---

## Sumber Data, Lisensi & Peringatan Keselamatan

- **Model Inti Tabular:** Wagner, Heider, & Hattab (2021), [Secondary Mushroom, UCI Machine Learning Repository](https://doi.org/10.24432/C5FP5Q), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Artikel sumber](https://doi.org/10.1038/s41598-021-87602-3).
- **Model Foto Eksperimental Android (Terpisah):** 3.125 foto [iNaturalist Open Data](https://registry.opendata.aws/inaturalist-open-data/) (781 CC0 + 2.344 CC BY 4.0) + backbone [ONNX Model Zoo MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet) (Apache 2.0).
- **Etika & Keselamatan:** Tidak memuat data pribadi (patuh UU No. 27 Tahun 2022 tentang PDP). **Baik prediksi tabular maupun dugaan dari foto tidak boleh digunakan untuk menentukan keamanan konsumsi jamur liar.**
