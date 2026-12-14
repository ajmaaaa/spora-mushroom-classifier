# Tahap 02 — Dataset & Data Dictionary (Proyek Spora)

Folder ini merupakan indeks resmi seluruh dataset proyek **Spora** untuk PjBL Machine Learning (Dosen Pengampu: **Nurfalinda, S.T., M.Cs.**). File mentah asli tetap dipertahankan pada lokasi repositori asal agar skrip aplikasi (`ml/train.py`, Android, dan Streamlit) tetap kompatibel tanpa duplikasi ukuran file.

## Daftar Dokumen & Lokasi Data

| Komponen | Lokasi | Keterangan |
|---|---|---|
| **Data Dictionary Lengkap (21 Kolom + UU PDP)** | [`Data_Dictionary_UCI_Secondary_Mushroom.md`](Data_Dictionary_UCI_Secondary_Mushroom.md) | Kamus lengkap 20 fitur + 1 target `class`, metadata UCI, DOI, lisensi CC BY 4.0, tanggal akses, dan pernyataan kepatuhan UU PDP |
| **Arsip ZIP UCI (Dibaca Pipeline ML)** | [`../data/secondary_mushroom.zip`](../data/secondary_mushroom.zip) | Arsip resmi UCI (462 KB) berisi `primary_data.csv` (173 spesies) & `secondary_data.csv` (61.069 baris) |
| **CSV Mentah UCI (Untuk Inspeksi Langsung)** | [`../data_mentah/tabular_uci/`](../data_mentah/tabular_uci/) | Hasil ekstraksi langsung tanpa modifikasi (`secondary_data.csv`, `primary_data.csv`, beserta metadata teks UCI) |
| **Dataset Foto Android (Terpisah — iNaturalist)** | [`../data_mentah/foto_inaturalist/`](../data_mentah/foto_inaturalist/) | Panduan unduh ulang 3.125 foto iNaturalist (CC0/CC BY) + manifest [`../doc/Manifest_Foto_Spora.json`](../doc/Manifest_Foto_Spora.json) |
| **Ringkasan Fitur Model Tabular vs Foto** | [`../data_mentah/fitur.txt`](../data_mentah/fitur.txt) | Perbandingan struktur fitur model tabular UCI vs embedding 1.280 dimensi model foto Android |
