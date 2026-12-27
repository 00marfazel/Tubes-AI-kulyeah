import platform

# Penangkal bug _wmi_query pada Python 3.14 di Windows
platform._syscache_wmi = lambda *args, **kwargs: ""
platform._wmi_query = lambda *args, **kwargs: ("10.0.22631", "1", "AMD64", 0, 0)

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv("all_months_jabodetabek_bandung_200.csv", sep=";", encoding="utf-8-sig")
target = "Perkiraan Ongkos Kirim"
num_cols = ["total_qty", "total_weight_gr", "total_returned_qty", "Total Diskon", "num_product_categories"]
cat_cols = ["Status Pesanan", "Opsi Pengiriman", "Metode Pembayaran", "Provinsi"]

X = df[num_cols + cat_cols]
y = pd.to_numeric(df[target], errors="coerce")

prep = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=3), cat_cols),
])

kf = KFold(n_splits=5, shuffle=True, random_state=42)

print("=== Detail Skor per Lipatan (Fold) - Linear Regression ===")
for fold, (train_idx, val_idx) in enumerate(kf.split(X), start=1):
    pipe = Pipeline([("prep", prep), ("model", LinearRegression())])
    pipe.fit(X.iloc[train_idx], y.iloc[train_idx])
    pred = pipe.predict(X.iloc[val_idx])
    rmse = np.sqrt(mean_squared_error(y.iloc[val_idx], pred))
    r2 = r2_score(y.iloc[val_idx], pred)
    print(f"Fold {fold}: RMSE = Rp {rmse:,.2f} | R^2 = {r2:.4f} | Max |Pred| = Rp {np.abs(pred).max():,.2f}")

    if rmse > 50000:
        err = np.abs(y.iloc[val_idx].values - pred)
        idx_terburuk = val_idx[np.argmax(err)]
        print(f"   -> Biang kerok di Fold {fold}: order_id={df.iloc[idx_terburuk]['order_id']}, "
              f"berat={df.iloc[idx_terburuk]['total_weight_gr']} gr, "
              f"ongkir_aktual=Rp {y.iloc[idx_terburuk]:,.0f}, "
              f"prediksi=Rp {pred[np.argmax(err)]:,.0f}, "
              f"opsi={df.iloc[idx_terburuk]['Opsi Pengiriman']}")