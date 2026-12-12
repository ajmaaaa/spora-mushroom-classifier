# Spora

Spora adalah aplikasi edukasi untuk membandingkan bentuk jamur dalam 3D dan mencoba klasifikasi biner berdasarkan ciri morfologi. Aplikasi Android memuat model dan narasi secara lokal. Streamlit menyediakan galeri yang sama, formulir klasifikasi, dan grafik evaluasi.

## Jalankan

### Streamlit

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

### Pratinjau antarmuka Android tanpa APK

```sh
python -m http.server 8767 --bind 127.0.0.1
```

Buka `http://127.0.0.1:8767/preview-android.html` untuk melihat penampil 3D tanpa kamera. Ikon **Katalog** membuka 31 model: 10 pasangan pembanding dan 11 model tunggal. Ikon **Info** membuka deskripsi dan rujukan spesies. **Bandingkan** hanya tersedia untuk spesies yang memiliki pasangan dan membuka dua model atas-bawah pada layar vertikal.

### Android

Buka `android/` di Android Studio dengan SDK 37.1. Untuk APK debug khusus HP ARM64, jalankan `cd android && ./gradlew :app:assembleDebug -PsporaArm64=true`. Tanpa properti tersebut, Gradle membuat APK untuk semua arsitektur, termasuk emulator x86. Perangkat memerlukan Android 8.0 atau lebih baru serta WebView dengan dukungan WebGL untuk viewer interaktif.

Android langsung membuka kamera belakang. Jepret dan pilih **Cek foto** untuk menjalankan pengenal offline eksperimental yang dilatih pada 18 spesies. Jika dugaan melewati ambang, **Lihat model 3D** membuka spesies itu; jika tidak, Spora menampilkan **Belum bisa dikenali** dan katalog tetap tersedia untuk dipilih manual. Foto tidak disimpan ke galeri. Di layar HP vertikal, dua model pembanding ditampilkan atas-bawah.

## Eksperimen pembelajaran mesin

Random Forest menyeleksi fitur dari data latih. Tiga konfigurasi MLP dilatih menggunakan backpropagation. Konfigurasi dengan macro-F1 validasi tertinggi dievaluasi pada kelompok spesies terpisah dan dipakai di Streamlit. `shared/model.json` menyimpan bobot dan parameter preprocessing, sedangkan `shared/metrics.json` memuat metrik. Untuk mengulang eksperimen:

```sh
python -m pip install -r ml/requirements.txt
python ml/train.py
```

Data bersumber dari Wagner, Heider, dan Hattab (2021), [Secondary Mushroom, UCI Machine Learning Repository](https://doi.org/10.24432/C5FP5Q), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Artikel sumber](https://doi.org/10.1038/s41598-021-87602-3) menjelaskan pembuatan data simulasi. Aset 3D berasal dari koleksi proyek; rujukan pembanding dan informasi konsumsi tercantum di `shared/catalog.json` dan `shared/consumption.json`. Pustaka Three.js didistribusikan beserta lisensinya di `shared/vendor/`.

**Batas eksperimen tabular:** Random Forest + BPNN menerima ciri dari tabel dan tidak mengidentifikasi spesies. Kelas `p` pada dataset mencakup spesies beracun dan yang kelayakan konsumsinya tidak diketahui.

## Pengenal foto eksperimental Android

Pengenal foto adalah model terpisah dari eksperimen UCI. Skrip `ml/photo/dataset.py` menyusun sampel foto iNaturalist CC0/CC BY dengan atribusi, `ml/photo/train.py` melatih dan mengekspor model ONNX, dan `ml/photo/report.py` membuat Excel evaluasi. Gunakan `ml/photo/requirements.txt` di lingkungan Python terpisah. Ekstraktor MobileNetV2 berasal dari [ONNX Model Zoo](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet) (Apache 2.0). Data latih tidak dikemas dalam APK; hanya model dan ambang inferensi.

Baik prediksi tabular maupun dugaan dari foto tidak boleh digunakan untuk menentukan keamanan konsumsi jamur.
