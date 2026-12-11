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

Buka `http://127.0.0.1:8767/preview-android.html`. Android langsung membuka galeri dengan model 3D yang berputar otomatis. Ikon **Katalog** membuka pilihan pasangan dan filter ciri. Ikon **Info** membuka deskripsi dan rujukan spesies. Tombol **Bandingkan** membuka dua spesies berdampingan.

### Android

Buka `android/` di Android Studio dengan SDK 37.1. APK debug dapat dibuat dengan `cd android && ./gradlew :app:assembleDebug`. Perangkat memerlukan Android 8.0 atau lebih baru serta WebView dengan dukungan WebGL untuk viewer interaktif.

## Eksperimen pembelajaran mesin

Random Forest menyeleksi fitur dari data latih. Tiga konfigurasi MLP dilatih menggunakan backpropagation. Konfigurasi dengan macro-F1 validasi tertinggi dievaluasi pada kelompok spesies terpisah dan dipakai di Streamlit. `shared/model.json` menyimpan bobot dan parameter preprocessing, sedangkan `shared/metrics.json` memuat metrik. Untuk mengulang eksperimen:

```sh
python -m pip install -r ml/requirements.txt
python ml/train.py
```

Data bersumber dari Wagner, Heider, dan Hattab (2021), [Secondary Mushroom, UCI Machine Learning Repository](https://doi.org/10.24432/C5FP5Q), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Artikel sumber](https://doi.org/10.1038/s41598-021-87602-3) menjelaskan pembuatan data simulasi. Aset 3D berasal dari koleksi proyek; rujukan pembanding dan informasi konsumsi tercantum di `shared/catalog.json` dan `shared/consumption.json`. Pustaka Three.js didistribusikan beserta lisensinya di `shared/vendor/`.

**Batas penggunaan:** model menerima ciri tabular, bukan foto, dan tidak mengidentifikasi spesies. Kelas `p` pada dataset mencakup spesies beracun dan yang kelayakan konsumsinya tidak diketahui. Hasil aplikasi bukan dasar untuk mengonsumsi jamur liar.
