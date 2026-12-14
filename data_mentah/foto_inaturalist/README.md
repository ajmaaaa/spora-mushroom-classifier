# Data Mentah Foto — iNaturalist Open Data (Pengenal Foto Android)

Folder ini diperuntukkan bagi **data mentah pengenal foto eksperimental Android** (**MobileNetV2 + BPNN 128**).

File foto JPG (**3.125 gambar**, perkiraan ukuran **~150–300 MB**) dan backbone mentah **MobileNetV2 ONNX (~14 MB)** **tidak di-push ke GitHub** agar ukuran repositori tetap ringan. Sebagai gantinya, berikut tautan sumber dan langkah unduh ulang yang persis sama dengan dataset pelatihan.

---

## 1. Sumber & Tautan Unduh

### A. Foto Jamur (3.125 foto — 18 spesies target + 7 takson luar kelas)
- **Sumber Terbuka:** [iNaturalist Open Data (AWS Registry)](https://registry.opendata.aws/inaturalist-open-data/)
- **Prefix Bucket Foto S3:** `https://inaturalist-open-data.s3.amazonaws.com/photos/`
- **Manifest Resmi Proyek (berisi seluruh 3.125 URL foto, split, SHA-256, lisensi, dan kredit):** [`../../doc/Manifest_Foto_Spora.json`](../../doc/Manifest_Foto_Spora.json)
- **Rekap Lisensi & Atribusi (Excel):** [`../../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx`](../../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx)
- **Skrip Pengunduh:** [`../../ml/photo/dataset.py`](../../ml/photo/dataset.py)

Ringkasan isi 3.125 foto:
- **Latih:** 1.800 foto (18 spesies × 100 foto)
- **Validasi:** 665 foto (504 dalam 18 spesies + 161 luar kelas)
- **Uji:** 660 foto (499 dalam 18 spesies + 161 luar kelas)
- **Format hasil olahan:** JPEG RGB, orientasi EXIF dinormalkan, sisi terpanjang maks. 500 piksel (quality 91)

### B. Backbone Pretrained MobileNetV2 (untuk melatih ulang model ONNX)
- **Tautan Unduh Resmi:** [ONNX Model Zoo — MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet)
- **Lisensi:** Apache 2.0 (salinan lisensi ada di [`../../shared/photo/MOBILENET_LICENSE.txt`](../../shared/photo/MOBILENET_LICENSE.txt))
- **Catatan:** Model gabungan hasil latih (MobileNetV2 + BPNN 128) sudah tersedia di [`../../shared/photo/classifier.onnx`](../../shared/photo/classifier.onnx).

---

## 2. Cara Mengunduh Persis 3.125 Foto yang Dipakai Proyek (Direkomendasikan)

Jalankan perintah berikut dari **root repositori** (`jamur3d/`). Cara ini menggunakan [`doc/Manifest_Foto_Spora.json`](../../doc/Manifest_Foto_Spora.json) sehingga mengunduh **3.125 foto yang persis sama** dengan eksperimen di laporan.

### Langkah 1 — Siapkan lingkungan Python terpisah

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

### Langkah 2 — Salin manifest sebagai daftar kandidat

**Linux / macOS:**
```sh
cp doc/Manifest_Foto_Spora.json data_mentah/foto_inaturalist/sample_candidates.json
```

**Windows (PowerShell):**
```powershell
Copy-Item doc/Manifest_Foto_Spora.json data_mentah/foto_inaturalist/sample_candidates.json
```

### Langkah 3 — Jalankan skrip pengunduh

```sh
python ml/photo/dataset.py data_mentah/foto_inaturalist
```

Hasil unduhan akan tersimpan di:
- `data_mentah/foto_inaturalist/images/<photo_id>.jpg` (3.125 foto)
- `data_mentah/foto_inaturalist/manifest.json` (manifest lokal beserta checksum SHA-256)

> Folder ini sudah dilengkapi [`.gitignore`](.gitignore) sehingga foto hasil unduhan tidak akan ikut ter-commit ke Git secara tidak sengaja.

---

## 3. Cara Mengunduh Sampel Baru Langsung dari API iNaturalist (Opsional)

Jika ingin menyusun sampel foto baru langsung dari API iNaturalist (tanpa memakai `Manifest_Foto_Spora.json`), **jangan** menyalin `sample_candidates.json` — langsung jalankan:

```sh
python ml/photo/dataset.py data_mentah/foto_inaturalist
```

---

## 4. Cara Melatih Ulang Model Foto (Opsional)

Setelah 3.125 foto selesai diunduh dan file backbone `mobilenetv2-12.onnx` (dari ONNX Model Zoo) sudah diunduh ke folder ini:

```sh
python ml/photo/train.py \
  data_mentah/foto_inaturalist \
  data_mentah/foto_inaturalist/mobilenetv2-12.onnx \
  data_mentah/foto_inaturalist/artifacts \
  shared/photo
```

---

## 5. Catatan Lisensi & Atribusi Foto

Dari 3.125 foto dalam manifest:
- **781 foto** berlisensi [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/deed.id).
- **2.344 foto** berlisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.id) — jika foto ditampilkan ulang atau didistribusikan kembali, **wajib menyertakan kredit fotografer, tautan sumber, dan lisensi** sebagaimana tercatat pada [`../../doc/Manifest_Foto_Spora.json`](../../doc/Manifest_Foto_Spora.json) dan lembar **Lisensi foto** di [`../../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx`](../../doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx).
