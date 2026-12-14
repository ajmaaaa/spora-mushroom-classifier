# Data Mentah Proyek Spora

Folder ini memisahkan **dua dataset mentah** yang dipakai dalam proyek **Spora** beserta status penyimpanannya di GitHub:

| Subfolder | Dataset | Dipakai untuk | Ukuran | Status di GitHub |
|---|---|---|---:|---|
| [`tabular_uci/`](tabular_uci/) | **UCI Secondary Mushroom** (`primary_data.csv` & `secondary_data.csv`) | Model utama studi kasus (**Random Forest + BPNN**, Streamlit & Laporan BAB I–V) | ~2,8 MB | **Dilampirkan langsung** di repo ini |
| [`foto_inaturalist/`](foto_inaturalist/) | **iNaturalist Open Data** (3.125 foto JPG) + backbone **MobileNetV2 ONNX** | Model tambahan pengenal foto kamera Android (**MobileNetV2 + BPNN 128**) | ~150–300 MB (foto) + ~14 MB (backbone) | **Tidak di-push** karena terlalu besar untuk Git; lihat [`PANDUAN_DOWNLOAD.md`](PANDUAN_DOWNLOAD.md) dan [`foto_inaturalist/README.md`](foto_inaturalist/README.md) |

## Panduan & Ringkasan Fitur

- **[`PANDUAN_DOWNLOAD.md`](PANDUAN_DOWNLOAD.md)** — ringkasan seluruh tautan unduh dan perintah lengkap (Linux/macOS & Windows) untuk kedua dataset mentah.
- **[`fitur.txt`](fitur.txt)** — ringkasan jumlah dan daftar fitur pengelolaan data (tabular UCI: 20 asal → 13 kandidat → 7 terpilih → 43 dimensi input BPNN; foto Android: 1.280 fitur embedding MobileNetV2).

## Catatan

- Arsip asli UCI tetap disimpan di [`../data/secondary_mushroom.zip`](../data/secondary_mushroom.zip) agar skrip pelatihan [`../ml/train.py`](../ml/train.py) berjalan tanpa perlu mengubah path.
- File CSV di [`tabular_uci/`](tabular_uci/) merupakan hasil ekstraksi langsung dari arsip asli tersebut tanpa modifikasi isi.
- Untuk daftar lengkap URL, lisensi, dan kredit 3.125 foto iNaturalist, lihat [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json).
