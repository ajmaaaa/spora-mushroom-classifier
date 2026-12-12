# Pengujian pengenal foto Spora — 18 spesies

**Kesimpulan: Belum lulus target awal pada simulasi. Pakai hanya sebagai fitur eksperimental.** Tidak ada klaim kelayakan untuk mengenali jamur liar atau menentukan keamanan konsumsi.

## Sumber dan pembagian

Sumber: [iNaturalist Licensed Observation Images](https://registry.opendata.aws/inaturalist-open-data/), foto CC0 atau CC BY, inventaris 2026-12-12. Sampel berisi **3125 foto dari observasi berbeda**: 1800 latih, 665 validasi, 660 uji. Foto validasi dan uji mencakup gambar di luar 18 spesies. ID fotografer menentukan pembagian, sehingga foto dari fotografer yang sama tidak bocor antar pembagian. Total publik di Excel adalah **observasi yang cocok dengan filter**, bukan jumlah foto yang dipakai. Arsip UCI Secondary Mushroom tetap untuk eksperimen tabular dan tidak digabung.

Arsitektur: **MobileNetV2 (frozen) + BPNN 128**. Bobot ekstraktor berasal dari [ONNX Model Zoo MobileNetV2](https://github.com/onnx/models/tree/main/validated/vision/classification/mobilenet), Apache 2.0. Bagian klasifikasi dipilih berdasarkan macro-F1 validasi terendah dari dua kondisi. Ambang skor dan selisih top-1/top-2 dipilih pada validasi, bukan pada uji. Skor keluaran bukan probabilitas bahwa spesies pasti benar.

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
