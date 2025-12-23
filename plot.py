import numpy as np
import pandas as pd
import json
import matplotlib.pyplot as plt

# =========================
# 1. JSON読み込み
# =========================
with open("liquid_mass_fit.json") as f:
    fit = json.load(f)

coef = fit["coefficients"]
norm = fit["normalization"]

P_mean, P_std = norm["P_mean"], norm["P_std"]
T_mean, T_std = norm["T_mean"], norm["T_std"]

# =========================
# 2. 評価関数（可読性重視）
# =========================
def f(P, T):
    Pn = (P - P_mean) / P_std
    Tn = (T - T_mean) / T_std

    return (
        coef["1"]
        + coef["P"] * Pn
        + coef["T"] * Tn
        + coef["P^2"] * Pn**2
        + coef["P*T"] * Pn*Tn
        + coef["T^2"] * Tn**2
        + coef["P^3"] * Pn**3
        + coef["P^2*T"] * Pn**2*Tn
        + coef["P*T^2"] * Pn*Tn**2
        + coef["T^3"] * Tn**3
        + coef["P^4"] * Pn**4
        + coef["P^3*T"] * Pn**3*Tn
        + coef["P^2*T^2"] * Pn**2*Tn**2
        + coef["P*T^3"] * Pn*Tn**3
        + coef["T^4"] * Tn**4
    )

# =========================
# 3. 実データ読み込み
# =========================
df = pd.read_csv("csv/Liquid_mass.csv", index_col=0)
df.index = df.index.astype(float)
df.columns = df.columns.astype(float)

# =========================
# 4. 描画
# =========================
P0 = 200.0

T_plot = np.linspace(800, 1500, 400)
Z_plot = f(P0, T_plot)

T_obs = df.columns.values
Z_obs = df.loc[P0].values
mask = ~np.isnan(Z_obs)

plt.figure()
plt.plot(T_plot, Z_plot, label="Polynomial fit")
plt.scatter(T_obs[mask], Z_obs[mask], zorder=3, label="Observed data")
plt.xlabel("Temperature")
plt.ylabel("Liquid mass")
plt.title(f"Pressure = {P0}")
plt.legend()
plt.show()
