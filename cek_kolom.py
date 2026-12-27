import platform

# Penangkal bug _wmi_query pada Python 3.14 di Windows
platform._syscache_wmi = lambda *args, **kwargs: ""
platform._wmi_query = lambda *args, **kwargs: ("10.0.22631", "1", "AMD64", 0, 0)

import os
import pandas as pd

file_csv = "all_months_clean.csv"

print("=== 15 baris mentah pertama ===")
with open(file_csv, "r", encoding="utf-8", errors="replace") as f:
    for i in range(15):
        line = f.readline()
        if not line:
            break
        print(f"{i+1}: {line.rstrip()}")

print("\n=== File di Clean_Dataset ===")
if os.path.isdir("Clean_Dataset"):
    print(os.listdir("Clean_Dataset"))

print("\n=== Coba baca dengan deteksi pemisah & skip baris bermasalah ===")
for skip in [0, 1, 2, 3, 4, 5]:
    try:
        df = pd.read_csv(file_csv, sep=None, engine="python", skiprows=skip, on_bad_lines="skip")
        print(f"skiprows={skip} -> shape={df.shape}, kolom={df.columns.tolist()[:6]}")
        break
    except Exception as e:
        print(f"skiprows={skip} gagal: {e}")