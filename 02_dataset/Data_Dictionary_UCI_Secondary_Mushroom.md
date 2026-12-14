# Data Dictionary — Proyek Spora (PjBL Machine Learning)

Dokumen ini mendeskripsikan secara lengkap seluruh dataset, metadata, aturan etika data, serta kamus kolom (*Data Dictionary*) yang digunakan pada **Proyek Spora** untuk mata kuliah **Machine Learning** (Dosen Pengampu: **Nurfalinda, S.T., M.Cs.**).

---

## 1. Metadata Dataset Utama (Tabular — Model Inti PjBL ML)

| Atribut Metadata | Keterangan |
|---|---|
| **Nama Dataset** | Secondary Mushroom Dataset (beserta berkas induk `primary_data.csv`) |
| **Sumber Resmi** | UCI Machine Learning Repository — https://archive.ics.uci.edu/dataset/848/secondary+mushroom+dataset |
| **DOI** | https://doi.org/10.24432/C5FP5Q |
| **Artikel Rujukan Utama** | Wagner, D., Heider, D., & Hattab, G. (2021). *Mushroom data creation, curation, and simulation to support classification tasks*. Scientific Reports, 11, 8134. https://doi.org/10.1038/s41598-021-87602-3 |
| **Sumber Buku Mikologi Asal** | Hardin, P. (1999). *Mushrooms & Toadstools*. Zondervan. |
| **Lisensi** | Creative Commons Attribution 4.0 International (**CC BY 4.0**) — https://creativecommons.org/licenses/by/4.0/ |
| **Tanggal Akses** | 11 Desember 2026 (diarsipkan sebagai `data/secondary_mushroom.zip` dan `data_mentah/tabular_uci/*.csv`) |
| **Format & Pemisah** | CSV dengan pemisah titik koma (`;`), encoding UTF-8 |
| **Dimensi Data Mentah** | `secondary_data.csv`: **61.069 baris × 21 kolom** (20 fitur + 1 target `class`)<br>`primary_data.csv`: **173 baris × 23 kolom** (173 spesies induk dari **23 famili**, masing-masing disimulasikan menjadi tepat **353 baris** di `secondary_data.csv`: `173 × 353 = 61.069`) |
| **Distribusi Kelas Mentah** | `p` (*poisonous* / tidak diketahui kelayakan konsumsinya): **33.888 baris** (55,49% · 96 spesies)<br>`e` (*edible* / layak konsumsi menurut dataset): **27.181 baris** (44,51% · 77 spesies) |
| **Etika & Perlindungan Data Pribadi (UU PDP)** | Dataset ini **hanya memuat ciri morfologi dan ekologi simulasi spesies jamur**. Tidak ada data pribadi, identitas individu, lokasi GPS pengguna, ataupun atribut sensitif manusia sehingga sepenuhnya patuh terhadap **UU No. 27 Tahun 2022 tentang Pelindungan Data Pribadi (UU PDP)**. |
| **Peringatan Keselamatan** | Label `p` menggabungkan jamur beracun pasti dan jamur yang status konsumsinya tidak diketahui. Data bersifat simulasi dari buku referensi sehingga **model tidak boleh digunakan untuk menentukan keamanan konsumsi jamur liar di lapangan**. |

---

## 2. Kamus Kolom Lengkap `secondary_data.csv` (21 Kolom)

### 2.1 Variabel Target (1 Kolom)

| No | Nama Kolom | Tipe Data | Nilai Valid & Arti | Missing | Keterangan |
|---:|---|---|---|---|---|
| 0 | `class` | Kategorikal (Biner) | `e` = *edible* (layak konsumsi menurut dataset, 27.181 baris / 44,51%);<br>`p` = *poisonous* atau kelayakan konsumsi tidak diketahui (33.888 baris / 55,49%) | 0 (0,0%) | Variabel target klasifikasi biner (`p` ditetapkan sebagai kelas positif / berisiko tinggi karena *False Negative* `p → e` paling berbahaya). |

### 2.2 Fitur Numerik / Metrik (3 Kolom)

| No | Nama Kolom | Label Indonesia | Tipe & Satuan | Statistik Mentah (`N = 61.069`) | Missing | Catatan Outlier & Biologis |
|---:|---|---|---|---|---:|---|
| 1 | `cap-diameter` | Diameter tudung | Float (`cm`) | Min `0,38` · Q1 `3,48` · Median `5,86` · Mean `6,73` · Q3 `8,54` · Maks `62,34` · SD `5,26` · Skew `+3,82` | 0 (0,0%) | `2.400` baris (`3,9%`) berada di atas batas atas IQR (`> 16,13 cm`). Merupakan variasi alami spesies bertudung besar, bukan galat input. |
| 2 | `stem-height` | Panjang batang | Float (`cm`) | Min `0,00` · Q1 `4,64` · Median `5,95` · Mean `6,58` · Q3 `7,74` · Maks `33,92` · SD `3,37` · Skew `+2,02` | 0 (0,0%) | `3.169` baris (`5,2%`) di atas batas atas IQR. Terdapat tepat **`1.059` baris bernilai `0,00`** (= 3 spesies × 353 sampel), yaitu jamur tidak bertangkai (*sessile/bracket fungi*). |
| 3 | `stem-width` | Lebar batang | Float (`mm`) | Min `0,00` · Q1 `5,21` · Median `10,19` · Mean `12,15` · Q3 `16,57` · Maks `103,91` · SD `10,04` · Skew `+2,16` | 0 (0,0%) | `1.967` baris (`3,2%`) di atas batas atas IQR. Tepat **`1.059` baris bernilai `0,00`** yang berkorespondensi 1-ke-1 dengan `stem-height == 0,00`. |

### 2.3 Fitur Kategorikal / Nominal (17 Kolom)

| No | Nama Kolom | Label Indonesia | Nilai Unik Aktual | Daftar Kode Nilai & Arti (Bahasa Indonesia) | Missing (Kosong) | Catatan Audit & Keputusan Fitur |
|---:|---|---|---:|---|---:|---|
| 4 | `cap-shape` | Bentuk tudung | 7 | `b`=Lonceng, `c`=Kerucut, `x`=Cembung, `f`=Datar, `s`=Cekung, `p`=Bulat, `o`=Lainnya | 0 (0,0%) | Lengkap; kandidat fitur morfologi. |
| 5 | `cap-surface` | Permukaan tudung | 11 | `i`=Berserat, `g`=Beralur, `y`=Bersisik, `s`=Halus, `h`=Mengilap, `l`=Seperti kulit, `k`=Seperti sutra, `t`=Lengket, `w`=Berkerut, `e`=Berdaging, `d`=Kode `d` *(muncul di CSV, tidak terdefinisi pada metadata teks UCI)* | 14.120 (23,1%) | Missing moderat; diisi kategori `'∅'` (*Tidak tercatat*). |
| 6 | `cap-color` | Warna tudung | 12 | `n`=Cokelat, `b`=Krem kecokelatan, `g`=Abu-abu, `r`=Hijau, `p`=Merah muda, `u`=Ungu, `e`=Merah, `w`=Putih, `y`=Kuning, `l`=Biru, `o`=Jingga, `k`=Hitam | 0 (0,0%) | Lengkap; kandidat fitur morfologi. |
| 7 | `does-bruise-or-bleed` | Memar atau bergetah | 2 | `t`=Ya (memar/bergetah saat ditekan/dipotong), `f`=Tidak | 0 (0,0%) | **Temuan audit:** 0% missing (lengkap!), sebelumnya belum masuk 13 kandidat di versi awal — **diuji dalam skenario ablasi Fase 2**. |
| 8 | `gill-attachment` | Sambungan bilah | 7 | `a`=Melekat lebar, `x`=Melekat sempit, `d`=Menurun ke batang, `e`=Bebas, `s`=Berlekuk, `p`=Pori (bukan bilah), `f`=Tidak ada | 9.884 (16,2%) | Missing rendah–moderat; diisi kategori `'∅'`. |
| 9 | `gill-spacing` | Jarak bilah | 3 | `c`=Rapat, `d`=Renggang, `f`=Tidak ada | 25.063 (41,0%) | Missing cukup tinggi (<50%); diisi kategori `'∅'`. |
| 10 | `gill-color` | Warna bilah | 12 | Sama seperti `cap-color` + `f`=Tidak ada *(tanpa kode `l` biru di CSV aktual)* | 0 (0,0%) | Lengkap; kandidat fitur morfologi. |
| 11 | `stem-root` | Bentuk pangkal batang | 5 | `b`=Menggembung, `s`=Membesar, `c`=Seperti gada, `r`=Berakar, `f`=Kode `f` *(muncul di CSV, tidak terdefinisi pada metadata teks UCI)* | 51.538 (**84,4%**) | **Temuan audit:** Missing sangat ekstrem (84,4%), namun sebelumnya justru masuk 7 fitur terpilih — dievaluasi dampaknya pada uji ablasi Fase 2. |
| 12 | `stem-surface` | Permukaan batang | 8 | `f`=Tidak ada, `g`=Beralur, `h`=Mengilap, `i`=Berserat, `k`=Seperti sutra, `s`=Halus, `t`=Lengket, `y`=Bersisik | 38.124 (**62,4%**) | Missing tinggi (>60%); didokumentasikan untuk uji perbandingan. |
| 13 | `stem-color` | Warna batang | 13 | Sama seperti `cap-color` + `f`=Tidak ada | 0 (0,0%) | Lengkap; kandidat fitur morfologi. |
| 14 | `veil-type` | Tipe selubung | 1 | `u`=Universal *(hanya 1 nilai unik non-kosong di seluruh dataset!)* | 57.892 (**94,8%**) | **Dibuang:** 94,8% kosong dan *near-zero variance* (nilai non-kosong tunggal `'u'`). |
| 15 | `veil-color` | Warna selubung | 6 | `e`=Merah, `k`=Hitam, `n`=Cokelat, `u`=Ungu, `w`=Putih, `y`=Kuning | 53.656 (**87,9%**) | **Dibuang pada skenario utama:** 87,9% kosong. |
| 16 | `has-ring` | Keberadaan cincin | 2 | `t`=Ada cincin, `f`=Tidak ada cincin | 0 (0,0%) | Lengkap; kandidat fitur morfologi. |
| 17 | `ring-type` | Bentuk cincin | 8 | `e`=Mudah hilang, `f`=Tidak ada, `g`=Beralur, `l`=Besar, `m`=Dapat digeser, `p`=Menggantung, `r`=Melebar, `z`=Berupa zona | 2.471 (4,0%) | Missing sangat rendah (4,0%); diisi kategori `'∅'`. |
| 18 | `spore-print-color` | Warna jejak spora | 7 | `g`=Abu-abu, `k`=Hitam, `n`=Cokelat, `p`=Merah muda, `r`=Hijau, `u`=Ungu, `w`=Putih | 54.715 (**89,6%**) | **Dibuang pada skenario utama:** 89,6% kosong dan sulit diamati secara cepat di lapangan tanpa uji cetak spora. |
| 19 | `habitat` | Habitat tumbuh | 8 | `g`=Rumput, `l`=Dedaunan, `m`=Padang rumput, `p`=Jalan setapak, `h`=Semak/heath, `u`=Perkotaan, `w`=Lahan limbah, `d`=Hutan | 0 (0,0%) | **Temuan audit:** 0% missing (lengkap!), sebelumnya tidak masuk 13 kandidat — **diuji dalam skenario ablasi Fase 2**. |
| 20 | `season` | Musim tumbuh | 4 | `s`=Semi, `u`=Panas, `a`=Gugur, `w`=Dingin | 0 (0,0%) | **Temuan audit:** 0% missing (lengkap!), sebelumnya tidak masuk 13 kandidat — **diuji dalam skenario ablasi Fase 2**. |

---

## 3. Kamus Kolom `primary_data.csv` (173 Spesies Induk)

Berkas `primary_data.csv` memiliki 173 baris dan 23 kolom (3 kolom identitas spesies + 20 kolom spesifikasi distribusi fitur). Dalam proyek ini, berkas ini **TIDAK dijadikan fitur masukan model**, melainkan digunakan secara kritis untuk **merekonstruksi ID kelompok spesies** (`group_id = 0..172`, masing-masing 353 baris berurutan pada `secondary_data.csv`) agar pembagian *train / validation / test* dan *cross-validation* dilakukan **berbasis kelompok spesies (`StratifiedGroupKFold`)** sehingga **bebas dari kebocoran data (*data leakage*) antar-sampel dari spesies yang sama**.

| Kolom Khusus di `primary_data.csv` | Tipe | Jumlah Unik | Fungsi dalam Pipeline |
|---|---|---:|---|
| `family` | String | 23 famili | Informasi taksonomi untuk analisis kesalahan (*error analysis*) per famili/spesies. |
| `name` | String | 173 spesies | Identitas spesies induk untuk pemetaan `species_group` dan *error analysis* pada data uji. |
| `class` | Biner (`e`/`p`) | 2 (77 `e`, 96 `p`) | Verifikasi integritas urutan terhadap `secondary_data.csv` dan stratifikasi pembagian kelompok spesies. |

---

## 4. Ringkasan Dataset Pendukung (Pengenal Foto Android — Terpisah dari Model Tabular)

Agar kedua dataset dalam proyek Spora tidak pernah tertukar, berikut ringkasan singkat dataset pengenal foto pada fitur kamera Android:

| Atribut | Keterangan |
|---|---|
| **Nama & Sumber** | iNaturalist Open Data (AWS Registry) — https://registry.opendata.aws/inaturalist-open-data/ |
| **Jumlah Data & Split** | **3.125 foto JPG** (1.800 latih · 665 validasi · 660 uji), dibagi berdasarkan **ID fotografer** agar bebas kebocoran akun |
| **Cakupan Kelas** | **18 spesies jamur target** (2.803 foto) + **7 takson luar kelas** (322 foto untuk uji penolakan *unknown*) |
| **Representasi Fitur** | **1.280 fitur *embedding* numerik** hasil ekstraksi backbone **MobileNetV2 (frozen, Apache 2.0)** dari citra RGB `224 × 224 × 3` |
| **Lisensi Foto** | 781 foto **CC0 1.0 Universal** + 2.344 foto **CC BY 4.0** (atribusi lengkap tercatat di `doc/Manifest_Foto_Spora.json` dan `doc/Dataset_dan_Evaluasi_Foto_Spora_18.xlsx`) |
| **Etika Data (UU PDP)** | Foto bersumber terbuka berlisensi CC0/CC BY, hanya memuat spesimen alam/jamur tanpa data pribadi pengguna; foto yang dijepret pengguna di APK diproses lokal (*offline*) dan tidak disimpan ke galeri maupun diunggah ke server. |
