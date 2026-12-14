# Panduan Download Data Mentah — Proyek Spora

Dokumen ini merangkum **seluruh tautan unduh dan cara mengunduh** data mentah yang digunakan pada proyek **Spora** (`jamur3d`).

---

## Ringkasan Cepat

| Dataset | Ukuran | Perlu Download Manual? | Lokasi / Tautan |
|---|---:|---|---|
| **1. Tabular UCI (Secondary Mushroom)** | ~2,8 MB (CSV) / 462 KB (ZIP) | **Tidak perlu** — sudah ada langsung di repo ini | [`tabular_uci/`](tabular_uci/) dan [`../data/secondary_mushroom.zip`](../data/secondary_mushroom.zip) |
| **2. Foto iNaturalist (3.125 foto JPG)** | ~150–300 MB | **Ya** (terlalu besar untuk Git) | Unduh via manifest [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json) & [`../ml/photo/dataset.py`](../ml/photo/dataset.py) |
| **3. Backbone MobileNetV2 ONNX** *(opsional, hanya untuk training ulang)* | ~14 MB | **Ya** (hanya jika mau re-train model foto) | [ONNX Model Zoo — MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet) |

---

## 1. Data Mentah Tabular — UCI Secondary Mushroom

File CSV mentahnya **sudah tersedia langsung** di folder [`tabular_uci/`](tabular_uci/):
- [`tabular_uci/secondary_data.csv`](tabular_uci/secondary_data.csv) (61.069 baris × 21 kolom, pemisah `;`)
- [`tabular_uci/primary_data.csv`](tabular_uci/primary_data.csv) (173 baris spesies induk)
- [`tabular_uci/secondary_data_meta.txt`](tabular_uci/secondary_data_meta.txt) & [`tabular_uci/primary_data_meta.txt`](tabular_uci/primary_data_meta.txt)

### Jika ingin unduh ulang langsung dari UCI:
- **Halaman Dataset:** https://archive.ics.uci.edu/dataset/848/secondary+mushroom+dataset
- **DOI:** https://doi.org/10.24432/C5FP5Q
- **Link Download Langsung (ZIP):** https://archive.ics.uci.edu/static/public/848/secondary+mushroom+dataset.zip
- **Lisensi:** CC BY 4.0 (Wagner, Heider, & Hattab, 2021 — https://doi.org/10.1038/s41598-021-87602-3)

**Perintah terminal (Linux / macOS / Git Bash):**
```sh
curl -L -o secondary_mushroom.zip "https://archive.ics.uci.edu/static/public/848/secondary+mushroom+dataset.zip"
unzip -o secondary_mushroom.zip
unzip -o MushroomDataset.zip
```

**Perintah PowerShell (Windows):**
```powershell
Invoke-WebRequest -Uri "https://archive.ics.uci.edu/static/public/848/secondary+mushroom+dataset.zip" -OutFile "secondary_mushroom.zip"
Expand-Archive -Path "secondary_mushroom.zip" -DestinationPath "." -Force
Expand-Archive -Path "MushroomDataset.zip" -DestinationPath "." -Force
```

---

## 2. Data Mentah Foto — iNaturalist Open Data (3.125 Foto)

File JPG tidak di-push ke GitHub karena ukurannya sekitar **150–300 MB**. Semua URL foto asli, pembagian (`train`/`validation`/`test`), checksum SHA-256, lisensi, dan kredit fotografer sudah tercatat lengkap di [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json).

- **Sumber Terbuka:** https://registry.opendata.aws/inaturalist-open-data/
- **Bucket S3 Foto:** `https://inaturalist-open-data.s3.amazonaws.com/photos/`
- **Daftar 3.125 URL & Atribusi:** [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json)

### Cara Download Persis 3.125 Foto yang Dipakai Proyek

Jalankan seluruh perintah berikut dari **root repositori** (`spora-mushroom-classifier/`):

#### A. Clone repo (jika belum punya di komputer)
```sh
git clone https://github.com/ajmaaaa/spora-mushroom-classifier.git
cd spora-mushroom-classifier
```

#### B. Buat environment Python khusus foto & pasang dependensi

**Linux / macOS:**
```sh
python3 -m venv .venv-photo
source .venv-photo/bin/activate
python -m pip install -r ml/photo/requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv-photo
.\.venv-photo\Scripts\Activate.ps1
python -m pip install -r ml/photo/requirements.txt
```

#### C. Salin manifest 3.125 foto & jalankan skrip pengunduh

**Linux / macOS:**
```sh
cp doc/Manifest_Foto_Spora.json data_mentah/foto_inaturalist/sample_candidates.json
python ml/photo/dataset.py data_mentah/foto_inaturalist
```

**Windows (PowerShell):**
```powershell
Copy-Item doc/Manifest_Foto_Spora.json data_mentah/foto_inaturalist/sample_candidates.json
python ml/photo/dataset.py data_mentah/foto_inaturalist
```

Setelah selesai, 3.125 foto akan tersimpan rapi di:
- `data_mentah/foto_inaturalist/images/<photo_id>.jpg`
- `data_mentah/foto_inaturalist/manifest.json`

*(Catatan: `data_mentah/foto_inaturalist/.gitignore` sudah disiapkan agar hasil unduhan foto tidak ikut ter-commit ke Git.)*

---

## 3. Backbone MobileNetV2 ONNX (Opsional — Hanya untuk Training Ulang Model Foto)

Jika hanya ingin melihat data mentah atau memakai model yang sudah jadi (`shared/photo/classifier.onnx`), langkah ini **tidak diperlukan**.

Jika ingin melatih ulang model pengenal foto:
1. Unduh berkas `mobilenetv2-12.onnx` (~14 MB, lisensi Apache 2.0) dari:
   https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet
2. Simpan di `data_mentah/foto_inaturalist/mobilenetv2-12.onnx`.
3. Jalankan pelatihan:
   ```sh
   python ml/photo/train.py \
     data_mentah/foto_inaturalist \
     data_mentah/foto_inaturalist/mobilenetv2-12.onnx \
     data_mentah/foto_inaturalist/artifacts \
     shared/photo
   ```

---

## 4. Catatan Lisensi

- **UCI Secondary Mushroom:** CC BY 4.0 — cantumkan rujukan Wagner, Heider, & Hattab (2021).
- **Foto iNaturalist:** 781 foto berlisensi **CC0** dan 2.344 foto berlisensi **CC BY 4.0**. Jika menampilkan/membagikan ulang foto CC BY, sertakan kredit fotografer, tautan observasi, dan lisensinya sesuai [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json) atau [`../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx`](../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx).
