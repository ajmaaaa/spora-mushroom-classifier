# Tahap 04 — Pemodelan, Uji Ablasi, Baseline & Hyperparameter Tuning

- [`02_pemodelan_dan_tuning.ipynb`](02_pemodelan_dan_tuning.ipynb) — Notebook eksperimen lengkap: seleksi fitur Random Forest 5-Fold CV, uji ablasi 5 himpunan fitur, perbandingan metode utama (BPNN/MLP) vs baseline (`Dummy`, `LogisticRegression`, `RandomForest`), `GridSearchCV` pada `StratifiedGroupKFold(5)`, serta implementasi inti *forward & backpropagation* BPNN dari nol (NumPy) + *gradient checking*.
- `artifacts/` — pipeline terlatih (`.joblib`), tabel CSV hasil ablasi, hasil `GridSearchCV`, perbandingan model CV, dan `modeling_summary_pjbl.json`.
- `figures/` — 5 grafik resolusi tinggi (300 DPI) untuk Laporan & PPT.
