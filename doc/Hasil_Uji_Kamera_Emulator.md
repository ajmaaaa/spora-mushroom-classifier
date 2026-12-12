# Uji alur kamera Android Spora v1.3

APK debug bertanda tangan berhasil dipasang pada emulator Android. Kamera belakang emulator diberi satu gambar uji yang tidak dipakai dalam pelatihan untuk setiap skenario, lalu aplikasi dijalankan melalui tombol **Jepret** dan **Cek foto**. Pengujian ini membuktikan alur inferensi Android, bukan pengukuran akurasi kamera HP saat memotret layar laptop.

| Skenario | Berkas dari manifest | Hasil |
|---|---|---|
| Foto *Hericium erinaceus* | `images/758345717.jpg` | Menampilkan dugaan *Hericium erinaceus*. Tombol **Lihat model 3D** membuka spesies yang sama di galeri. |
| Foto lebah *Apis mellifera* (di luar cakupan) | `images/1117099.jpg` | Menampilkan **Belum bisa dikenali**. Tombol **Foto ulang** kembali ke kamera, tanpa membuka model tebakan. |

Tangkapan layar disertakan pada `Emulator_Hericium_Dikenali.png` dan `Emulator_Luar_Kelas_Ditolak.png`. Sampel tersebut dipilih dari kasus yang sudah diketahui hasilnya di pengujian offline, sehingga dua uji ini tidak dihitung sebagai tambahan angka akurasi. Angka uji seluruh sampel dan hasil pasangan mirip tersedia di `Laporan_Akurasi_Pengenal_Foto_Spora.md` dan Excel.
