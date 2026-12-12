# Project 3 Data Sains — Spora, Kelompok Apanyak

Dokumen pengumpulan berada langsung di `doc/`, tanpa subfolder. Kode aplikasi tetap terpisah.

| Bagian | Berkas |
|---|---|
| Panduan tugas | [PDF revisi](TUGAS%20PROJECT%203%20Revisi-1.pdf) dan [daftar studi kasus](Daftar_Studi_Kasus.txt) |
| Laporan BAB I–V | [DOCX](Laporan_Project_3_Spora_Kelompok_Apanyak.docx) · [PDF](Laporan_Project_3_Spora_Kelompok_Apanyak.pdf) |
| Presentasi | [PPTX](Presentasi_Project_3_Spora_Apanyak.pptx) · [PDF](Presentasi_Project_3_Spora_Apanyak.pdf) |
| Dataset dan proses tabular | [Arsip UCI](../data/secondary_mushroom.zip) · [EDA](Ringkasan_EDA.md) · [Preprocessing](Ringkasan_Preprocessing.md) · [Rujukan fitur](fitur_terpilih.csv) |
| Evaluasi tabular | [Ringkasan](Ringkasan_Evaluasi.md) · [Validasi tiga BPNN](Perbandingan_Validasi_BPNN.csv) · [Matriks uji](Matriks_Kebingungan_UCI.csv) · [Metrik lengkap](metrics.json) |
| Eksperimen pengenal foto | [Laporan akurasi](Laporan_Akurasi_Pengenal_Foto_Spora.md) · [Excel](Dataset_dan_Evaluasi_Foto_Spora_18.xlsx) · [Manifest foto dan atribusi](Manifest_Foto_Spora.json) · [Inventaris sumber](Inventaris_Sumber_Foto.json) · [Metrik](Evaluasi_Foto_Spora.json) · [Prediksi per foto uji](Prediksi_Uji_Foto_Spora.json) |
| Bukti emulator Android | [Hasil uji](Hasil_Uji_Kamera_Emulator.md) · [Surai singa dikenali](Emulator_Hericium_Dikenali.png) · [Foto di luar kelas ditolak](Emulator_Luar_Kelas_Ditolak.png) |

Eksperimen utama memakai **Random Forest + BPNN** pada [Secondary Mushroom dari UCI](https://doi.org/10.24432/C5FP5Q) di Streamlit. Uji pengenal foto Android v1.3 terpisah dan memakai [iNaturalist Open Data](https://registry.opendata.aws/inaturalist-open-data/). Manifest mencatat URL, lisensi, kredit dan pembagian tiap foto; persisnya salinan foto yang dipakai tersedia di paket lokal, bukan di Git. Simulasi foto layar dan uji emulator bukan uji kamera HP fisik. Tidak satu pun model boleh dijadikan dasar untuk keputusan konsumsi jamur.

APK, seluruh salinan foto, dan ZIP paket tidak disertakan dalam commit dokumentasi. Nama anggota serta NIM belum ditambahkan pada sampul.
