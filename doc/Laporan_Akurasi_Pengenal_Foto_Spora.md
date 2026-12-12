# Pengujian pengenal foto Spora — 18 spesies

**Kesimpulan: Belum lulus target awal pada simulasi. Pakai hanya sebagai fitur eksperimental.** Tidak ada klaim kelayakan untuk mengenali jamur liar atau menentukan keamanan konsumsi.

## Sumber, seleksi, dan pembersihan

Sumber foto adalah [iNaturalist Open Data](https://registry.opendata.aws/inaturalist-open-data/). Inventaris 12 Desember 2026 mencatat **47.911 observasi** untuk 18 spesies target yang memenuhi filter sumber. Itu jumlah observasi yang tersedia, bukan jumlah foto yang diunduh. Dataset UCI Secondary Mushroom dipakai untuk eksperimen tabular terpisah, bukan sebagai sumber foto.

Sebelum mengunduh gambar, skrip memilih observasi *Research Grade* menurut ID takson dan hanya mengambil satu foto per observasi. Lisensi **foto**, bukan lisensi catatan observasinya, harus CC0 atau CC BY. Label spesies berasal dari observasi iNaturalist, bukan dari lisensi foto. Pembagian ditentukan oleh ID fotografer agar foto dari akun yang sama tidak masuk ke lebih dari satu bagian.

Kuota awal **3.130 foto**: untuk setiap spesies target, 100 latih, 28 validasi, dan 28 uji; untuk setiap takson luar kelas, 23 validasi dan 23 uji. Kuota adalah rancangan pengambilan sampel, bukan angka wajib secara statistik. Pada sampel metadata yang diperiksa, *Amanita muscaria* hanya memenuhi **23 dari 28 foto uji**. Jadi **3.125 kandidat** terpilih sebelum unduh; selisih lima foto bukan akibat pembersihan.

Skrip memeriksa apakah gambar bisa dibuka dan apakah sisi terpendeknya minimal 128 piksel sebelum penyesuaian ukuran. Orientasi disesuaikan, gambar diubah ke RGB dan disimpan sebagai JPEG dengan sisi terpanjang maksimal 500 piksel. SHA-256 dipakai untuk mendeteksi berkas hasil olahan yang identik. **3.125 kandidat menghasilkan 3.125 foto dalam manifest akhir**; tidak ada yang berkurang pada tahap pemeriksaan otomatis. Foto nyaris duplikat dan ketepatan semua label belum diaudit manual.

## Pembagian dan fungsi data

| Bagian | Dalam 18 spesies | Luar 18 spesies | Total | Fungsi |
|---|---:|---:|---:|---|
| Latih | 1.800 | 0 | 1.800 | Melatih pengenal 18 spesies |
| Validasi | 504 | 161 | 665 | Memilih model dan ambang penolakan |
| Uji | 499 | 161 | 660 | Mengukur hasil setelah model dan ambang ditetapkan |
| **Total** | **2.803** | **322** | **3.125** | |

**1.800 adalah bagian latih, bukan sisa pembersihan.** Dari 499 foto uji dalam cakupan, 17 spesies memiliki 28 foto dan *Amanita muscaria* memiliki 23: (17 × 28) + 23 = 499. Ketidakmerataan lima foto dilaporkan sebagai keterbatasan presisi untuk satu spesies. Macro-F1 memberi bobot yang sama pada tiap spesies.

Setiap bagian validasi dan uji memiliki **161 foto luar kelas**: masing-masing 23 foto dari lima jamur lain (*Craterellus cornucopioides*, *Ganoderma lucidum*, *Gyromitra esculenta*, *Pleurocybella porrigens*, *Tylopilus felleus*), satu tumbuhan dandelion (*Taraxacum officinale*), dan satu lebah madu (*Apis mellifera*). Jadi, per bagian ada 115 foto jamur lain dan 46 foto bukan jamur. Foto ini bukan hasil pemilihan acak dari sembarang objek, bukan kelas tambahan untuk pelatihan, dan sudah termasuk dalam total 3.125. Respons yang diharapkan: **Belum bisa dikenali**.

## Lisensi dan atribusi

| Cakupan | CC0 | CC BY | Total |
|---|---:|---:|---:|
| Dalam 18 spesies | 708 | 2.095 | 2.803 |
| Luar 18 spesies | 73 | 249 | 322 |
| **Total** | **781** | **2.344** | **3.125** |

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/deed.id) mengizinkan penggunaan ulang, termasuk komersial, tanpa kewajiban atribusi dari CC0. [CC BY](https://creativecommons.org/licenses/by/4.0/deed.id) mengizinkan penggunaan komersial, tetapi saat foto ditampilkan atau disebarluaskan, sertakan kredit sesuai sumber, tautan lisensi yang berlaku, dan keterangan perubahan jika ada. Tidak ada foto berlisensi NC atau berstatus *all rights reserved* dalam sampel. Lisensi foto tidak membuktikan bahwa labelnya benar dan tidak mencakup hak atas model 3D, audio, atau izin komersial untuk seluruh aplikasi.

Kredit, sumber, lisensi, label spesies, dan pembagian setiap foto tercatat di [manifest](Manifest_Foto_Spora.json) dan lembar **Lisensi foto** pada [Excel evaluasi](Dataset_dan_Evaluasi_Foto_Spora_18.xlsx). Manifest mengindeks berkas JPG terpisah; bukan berkas yang berisi semua gambar. Foto latih tidak disertakan dalam APK. Contoh kredit tangkapan layar: [Simon Colenutt, surai singa, CC BY](https://www.inaturalist.org/observations/412161717) dan [Michael D Fox, lebah madu, CC BY](https://www.inaturalist.org/observations/879807); gambar disesuaikan ukurannya dan ditampilkan dalam emulator.

## Model foto

Arsitektur: **MobileNetV2 (frozen) + BPNN 128**. Bobot ekstraktor berasal dari [ONNX Model Zoo MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet), Apache 2.0. Untuk setiap kandidat klasifikasi, diambil macro-F1 validasi yang lebih rendah dari dua kondisi foto; model dengan nilai tersebut paling tinggi dipilih. Ambang skor dan selisih top-1/top-2 juga dipilih pada validasi, bukan pada uji. Skor keluaran bukan probabilitas bahwa spesies pasti benar.

## Hasil uji yang ditahan

| Metrik | Foto asli | Simulasi foto layar | Target awal simulasi |
|---|---:|---:|---:|
| Akurasi top-1 (sebelum penolakan) | 80,56% | 74,35% | — |
| Macro-F1 (bobot tiap spesies sama) | 80,67% | 74,53% | 75,00% |
| Akurasi pada foto dalam cakupan yang diterima | 94,48% | 93,51% | 85,00% |
| Cakupan foto dalam 18 spesies yang diterima | 58,12% | 52,51% | 70,00% |
| Foto dalam cakupan yang benar sekaligus diterima | 54,91% | 49,10% | — |
| Penolakan foto di luar 18 spesies | 75,78% | 77,64% | 80,00% |

Foto uji: 499 dalam cakupan dan 161 di luar cakupan. Pada simulasi, **36** foto luar cakupan tetap memperoleh tebakan. Lihat lembar *Per spesies*, *Pasangan mirip*, dan *Prediksi individual* untuk memeriksa kesalahan ini. Evaluasi asli dan simulasi memakai foto sumber yang sama untuk hasil berpasangan; keduanya bukan dua set foto independen.

Akurasi top-1 menghitung tebakan benar tanpa ambang penolakan. Macro-F1 memberi bobot yang sama untuk kelas yang banyak maupun sedikit. Akurasi setelah penolakan selalu dibaca bersama cakupan supaya skor tinggi tidak menyamarkan banyaknya foto yang ditolak.

## Batas pengujian layar

Simulasi menambahkan bingkai layar, kemiringan, pantulan, garis pemindaian, blur, dan kompresi JPEG. **Simulasi tidak menggantikan uji dengan HP yang benar-benar memotret laptop.** Untuk uji fisik, buka foto di pembagian `test`, jepret dari sudut dan kondisi cahaya berbeda, lalu catat label, hasil Spora, dan status penolakan per spesies. Jangan memakai foto uji kembali untuk melatih model.
