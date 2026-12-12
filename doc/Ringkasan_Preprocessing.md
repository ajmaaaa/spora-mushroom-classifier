# Preprocessing

Pipeline ada di [`ml/train.py`](../ml/train.py). Data sekunder ditautkan ke kelompok spesies menurut urutan arsip sumber. Dari 61.069 baris awal, 336 baris duplikat dibuang berdasarkan kombinasi 13 kandidat fitur; tidak ada baris dengan konflik label pada kombinasi fitur tersebut. Nilai kosong pada ciri kategorikal diperlakukan sebagai kategori tersendiri.

| Bagian | Baris | Kelompok spesies |
|---|---:|---:|
| Latih | 42.434 | 121 |
| Validasi | 9.178 | 26 |
| Uji | 9.121 | 26 |

Pembagian dilakukan per kelompok spesies secara terstratifikasi, dengan seed 42. Tidak ada kelompok yang dibagi antara latih, validasi, dan uji. Random Forest dan pengukuran kepentingan fitur hanya menggunakan dua subbagian data latih yang terpisah berdasarkan spesies. Dipilih tujuh fitur berperingkat tertinggi; peringkat relatif tidak berarti semua fitur terbukti membantu.

Ciri numerik distandardisasi dan kategori diubah dengan one-hot encoding. Parameter transformasi dipelajari dari data latih, kemudian digunakan untuk validasi dan uji. Bobot dan parameter inferensi ada di [`shared/model.json`](../shared/model.json).
