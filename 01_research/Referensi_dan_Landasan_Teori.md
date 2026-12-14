# Tahap 01 — Landasan Teori Metode & Daftar Referensi Terverifikasi (Proyek Spora)

Dokumen ini memuat bahan riset teoretis mendalam (konsep, asumsi, rumus inti, hiperparameter penting, kelebihan, keterbatasan) serta daftar pustaka **format APA** yang telah diverifikasi keberadaannya untuk mendukung penyusunan Laporan PjBL Machine Learning (Dosen Pengampu: **Nurfalinda, S.T., M.Cs.**).

---

## 1. Perumusan Masalah & Kerangka *Supervised Classification*

Masalah klasifikasi kelayakan konsumsi jamur dimodelkan sebagai klasifikasi biner terawasi (*binary supervised classification*): diberikan vektor ciri morfologi dan ekologi $x_i \in \mathbb{R}^d$ (setelah *StandardScaler* dan *One-Hot Encoding*), model mempelajari pemetaan $f_\theta: \mathbb{R}^d \to [0, 1]$ untuk memperkirakan probabilitas $P(y_i = 1 \mid x_i)$, di mana:
- $y_i = 0$ merepresentasikan kelas **`e`** (*edible* menurut dataset),
- $y_i = 1$ merepresentasikan kelas **`p`** (*poisonous* atau status kelayakan konsumsi tidak diketahui).

Karena data `secondary_data.csv` disimulasikan dari **173 spesies induk** (`353` sampel per spesies), tantangan ilmiah utamanya adalah **generalisasi lintas spesies (*cross-species generalization*)** — yaitu memprediksi spesies yang **belum pernah muncul** selama pelatihan.

---

## 2. Landasan Teori Metode Utama: Multilayer Perceptron (MLP) / Backpropagation Neural Network (BPNN)

### 2.1 Arsitektur dan *Forward Propagation*
**Multilayer Perceptron (MLP)** adalah jaringan saraf tiruan *feedforward* yang terdiri atas lapisan masukan (*input layer*), satu atau lebih lapisan tersembunyi (*hidden layers*), dan lapisan keluaran (*output layer*) (Rumelhart, Hinton, & Williams, 1986; Goodfellow, Bengio, & Courville, 2016).

Untuk masukan $a^{(0)} = x \in \mathbb{R}^d$, komputasi maju pada setiap lapisan $l = 1, \dots, L-1$ adalah:
$$z^{(l)} = W^{(l)\top} a^{(l-1)} + b^{(l)}, \qquad a^{(l)} = g\!\left(z^{(l)}\right)$$
di mana $W^{(l)}$ adalah matriks bobot, $b^{(l)}$ vektor bias, dan $g(\cdot)$ fungsi aktivasi non-linear:
- **ReLU (*Rectified Linear Unit*):** $g(z) = \max(0, z)$ — komputasi cepat dan mengurangi masalah *vanishing gradient*.
- **Tanh (*Hyperbolic Tangent*):** $g(z) = \frac{e^z - e^{-z}}{e^z + e^{-z}} \in (-1, 1)$ — berpusat di nol (*zero-centered*), sering stabil pada data tabular terstandarisasi.

Pada lapisan keluaran klasifikasi biner ($L$), fungsi aktivasi **Sigmoid** memetakan logit $z^{(L)}$ menjadi probabilitas $\hat{y} \in (0, 1)$:
$$\hat{y} = \sigma\!\left(z^{(L)}\right) = \frac{1}{1 + e^{-z^{(L)}}}$$

### 2.2 Fungsi Kerugian (*Loss Function*) & Regularisasi L2
Pelatihan meminimalkan **Binary Cross-Entropy (Log-Loss)** dengan penalti regularisasi **L2 (*weight decay*)** sebesar $\alpha$:
$$\mathcal{L}(\theta) = -\frac{1}{N} \sum_{i=1}^{N} \left[ y_i \log(\hat{y}_i) + (1 - y_i) \log(1 - \hat{y}_i) \right] + \frac{\alpha}{2N} \sum_{l=1}^{L} \|W^{(l)}\|_F^2$$
Penalti L2 ($\alpha > 0$) membatasi besar bobot agar model tidak menghafal pola spesifik 147 spesies latih (*overfitting*).

### 2.3 *Backpropagation* (Aturan Rantai / *Chain Rule*) & Optimizer Adam
Algoritma **Backpropagation** (Rumelhart et al., 1986) menghitung gradien fungsi kerugian terhadap setiap bobot dari lapisan akhir mundur ke lapisan awal:
$$\delta^{(L)} = \frac{\partial \mathcal{L}}{\partial z^{(L)}} = \frac{\hat{y} - y}{N}$$
$$\frac{\partial \mathcal{L}}{\partial W^{(l)}} = a^{(l-1)} \delta^{(l)\top} + \frac{\alpha}{N} W^{(l)}, \qquad \delta^{(l-1)} = \left(W^{(l)} \delta^{(l)}\right) \odot g'\!\left(z^{(l-1)}\right)$$
Pembaruan bobot dilakukan menggunakan optimizer **Adam** (*Adaptive Moment Estimation*; Kingma & Ba, 2015) yang menggabungkan momen pertama (rata-rata gradien eksponensial $m_t$) dan momen kedua (variansi gradien $v_t$):
$$m_t = \beta_1 m_{t-1} + (1 - \beta_1) g_t, \qquad v_t = \beta_2 v_{t-1} + (1 - \beta_2) g_t^2$$
$$\theta_{t+1} = \theta_t - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$$

### 2.4 Asumsi, Hiperparameter Penting, Kelebihan & Keterbatasan BPNN/MLP
- **Asumsi:** Fitur numerik telah distandardisasi (skala seragam agar gradien tidak timpang); fitur kategorikal telah dikodekan numerik (*One-Hot*); data latih mewakili variasi fitur yang relevan terhadap target.
- **Hiperparameter Kritis:** `hidden_layer_sizes` (kapasitas representasi), `activation` (`relu`/`tanh`), `alpha` (regularisasi L2 pengendali *overfitting*), `learning_rate_init` ($\eta$), `batch_size`, `max_iter`, dan `early_stopping`.
- **Kelebihan:** Mampu memodelkan hubungan non-linear kompleks antar kombinasi ciri morfologi; bobot terlatih sangat ringkas diekspor ke JSON/ONNX untuk inferensi cepat & *offline* di web/Android.
- **Keterbatasan:** Sensitif terhadap skala fitur dan hiperparameter; mudah *overfit* pada data tabular berkelompok bila regularisasi lemah; interpretabilitas lebih rendah dibanding model linear atau pohon keputusan (*black-box*).

---

## 3. Landasan Teori Metode Pendukung & Baseline Pembanding

### 3.1 Random Forest (Seleksi Fitur & Baseline Ensemble)
**Random Forest** (Breiman, 2001) adalah metode *ensemble bagging* yang menggabungkan $T$ pohon keputusan (*Decision Trees*) yang masing-masing dilatih pada sampel *bootstrap* dengan pemilihan subset fitur acak pada tiap pemecahan simpul (*split*) berdasarkan penurunan ketidakmurnian **Gini**:
$$G(S) = 1 - \sum_{c \in \{0,1\}} p_c^2$$
Dalam proyek ini, Random Forest berperan ganda:
1. **Seleksi Fitur melalui *Permutation Importance*** pada 5-Fold `StratifiedGroupKFold`: mengukur penurunan rata-rata skor `Macro-F1` ketika nilai satu fitur diacak pada fold validasi. Nilai positif menandakan fitur benar-benar berkontribusi pada generalisasi antarspesies.
2. **Baseline Pembanding Ensemble** langsung terhadap metode utama MLP/BPNN.

### 3.2 Logistic Regression (Baseline Linear)
**Logistic Regression** memodelkan log-odds kelas `p` secara linear:
$$\log\!\left(\frac{P(y=1 \mid x)}{1 - P(y=1 \mid x)}\right) = w^\top x + b$$
dengan regularisasi L2 ($C = 1/\lambda$). Model ini wajib dijadikan baseline (sesuai panduan PjBL Bagian 4.3) untuk menguji apakah kompleksitas non-linear MLP/BPNN benar-benar memberikan keuntungan dibanding batas keputusan linear.

### 3.3 Validasi Anti-*Data Leakage*: `StratifiedGroupKFold`
Berbeda dari $K$-Fold acak, **`StratifiedGroupKFold`** memastikan dua syarat terpenuhi serentak:
1. Seluruh baris dari **satu spesies yang sama** berada di satu fold saja (tidak terpecah antara latih dan validasi).
2. Proporsi kelas `e` vs `p` tetap seimbang antar fold.

### 3.4 Pengenal Foto Android (Model Terpisah — Bab Pendukung)
Untuk fitur kamera APK Android, digunakan arsitektur **Transfer Learning**: ekstraktor fitur **MobileNetV2** (*frozen*, pretrained ImageNet; Sandler et al., 2018) menghasilkan vektor *embedding* $1.280$ dimensi (ternormalisasi $L_2$), lalu diklasifikasikan oleh kepala **BPNN 128** (`1280 → 128 → 18 spesies`, aktivasi ReLU & Softmax) dengan mekanisme **ambang penolakan (*confidence threshold* + *margin top-1/top-2*)** untuk menolak objek di luar 18 spesies.

---

## 4. Daftar Pustaka Terverifikasi (Format APA 7th Edition)

1. Breiman, L. (2001). Random forests. *Machine Learning*, 45(1), 5–32. https://doi.org/10.1023/A:1010933404324
2. Goodfellow, I., Bengio, Y., & Courville, A. (2016). *Deep learning*. MIT Press. https://www.deeplearningbook.org/
3. Hardin, P. (1999). *Mushrooms & toadstools*. Zondervan.
4. Kingma, D. P., & Ba, J. (2015). Adam: A method for stochastic optimization. *Proceedings of the 3rd International Conference on Learning Representations (ICLR 2015)*. https://arxiv.org/abs/1412.6980
5. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
6. Pemerintah Republik Indonesia. (2022). *Undang-Undang Republik Indonesia Nomor 27 Tahun 2022 tentang Pelindungan Data Pribadi*. Lembaran Negara Republik Indonesia Tahun 2022 Nomor 196.
7. Rumelhart, D. E., Hinton, G. E., & Williams, R. J. (1986). Learning representations by back-propagating errors. *Nature*, 323(6088), 533–536. https://doi.org/10.1038/323533a0
8. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2: Inverted residuals and linear bottlenecks. *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*, 4510–4520. https://doi.org/10.1109/CVPR.2018.00474
9. Wagner, D., Heider, D., & Hattab, G. (2021a). Mushroom data creation, curation, and simulation to support classification tasks. *Scientific Reports*, 11, 8134. https://doi.org/10.1038/s41598-021-87602-3
10. Wagner, D., Heider, D., & Hattab, G. (2021b). *Secondary Mushroom* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5FP5Q
