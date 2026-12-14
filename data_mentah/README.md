# Data Mentah Proyek Spora

Folder ini memisahkan **dua dataset mentah** yang dipakai dalam proyek **Spora** beserta status penyimpanannya di GitHub:

| Subfolder | Dataset | Dipakai untuk | Ukuran | Status di GitHub |
|---|---|---|---:|---|
| [`tabular_uci/`](tabular_uci/) | **UCI Secondary Mushroom** (`primary_data.csv` & `secondary_data.csv`) | Model utama PjBL Machine Learning (**Random Forest + BPNN**, APK Android & Streamlit) | ~2,8 MB | **Dilampirkan langsung** di repo ini |
| [`foto_inaturalist/`](foto_inaturalist/) | **iNaturalist Open Data** (3.125 foto JPG) + backbone **MobileNetV2 ONNX** | Model tambahan pengenal foto kamera Android (**MobileNetV2 + BPNN 128**) | ~150–300 MB (foto) + ~14 MB (backbone) | **Tidak di-push** karena terlalu besar untuk Git; lihat [`PANDUAN_DOWNLOAD.md`](PANDUAN_DOWNLOAD.md) dan [`foto_inaturalist/README.md`](foto_inaturalist/README.md) |

## Panduan & Kamus Fitur

- **[`PANDUAN_DOWNLOAD.md`](PANDUAN_DOWNLOAD.md)** — ringkasan seluruh tautan unduh dan perintah lengkap (Linux/macOS & Windows) untuk kedua dataset mentah.
- **[`../02_dataset/Data_Dictionary_UCI_Secondary_Mushroom.md`](../02_dataset/Data_Dictionary_UCI_Secondary_Mushroom.md)** — kamus lengkap 21 kolom `secondary_data.csv`, struktur 173 spesies `primary_data.csv`, dan pernyataan kepatuhan UU PDP.

## Catatan

- Arsip asli UCI tetap disimpan di [`../data/secondary_mushroom.zip`](../data/secondary_mushroom.zip) yang dibaca langsung oleh ketiga notebook pada `03_eda_preprocessing/`, `04_modeling_tuning/`, dan `05_evaluasi_analisis/`.
- File CSV di [`tabular_uci/`](tabular_uci/) merupakan hasil ekstraksi langsung dari arsip asli tersebut tanpa modifikasi isi.
- Untuk daftar lengkap URL, lisensi, dan kredit 3.125 foto iNaturalist, lihat [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json).
