# Figuras S1 (ajuste) y S6a (3 vs 2 nm). Correr en la carpeta "Rainbow LED" (lee Sekiguchi_data.txt y S1_lambda_d.npz)
# y crear antes una carpeta figuras/. Datos de S6a: salida de s6.py con Lw = 30 y 20 Å.
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
from matplotlib import pyplot as plt
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "lines.linewidth": 1.8, "savefig.bbox": "tight"})

# ---------- Figura S1: ajuste x_In(d) y lambda(d) ----------
df = pd.read_csv("Sekiguchi_data.txt", sep=r"\s+")
a, al = 400, np.radians(35); r, lGa, lIn = 0.7915, 376.4, 48.05
def xm(d):
    s = (a - d)/np.tan(al); lI = np.minimum(lIn, s); lG = np.minimum(lGa, s)
    In = r*(1 + 4*lI*np.tan(al)/(np.pi*d)); Ga = 1 + 4*lG*np.tan(al)/(np.pi*d)
    return In/(In + Ga)
dat = np.load("S1_lambda_d.npz")
dd = np.linspace(60, 300, 300)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
ax[0].plot(df.Diametro, df.X_In, "o", color="0.25", ms=5, label="Sekiguchi 2010 (Fig. 3a)")
ax[0].plot(dd, xm(dd), color="#1f6fb2", label="modelo, ec. de incorporación")
ax[0].axvspan(60, 136, color="0.9", zorder=0); ax[0].text(64, 0.345, "extrapolación", fontsize=8, color="0.4")
ax[0].set_xlabel("diámetro $d$ (nm)"); ax[0].set_ylabel(r"$x_\mathrm{In}$"); ax[0].legend(frameon=False, fontsize=8, loc="lower right")
ax[0].set_title("(a)", loc="left", fontsize=10)
ax[1].plot(dat["d"], dat["lam"], "-", color="#1f6fb2", label=r"pozo 3 nm, $f_\mathrm{pol}=0.55$")
ax[1].plot([137, 270], [479, 632], "s", color="0.25", ms=6, label="Sekiguchi 2010 (EL)")
ax[1].axvspan(60, 136, color="0.9", zorder=0)
ax[1].set_xlabel("diámetro $d$ (nm)"); ax[1].set_ylabel(r"$\lambda$ (nm)"); ax[1].legend(frameon=False, fontsize=8, loc="upper left")
ax[1].set_title("(b)", loc="left", fontsize=10)
plt.tight_layout(); plt.savefig("figuras/fig_S1_ajuste.pdf"); plt.savefig("figuras/fig_S1_ajuste.png", dpi=200)

# ---------- Figura S6a: lambda(J) para pozo de 3 y 2 nm ----------
J = [10, 30, 100]
datos = {  # resultados de s6.py con tu solver (f_pol = 0.55)
 ("azul", 3): [455.6, 452.7, 448.2], ("cian", 3): [483.7, 480.4, 475.1], ("verde", 3): [524.2, 520.2, 513.9],
 ("azul", 2): [462.1, 460.9, 459.0], ("cian", 2): [496.6, 495.2, 493.0], ("verde", 2): [531.8, 530.2, 527.6]}
col = {"azul": "#2b59c3", "cian": "#119da4", "verde": "#3a9d23"}
fig, ax = plt.subplots(figsize=(4.8, 3.6))
for (c, L), lam in datos.items():
    ax.plot(J, lam, "o-" if L == 3 else "s--", color=col[c], ms=4,
            label=f"{c}, $L_w$ = {L} nm")
ax.set_xscale("log"); ax.set_xticks(J); ax.set_xticklabels([str(j) for j in J])
ax.set_xlabel(r"$J$ (A/cm$^2$)"); ax.set_ylabel(r"$\lambda$ (nm)")
ax.legend(frameon=False, fontsize=7, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.22))
plt.savefig("figuras/fig_S6a_Lw.pdf"); plt.savefig("figuras/fig_S6a_Lw.png", dpi=200)
print("ok")
