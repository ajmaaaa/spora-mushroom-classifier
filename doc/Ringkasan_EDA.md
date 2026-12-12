# Eksplorasi Secondary Mushroom

Arsip data UCI, DOI [10.24432/C5FP5Q](https://doi.org/10.24432/C5FP5Q), berisi 61.069 baris dan 21 kolom. `class` merupakan satu-satunya target. Sebanyak 13 dari 20 variabel asal masuk daftar kandidat sebelum pemeringkatan. Nama spesies direkonstruksi sebagai kelompok pembagian dari berkas primer, bukan sebagai fitur masukan. Penghitungan memakai CSV dengan pemisah titik koma dari arsip asli dan pipeline `ml/train.py`.

| Kondisi | Label e | Label p | Total |
|---|---:|---:|---:|
| CSV mentah | 27.181 | 33.888 | 61.069 |
| Setelah pembersihan | 27.181 | 33.552 | 60.733 |

Tidak ada konflik label pada kombinasi 13 kandidat. Ada 336 baris duplikat yang dibuang. Label `e` mewakili kelas layak konsumsi menurut data; `p` juga mencakup status tidak diketahui. Tidak ada foto dalam data ini.

| Kandidat numerik | Satuan | Min | Median | Maks | Rata-rata | SD sampel |
|---|---|---:|---:|---:|---:|---:|
| Diameter tudung | cm | 0,38 | 5,89 | 62,34 | 6,752 | 5,273 |
| Panjang batang | cm | 0,00 | 5,97 | 33,92 | 6,618 | 3,344 |
| Lebar batang | mm | 0,00 | 10,26 | 103,91 | 12,217 | 10,023 |

| Kandidat dengan nilai kosong | Baris kosong setelah pembersihan |
|---|---:|
| Permukaan tudung | 14.120 |
| Sambungan bilah | 9.826 |
| Jarak bilah | 25.062 |
| Bentuk pangkal batang | 51.536 |
| Bentuk cincin | 2.471 |

Ringkasan di atas mendeskripsikan data bersih sebelum pembagian; statistik tersebut tidak dipakai sebagai parameter transformasi. Standardisasi aktual dipelajari hanya dari data latih.
