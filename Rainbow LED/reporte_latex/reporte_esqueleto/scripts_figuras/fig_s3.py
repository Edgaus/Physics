# Figura S3 a partir de la salida de test.ipynb (commit 946b31d, pasos de 0.25 V)
import numpy as np
import matplotlib; matplotlib.use("Agg")
from matplotlib import pyplot as plt
from s3_data import VG, ns
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "lines.linewidth": 1.6, "savefig.bbox": "tight"})
t = np.array(sorted(ns))
Vth = np.array([np.interp(0.1, np.array(ns[k])[::-1], VG[::-1]) for k in t])
K, a = np.polyfit(t**2, Vth, 1); K = -K
Kan = 3.10e-3                       # q N_pi / (2 eps), N_pi = |dP|/(q 40 nm)
cm = plt.cm.Blues(np.linspace(0.35, 1.0, len(t)))

fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
for c, k in zip(cm, t):
    n = np.array(ns[k]); m = n > 0
    ax[0].semilogy(VG[m], n[m]*1e12, "-", color=c, label=f"{k} nm")
ax[0].axhline(1e11, color="0.5", ls=":", lw=1, label=r"$n_s=10^{11}$ cm$^{-2}$")
ax[0].set_xlim(1.05, -5); ax[0].set_ylim(1e10, 2e13)
ax[0].set_xlabel(r"$V_G$ (V)"); ax[0].set_ylabel(r"$n_s$ (cm$^{-2}$)")
ax[0].legend(frameon=False, fontsize=7, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0),
             handlelength=1.2, columnspacing=0.8, title=r"espesor $t$", title_fontsize=7.5)

tt = np.linspace(0, 42, 200)
ax[1].plot(t, Vth, "o", color="0.2", ms=5, label="Schrödinger–Poisson")
ax[1].plot(tt, a - K*tt**2, color="#1f6fb2", label=fr"ajuste ${a:.2f}-{K*1e3:.2f}\times10^{{-3}}\,t^2$")
ax[1].plot(tt, a - Kan*tt**2, "--", color="#c0392b", lw=1.2, label=r"curvatura analítica $qN_\pi/2\varepsilon$")
ax[1].set_xlabel(r"espesor bajo la compuerta $t$ (nm)"); ax[1].set_ylabel(r"$V_\mathrm{th}$ (V)")
ax[1].legend(frameon=False, fontsize=7.5, loc="lower left")

xi = np.linspace(0, 1, 200); t1, t2 = 15, 35
tx = np.sqrt(t1**2 + (t2**2 - t1**2)*xi)
ax2 = ax[2].twinx(); ax2.spines["right"].set_visible(True)
ax[2].plot(40*xi, tx, color="0.2", label=r"$t(\xi)$")
ax2.plot(40*xi, a - K*tx**2, color="#1f6fb2", label=r"$V_\mathrm{th}(\xi)$")
ax[2].set_xlabel(r"posición en el píxel $\xi$ ($\mu$m)"); ax[2].set_ylabel(r"$t$ (nm)")
ax2.set_ylabel(r"$V_\mathrm{th}$ (V)", color="#1f6fb2"); ax2.tick_params(axis="y", colors="#1f6fb2")
ax[2].text(20, 16, r"$t=\sqrt{t_1^2+(t_2^2-t_1^2)\,\xi/L}$", fontsize=8, ha="center")
for A, L in zip(ax, "abc"): A.text(-0.02, 1.02, f"({L})", transform=A.transAxes, ha="right", va="bottom", fontsize=10)
plt.tight_layout(); plt.savefig("figuras/fig_S3_Vth.pdf"); plt.savefig("figuras/fig_S3_Vth.png", dpi=200)
print("a=%.3f K=%.3e  Vth(xi=0)=%.2f Vth(xi=L)=%.2f" % (a, K, a-K*t1**2, a-K*t2**2))
