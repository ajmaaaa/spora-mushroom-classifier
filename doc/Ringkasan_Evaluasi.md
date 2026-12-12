# Evaluasi tabular Random Forest + BPNN

Random Forest menyeleksi fitur. Tiga konfigurasi MLP memakai tujuh fitur terpilih dengan pembagian kelompok spesies yang sama. BPNN 1 dipilih dari macro-F1 validasi 58,31%; BPNN 2 mendapat 50,73% dan BPNN 3 mendapat 52,85%. Perbandingan validasi lengkap ada di `Perbandingan_Validasi_BPNN.csv`.

BPNN 1 pada 9.121 baris uji: akurasi **49,68%**, macro-F1 **49,56%**, precision p **53,16%**, recall p **50,77%**, F1 p **51,94%**, ROC-AUC **0,4661**. Dari 4.885 baris aktual label p, model memberi label e pada 2.405. Matriks ada di `Matriks_Kebingungan_UCI.csv`, kurva dan data pendukung di `metrics.json`.

Pada pembagian ini, baseline yang selalu memilih p mencapai akurasi lebih tinggi dan macro-F1 lebih rendah dari BPNN 1. Hasil hanya mendukung demonstrasi klasifikasi pada data simulasi, bukan penilaian keamanan konsumsi. Penilaian model foto eksperimental Android didokumentasikan terpisah di `Foto_Spora_18/`.
