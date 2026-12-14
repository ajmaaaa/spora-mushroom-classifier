# Data Mentah Tabular — UCI Secondary Mushroom

Dataset ini adalah **data mentah utama studi kasus** untuk eksperimen klasifikasi biner jamur (**Random Forest + BPNN**) pada notebook [`../../03_eda_preprocessing/01_eda_dan_preprocessing.ipynb`](../../03_eda_preprocessing/01_eda_dan_preprocessing.ipynb), [`../../04_modeling_tuning/02_pemodelan_dan_tuning.ipynb`](../../04_modeling_tuning/02_pemodelan_dan_tuning.ipynb), dan [`../../05_evaluasi_analisis/03_evaluasi_dan_error_analysis.ipynb`](../../05_evaluasi_analisis/03_evaluasi_dan_error_analysis.ipynb). Karena ukurannya kecil (~2,8 MB), file mentahnya dilampirkan langsung di folder ini.

## Daftar Berkas

| Berkas | Ukuran | Keterangan |
|---|---:|---|
| [`secondary_data.csv`](secondary_data.csv) | ~2,76 MB | 61.069 baris × 21 kolom (20 fitur morfologi + 1 kolom target `class`: `e` / `p`), pemisah titik koma (`;`) |
| [`primary_data.csv`](primary_data.csv) | ~21,5 KB | 173 baris spesies induk (dipakai untuk mengelompokkan spesies agar tidak bocor antarset latih/validasi/uji) |
| [`secondary_data_meta.txt`](secondary_data_meta.txt) | ~3,1 KB | Deskripsi kolom dan kode nilai pada `secondary_data.csv` |
| [`primary_data_meta.txt`](primary_data_meta.txt) | ~3,5 KB | Deskripsi kolom pada `primary_data.csv` |

> Arsip ZIP aslinya juga tersedia di [`../../data/secondary_mushroom.zip`](../../data/secondary_mushroom.zip) (462 KB, dibaca langsung oleh seluruh notebook pipeline ML).

## Sumber & Tautan Unduh Resmi

- **Halaman Dataset UCI:** https://archive.ics.uci.edu/dataset/848/secondary+mushroom+dataset
- **DOI Dataset:** https://doi.org/10.24432/C5FP5Q
- **Tautan Unduh Langsung (ZIP):** https://archive.ics.uci.edu/static/public/848/secondary+mushroom+dataset.zip
- **Artikel Sumber:** Wagner, D., Heider, D., & Hattab, G. (2021). *Mushroom data creation, curation, and simulation to support classification tasks*. Scientific Reports, 11, 8134. https://doi.org/10.1038/s41598-021-87602-3
- **Lisensi:** [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

## Cara Unduh Ulang dari UCI (Opsional)

Jika ingin mengunduh ulang langsung dari server UCI:

```sh
curl -L -o secondary_mushroom.zip "https://archive.ics.uci.edu/static/public/848/secondary+mushroom+dataset.zip"
unzip -o secondary_mushroom.zip
unzip -o MushroomDataset.zip
```
