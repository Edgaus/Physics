import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
C = dict(cp="#a7b6c9", sub="#d9d9d9", buf="#e6e6e6", algan="#a7b6c9", n="#f1e3c6", p="#f6d3d3", tj="#3a3a3a",
         azul="#257de0", cian="#00b894", verde="#008a17", metal="#c9a227", deg="#ec4647", guia="#efe9f7",
         txt="#191919", txt2="#555555")
# Capas (y0, y1, clave, nombre) en unidades de dibujo (no a escala)
CAPAS = [
    (0.0, 1.0, "sub", "1 Sustrato GaN (0001)"),
    (1.0, 2.0, "buf", "2 GaN aislante (buffer)"),
    (2.0, 2.3, "cp", "3 Canal CP1: AlGaN graduado 0→x₁"),
    (2.3, 3.15, "n", "4 n-AlGaN (revestimiento)"),
    (3.15, 3.35, "azul", "5 Guía + pozo azul"),
    (3.35, 3.6, "p", "6 p-AlGaN + p-GaN"),
    (3.6, 3.7, "tj", "7 Unión túnel UT1"),
    (3.7, 4.0, "cp", "8a Canal CP2: AlGaN graduado 0→x₂"),
    (4.0, 4.2, "n", "8b n-AlGaN"),
    (4.2, 4.4, "cian", "9 Guía + pozo cian"),
    (4.4, 4.65, "p", "10 p-AlGaN + p-GaN"),
    (4.65, 4.75, "tj", "11 Unión túnel UT2"),
    (4.75, 5.05, "cp", "12a Canal CP3: AlGaN graduado 0→x₃"),
    (5.05, 5.25, "n", "12b n-AlGaN"),
    (5.25, 5.45, "verde", "13 Guía + pozo verde"),
    (5.45, 5.7, "p", "14 p-AlGaN + p-GaN"),
    (5.7, 5.8, "tj", "15 Unión túnel UT3"),
    (5.8, 6.1, "n", "16 n-GaN (contacto C4)"),
]
Y_2DEG = 2.17

def columna(ax, xa, xb, htop, y0=0.0):
    """Dibuja la pila entre xa y xb desde y0 hasta htop."""
    for a, b, k, _ in CAPAS:
        lo, hi = max(a, y0), min(b, htop)
        if hi <= lo:
            continue
        if k in ("azul", "cian", "verde"):
            ax.add_patch(Rectangle((xa, lo), xb - xa, hi - lo, fc=C["guia"], ec="none"))
            m = (lo + hi) / 2
            if b <= htop:
                ax.add_patch(Rectangle((xa, m - 0.035), xb - xa, 0.07, fc=C[k], ec="none"))
        elif k == "tj":
            ax.add_patch(Rectangle((xa, lo), xb - xa, hi - lo, fc=C["tj"], ec="none", hatch="////", lw=0))
        elif k == "cp":
            n = 6
            for j in range(n):
                y_a = lo + (hi - lo) * j / n; y_b = lo + (hi - lo) * (j + 1) / n
                ax.add_patch(Rectangle((xa, y_a), xb - xa, y_b - y_a, fc=C["cp"], alpha=0.35 + 0.65 * j / (n - 1), ec="none"))
            if hi - lo > 0.15:
                ax.plot([xa, xb], [(a + b) / 2, (a + b) / 2], color=C["deg"], ls=(0, (3, 2)), lw=1.4, zorder=5)
        else:
            ax.add_patch(Rectangle((xa, lo), xb - xa, hi - lo, fc=C[k], ec="none"))

def metal(ax, xa, xb, y, h=0.18, etiqueta=None, dy=0.12, fs=8.5, peso="bold"):
    ax.add_patch(Rectangle((xa, y), xb - xa, h, fc=C["metal"], ec="#8a6d10", lw=0.6, zorder=6))
    if etiqueta:
        ax.text((xa + xb) / 2, y + h + dy, etiqueta, ha="center", va="bottom", fontsize=fs, fontweight=peso, color=C["txt"], zorder=7)

def destello(ax, x, y, color, r=0.35):
    import numpy as np
    for ang in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        ax.plot([x + 0.12 * np.cos(ang), x + r * np.cos(ang)], [y + 0.12 * np.sin(ang), y + r * np.sin(ang)], color=color, lw=1.6, zorder=8)
    ax.plot(x, y, "o", ms=5, color=color, zorder=9)
