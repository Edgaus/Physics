"""Figuras del concepto 'frente de electrones móvil': un solo píxel alargado de nanocolumnas con diámetro graduado
en x y un canal de polarización con V_th graduado en x. Todas esquemáticas: no son cálculos ni simulaciones."""
from dibujo_comun import plt, Rectangle, Polygon, C, metal
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch, Circle
from matplotlib.lines import Line2D
import numpy as np
OUT = "../figuras/"
GRAD = LinearSegmentedColormap.from_list("arcoiris", ["#2b59c3", "#00a8a8", "#2e9e3a", "#d8b400", "#e8731a"])
TI = "#7f8c99"; FILL = "#f3efe2"; ITO = "#cfe8f3"
XA, XB = 0.52, 0.66   # ventana activa de ejemplo (fracción de la longitud)


def corte_x():
    """Corte a lo largo de x (eje del gradiente)."""
    fig, ax = plt.subplots(figsize=(15, 6.4))
    Lx = 30.0
    ax.add_patch(Rectangle((0, 0), Lx, 0.8, fc=C["sub"], ec="none"))
    ax.add_patch(Rectangle((0, 0.8), Lx, 0.8, fc=C["buf"], ec="none"))
    for j in range(6):
        ax.add_patch(Rectangle((0, 1.6 + 0.5 * j / 6), Lx, 0.5 / 6, fc=C["cp"], alpha=0.3 + 0.13 * j, ec="none"))
    # gas solo dentro de la ventana
    ax.plot([0, Lx * XA], [1.85, 1.85], color=C["deg"], ls=(0, (1, 3)), lw=1.0, alpha=0.5)
    ax.plot([Lx * XB, Lx], [1.85, 1.85], color=C["deg"], ls=(0, (1, 3)), lw=1.0, alpha=0.5)
    ax.plot([Lx * XA, Lx * XB], [1.85, 1.85], color=C["deg"], ls=(0, (3, 2)), lw=2.4)
    ax.add_patch(Rectangle((0, 2.1), Lx, 0.3, fc=C["n"], ec="none"))
    ax.add_patch(Rectangle((0, 2.4), Lx, 0.08, fc=TI, ec="none"))
    ax.add_patch(Rectangle((0, 2.48), Lx, 2.0, fc=FILL, ec="none"))
    x = 0.4
    while x < Lx - 0.3:
        f = x / Lx
        d = 0.18 + 0.42 * f
        y0, yq, yt = 2.48, 3.3, 4.48
        ax.add_patch(Rectangle((x - d / 2, y0), d, yq - y0, fc=C["n"], ec="#777", lw=0.3))
        ax.add_patch(Rectangle((x - d / 2, yq), d, 0.24, fc=C["guia"], ec="none"))
        ax.add_patch(Rectangle((x - d / 2, yq + 0.09), d, 0.06, fc=GRAD(f), ec="none"))
        ax.add_patch(Rectangle((x - d / 2, yq + 0.24), d, yt - yq - 0.24, fc=C["p"], ec="#777", lw=0.3))
        x += 0.95
    ax.add_patch(Rectangle((0, 4.48), Lx, 0.22, fc=ITO, ec="none"))
    # trincheras de segmentación (cortan el canal en dedos)
    for xs in np.linspace(0, Lx, 16)[1:-1]:
        ax.add_patch(Rectangle((xs - 0.05, 1.0), 0.1, 1.42, fc="white", ec="none", zorder=6))
    # emisión
    xm0, xm1 = Lx * XA, Lx * XB
    for xx in np.linspace(xm0 + 0.4, xm1 - 0.4, 4):
        ax.annotate("", xy=(xx, 5.75), xytext=(xx, 4.85), arrowprops=dict(arrowstyle="-|>", color=GRAD((xm0 + xm1) / 2 / Lx), lw=2.4))
    ax.add_patch(Rectangle((xm0, 1.55), xm1 - xm0, 3.2, fc="none", ec=C["deg"], lw=1.6, ls="--", zorder=7))
    ax.text((xm0 + xm1) / 2, 5.85, "franja activa: solo aquí llegan electrones\n(se desliza a lo largo de ξ con V$_G$)",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color=C["txt"])
    ax.annotate("", xy=(xm1 + 3.5, 3.0), xytext=(xm1 + 0.3, 3.0), arrowprops=dict(arrowstyle="-|>", color=C["txt"], lw=1.8))
    ax.annotate("", xy=(xm0 - 3.5, 3.0), xytext=(xm0 - 0.3, 3.0), arrowprops=dict(arrowstyle="-|>", color=C["txt"], lw=1.8))
    ax.text(xm1 + 1.9, 3.15, "V$_G$ más negativo", ha="center", va="bottom", fontsize=8.5, zorder=9, bbox=dict(fc="white", ec="none", pad=1))
    ax.text(xm0 - 1.9, 3.15, "V$_G$ menos negativo", ha="center", va="bottom", fontsize=8.5, zorder=9, bbox=dict(fc="white", ec="none", pad=1))
    # barra de color
    xs = np.linspace(0, Lx, 101)
    for i in range(100):
        ax.add_patch(Rectangle((xs[i], 6.9), xs[1] - xs[0], 0.18, fc=GRAD(i / 99), ec="none"))
    ax.text(0, 7.15, "d ≈ 77 nm · poco In · azul ~460 nm", fontsize=8.5, color=C["azul"], fontweight="bold", va="bottom")
    ax.text(Lx, 7.15, "d ≈ 270 nm · más In · naranja ~630 nm", fontsize=8.5, color="#c05f10", fontweight="bold", va="bottom", ha="right")
    ax.text(Lx / 2, 7.15, "el diámetro d(ξ) crece a lo largo de ξ; periodo a = 400 nm fijo", fontsize=8.5, color=C["txt2"], va="bottom", ha="center")
    ax.annotate("", xy=(Lx, -0.35), xytext=(0, -0.35), arrowprops=dict(arrowstyle="-|>", color=C["txt2"]))
    ax.text(Lx / 2, -0.45, "ξ (a lo largo del píxel, L = 40 µm)", ha="center", va="top", fontsize=9, color=C["txt2"])
    items = [Patch(fc=C["buf"], ec="#777", label="GaN sustrato / buffer"), Patch(fc=C["cp"], label="canal AlGaN graduado"),
             Line2D([], [], color=C["deg"], ls=(0, (3, 2)), lw=2.4, label="gas de electrones (abierto)"),
             Line2D([], [], color=C["deg"], ls=(0, (1, 3)), lw=1.0, alpha=0.5, label="canal vacío (cerrado)"),
             Patch(fc="white", ec="#999", label="trinchera de segmentación"), Patch(fc=C["n"], label="n-GaN"),
             Patch(fc=TI, label="máscara de Ti"), Patch(fc=C["p"], label="p-GaN"), Patch(fc=ITO, label="ITO")]
    ax.legend(handles=items, loc="upper center", bbox_to_anchor=(0.5, -0.03), ncol=5, frameon=False, fontsize=8)
    ax.set_xlim(-0.3, Lx + 0.3); ax.set_ylim(-0.9, 7.6); ax.axis("off")
    fig.savefig(OUT + "figA_corte_transversal.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def superior():
    fig, ax = plt.subplots(figsize=(14, 6.4))
    Lx = 30.0
    # fuente, G_A, G_B, dedos de canal, píxel
    ax.add_patch(Rectangle((0, 0), Lx, 1.0, fc=C["metal"], ec="#8a6d10")); ax.text(-0.3, 0.5, "S (GND)", ha="right", va="center", fontsize=9, fontweight="bold")
    ax.add_patch(Rectangle((0, 1.2), Lx, 5.0, fc=C["cp"], alpha=0.35, ec="none"))
    # rebajes graduados: G_A más profundo a la izquierda (V_th bajo), G_B al revés
    for i in range(60):
        f = i / 59
        ax.add_patch(Rectangle((Lx * i / 60, 1.8), Lx / 60, 0.7, fc=C["metal"], alpha=0.35 + 0.65 * f, ec="none"))
        ax.add_patch(Rectangle((Lx * i / 60, 3.3), Lx / 60, 0.7, fc=C["metal"], alpha=1.0 - 0.65 * f, ec="none"))
    ax.add_patch(Rectangle((0, 1.8), Lx, 0.7, fc="none", ec="#8a6d10")); ax.add_patch(Rectangle((0, 3.3), Lx, 0.7, fc="none", ec="#8a6d10"))
    ax.text(-0.3, 2.15, "G$_A$ ← V$_G$", ha="right", va="center", fontsize=9, fontweight="bold")
    ax.text(-0.3, 3.65, "G$_B$ ← −V$_G$ + V$_0$", ha="right", va="center", fontsize=9, fontweight="bold")
    ax.text(Lx + 0.3, 2.15, "V$_{th,A}$ sube →", va="center", fontsize=8.5, color=C["txt2"])
    ax.text(Lx + 0.3, 3.65, "V$_{th,B}$ baja →", va="center", fontsize=8.5, color=C["txt2"])
    for xs in np.linspace(0, Lx, 16)[1:-1]:
        ax.plot([xs, xs], [1.2, 6.2], color="white", lw=2.2)
    ax.text(Lx + 0.3, 5.0, "dedos de canal\naislados (~µm)", va="center", fontsize=8.5, color=C["txt2"])
    # píxel
    ax.add_patch(Rectangle((0, 4.4), Lx, 3.6, fc=FILL, ec="#666"))
    x = 0.4
    while x < Lx - 0.2:
        f = x / Lx
        for yy in np.arange(4.75 + (0.41 if int(round(x / 0.95)) % 2 else 0), 7.8, 0.82):
            ax.add_patch(Circle((x, yy), 0.08 + 0.26 * f, fc=GRAD(f), ec="none"))
        x += 0.95
    ax.add_patch(Rectangle((Lx * XA, 1.2), Lx * (XB - XA), 6.8, fc="none", ec=C["deg"], lw=2, ls="--"))
    ax.text(Lx * (XA + XB) / 2, 8.15, "franja activa", ha="center", va="bottom", fontsize=9, fontweight="bold", color=C["deg"])
    ax.text(Lx + 0.3, 6.2, "píxel de nanocolumnas\n(ITO encima, V⁺)", va="center", fontsize=8.5, color=C["txt2"])
    ax.annotate("", xy=(Lx * XB + 4, 8.4), xytext=(Lx * XB + 0.3, 8.4), arrowprops=dict(arrowstyle="-|>", color=C["txt"], lw=1.5))
    ax.text(Lx * XB + 2.2, 8.6, "se desliza con V$_G$", ha="center", fontsize=8.5)
    ax.annotate("", xy=(Lx * 0.42, 4.3), xytext=(Lx * 0.42, 0.9), arrowprops=dict(arrowstyle="-|>", color=C["deg"], lw=1.4))
    ax.text(Lx * 0.42 - 0.3, 1.0, "e⁻: S → G$_A$ → G$_B$ → píxel", ha="right", va="bottom", fontsize=8, color=C["deg"])
    ax.set_xlim(-5, Lx + 7); ax.set_ylim(-0.4, 9.0); ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(OUT + "figC_vista_superior.png", dpi=180, bbox_inches="tight"); plt.close(fig)


def ventana():
    """Diagrama conceptual (no calculado): V_th,A(x), V_th,B(x) y la ventana para un V dado."""
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
    ax = axs[0]
    x = np.linspace(0, 1, 200)
    ax.plot(x, x, color=C["txt"], lw=2, label=r"$V_{th,A}(\xi)$  (G$_A$ recibe $V_G$)")
    ax.plot(x, x + 0.14, color=C["txt2"], lw=2, ls="--", label=r"umbral efectivo de G$_B$")
    V = 0.62
    ax.axhline(V, color=C["deg"], lw=1.5)
    ax.text(0.02, V + 0.02, r"$V_G$ en este instante", color=C["deg"], fontsize=9)
    ax.axvspan(V - 0.14, V, color=GRAD(V), alpha=0.25)
    ax.text(V - 0.07, 0.05, "franja\nactiva", ha="center", fontsize=9, fontweight="bold")
    ax.text(0.05, 0.45, r"G$_A$ abierta" + "\na la izquierda\n" + r"del frente $\xi_A$", fontsize=8.5, color=C["txt"])
    ax.text(0.80, 0.25, r"G$_B$ abierta" + "\na la derecha\n" + r"de $\xi_B$", fontsize=8.5, color=C["txt2"])
    ax.set_xlabel(r"posición $\xi$ a lo largo del píxel"); ax.set_ylabel("voltaje (unidades arbitrarias)")
    ax.set_xticks([]); ax.set_yticks([]); ax.legend(loc="upper left", fontsize=8, frameon=False, bbox_to_anchor=(0, 1.0))
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(-0.04, 1.02, "(a)", transform=ax.transAxes, ha="right", va="bottom", fontsize=11)
    ax = axs[1]
    t = np.linspace(0, 2, 400)
    pos = 0.5 + 0.43 * np.sin(2 * np.pi * t)
    for i in range(len(t) - 1):
        ax.plot(t[i:i + 2], pos[i:i + 2], color=GRAD(pos[i]), lw=3)
    ax.set_xlabel(r"tiempo (periodos de $V_G(t)$)"); ax.set_ylabel("posición de la franja → color")
    ax.set_yticks([0.07, 0.5, 0.93]); ax.set_yticklabels(["azul", "verde", "naranja"])
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(-0.04, 1.02, "(b)", transform=ax.transAxes, ha="right", va="bottom", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT + "figD_ventana_movil.png", dpi=180, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    corte_x(); superior(); ventana()
