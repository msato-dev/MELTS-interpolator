import numpy as np
import pandas as pd
import json

# =========================
# 1. CSV読み込み
# =========================
df = pd.read_csv("csv/Liquid_mass.csv", index_col=0)
df.index = df.index.astype(float)
df.columns = df.columns.astype(float)

# =========================
# 2. (P, T, Z) に展開（欠損除外）
# =========================
P_list, T_list, Z_list = [], [], []

for P in df.index:
    for T in df.columns:
        z = df.loc[P, T]
        if pd.notna(z):
            P_list.append(P)
            T_list.append(T)
            Z_list.append(z)

P = np.array(P_list)
T = np.array(T_list)
Z = np.array(Z_list)

# =========================
# 3. 正規化
# =========================
P_mean, P_std = P.mean(), P.std()
T_mean, T_std = T.mean(), T.std()

Pn = (P - P_mean) / P_std
Tn = (T - T_mean) / T_std

# =========================
# 4. 設計行列（2変数4次）
# =========================
terms = [
    "1",
    "P", "T",
    "P^2", "P*T", "T^2",
    "P^3", "P^2*T", "P*T^2", "T^3",
    "P^4", "P^3*T", "P^2*T^2", "P*T^3", "T^4"
]

X = np.column_stack([
    np.ones_like(Pn),
    Pn, Tn,
    Pn**2, Pn*Tn, Tn**2,
    Pn**3, Pn**2*Tn, Pn*Tn**2, Tn**3,
    Pn**4, Pn**3*Tn, Pn**2*Tn**2, Pn*Tn**3, Tn**4
])

# =========================
# 5. 最小二乗フィット
# =========================
coeffs, *_ = np.linalg.lstsq(X, Z, rcond=None)

# =========================
# 6. 項名つきでJSON保存
# =========================
coeff_dict = {term: float(c) for term, c in zip(terms, coeffs)}

fit_data = {
    "polynomial_order": 4,
    "normalization": {
        "P_mean": float(P_mean),
        "P_std": float(P_std),
        "T_mean": float(T_mean),
        "T_std": float(T_std)
    },
    "coefficients": coeff_dict
}

with open("liquid_mass_fit.json", "w") as f:
    json.dump(fit_data, f, indent=2)
