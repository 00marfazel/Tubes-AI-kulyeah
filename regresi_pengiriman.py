import csv, math, random

FILE_DATA = "all_months_shopee_jne_150_excel.csv"
JARAK_JKT = {"BDG": 139.0, "JKT": 0.0, "DPK": 33.0, "BGR": 64.0, "TGR": 34.0, "BKS": 26.0}

def wilayah(kota):
    s = str(kota).upper()
    for k, v in [("BANDUNG","BDG"),("CIMAHI","BDG"),("JAKARTA","JKT"),("DEPOK","DPK"),("BOGOR","BGR"),("TANGERANG","TGR"),("BEKASI","BKS")]:
        if k in s: return v

def latih(X, y, lr=0.05, ulang=3000):
    n, p = len(X), len(X[0])
    rata = [sum(r[j] for r in X) / n for j in range(p)]
    std = [math.sqrt(sum((r[j]-rata[j])**2 for r in X) / n) or 1.0 for j in range(p)]
    Z = [[(r[j]-rata[j])/std[j] for j in range(p)] for r in X]
    b0, b = 0.0, [0.0]*p
    for _ in range(ulang):
        g0, g = 0.0, [0.0]*p
        for i in range(n):
            e = (b0 + sum(b[j]*Z[i][j] for j in range(p))) - y[i]
            g0 += e
            for j in range(p): g[j] += e * Z[i][j]
        b0 -= lr * 2 * g0 / n
        for j in range(p): b[j] -= lr * 2 * g[j] / n
    return rata, std, b0, b

def jalan(nama, data):
    acak = random.Random(42)
    idx = list(range(len(data)))
    acak.shuffle(idx)
    uji_idx = set(idx[:round(len(data)*0.2)])
    latih_d = [data[i] for i in idx if i not in uji_idx]
    uji_d = [data[i] for i in idx if i in uji_idx]

    rata, std, b0, b = latih([x for x,_ in latih_d], [y for _,y in latih_d])
    pred = [b0 + sum(b[j]*((x[j]-rata[j])/std[j]) for j in range(4)) for x,_ in uji_d]
    asli = [y for _,y in uji_d]

    e = [a - p for a, p in zip(asli, pred)]
    mae = sum(abs(x) for x in e) / len(e)
    mse = sum(x*x for x in e) / len(e)
    rmse = math.sqrt(mse)

    tot_y = sum(y for _,y in data)
    tot_km = sum(x[3] for x,_ in data)
    print(f"{nama} | rata=Rp {tot_y/len(data):,.2f} | /km=Rp {tot_y/tot_km:,.2f} | MAE={mae:,.2f} | MSE={mse:,.2f} | RMSE={rmse:,.2f}")
    for a, p in zip(asli[:3], pred[:3]):
        print(f"   asli={a:,.0f} -> pred={p:,.2f}")

spx, jne = [], []
with open(FILE_DATA, "r", encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        w = wilayah(r.get("Kota/Kabupaten", ""))
        if w not in JARAK_JKT: continue
        try:
            item = ([float(r["total_qty"]), float(r["total_weight_gr"]), float(r["num_product_categories"]), JARAK_JKT[w]], float(r["Perkiraan Ongkos Kirim"]))
        except (KeyError, ValueError, TypeError): continue
        (jne if "jne" in (r.get("Opsi Pengiriman") or "").lower() else spx).append(item)

jalan("SPX", spx)
jalan("JNE", jne)