"""Figuras del diseño final: píxeles láser de nanocolumnas InGaN crecidas por SAG (MBE con máscara de Ti),
con la compuerta de polarización integrada bajo cada píxel. Esquemáticas, no a escala; sin cálculos."""
from dibujo_comun import plt, Rectangle, Polygon, C, metal, destello
from matplotlib.patches import Patch, Circle
from matplotlib.lines import Line2D
import numpy as np
OUT = "../figuras/"
PIX = [("azul", C["azul"], 0.55, "~450 nm"), ("cian", C["cian"], 0.75, "~480 nm"), ("verde", C["verde"], 0.95, "~520 nm")]
TI = "#7f8c99"; FILL = "#f3efe2"; ITO = "#cfe8f3"


def columna_nc(ax, xc, d, y0, y_qw, ytop, col):
    """Una nanocolumna: n-GaN, pozos InGaN, p-AlGaN/p-GaN."""
    ax.add_patch(Rectangle((xc - d / 2, y0), d, y_qw - y0, fc=C["n"], ec="#777", lw=0.4, zorder=4))
    ax.add_patch(Rectangle((xc - d / 2, y_qw), d, 0.28, fc=C["guia"], ec="none", zorder=4))
    ax.add_patch(Rectangle((xc - d / 2, y_qw + 0.11), d, 0.06, fc=col, ec="none", zorder=5))
    ax.add_patch(Rectangle((xc - d / 2, y_qw + 0.28), d, ytop - y_qw - 0.28, fc=C["p"], ec="#777", lw=0.4, zorder=4))
    ax.plot([xc - d / 2, xc - d / 2, xc + d / 2, xc + d / 2], [y0, ytop, ytop, y0], color="#777", lw=0.4, zorder=5)


def pila():
    fig, ax = plt.subplots(figsize=(13.5, 7.4))
    # base plana
    base = [(0.0, 0.8, C["sub"], "1 Sustrato GaN (0001)", "base de baja densidad de defectos"),
            (0.8, 1.6, C["buf"], "2 GaN aislante (buffer)", "no conduce: el único camino es el canal"),
            (1.6, 2.05, "cp", "3 Canal: AlGaN graduado 0 → 0.25", "electrones por polarización (crecimiento plano)"),
            (2.05, 2.27, "baja", "4 Bajada: AlGaN 0.25 → 0 + Si", "Si 6×10¹⁸ cm⁻³ anula la carga de polarización: sin barrera (S2)"),
            (2.27, 2.4, C["n"], "5 n-GaN delgado", "semilla de las nanocolumnas, conectada al canal"),
            (2.4, 2.5, TI, "6 Máscara de Ti (red triangular)", "fija d(ξ); periodo a = 400 nm fijo")]
    ETIQ_Y = {"3": 1.66, "4": 1.96, "5": 2.24, "6": 2.52}
    for y0, y1, fc, nom, fun in base:
        if fc == "cp":
            for j in range(6):
                ax.add_patch(Rectangle((0, y0 + (y1 - y0) * j / 6), 6, (y1 - y0) / 6, fc=C["cp"], alpha=0.3 + 0.13 * j, ec="none"))
            ax.plot([0, 6], [y0 + 0.6 * (y1 - y0)] * 2, color=C["deg"], ls=(0, (3, 2)), lw=1.4, zorder=5)
        elif fc == "baja":
            for j in range(4):
                ax.add_patch(Rectangle((0, y0 + (y1 - y0) * j / 4), 6, (y1 - y0) / 4, fc=C["cp"], alpha=0.95 - 0.2 * j, ec="none"))
            for xs in np.arange(0.15, 6, 0.3):
                ax.plot(xs, (y0 + y1) / 2, marker="+", color="#555", ms=4, mew=0.8, zorder=5)
        else:
            ax.add_patch(Rectangle((0, y0), 6, y1 - y0, fc=fc, ec="none"))
        bold = fc in ("cp", "baja")
        yl = ETIQ_Y.get(nom[0], (y0 + y1) / 2)
        if abs(yl - (y0 + y1) / 2) > 0.02:
            ax.plot([6.02, 6.22], [(y0 + y1) / 2, yl], color=C["txt2"], lw=0.6)
        ax.text(6.3, yl, nom, va="center", fontsize=9.5, fontweight="bold" if bold else "normal")
        ax.text(12.6, yl, fun, va="center", fontsize=8.5, color=C["txt2"])
    # nanocolumnas
    ax.add_patch(Rectangle((0, 2.5), 6, 2.35, fc=FILL, ec="none"))
    for i, xc in enumerate(np.arange(0.5, 6, 1.0)):
        columna_nc(ax, xc, 0.5, 2.5, 3.3, 4.6, C["verde"] if False else C["cian"])
    ax.add_patch(Rectangle((0, 4.6), 6, 0.25, fc=ITO, ec="none"))
    ax.add_patch(Rectangle((2.2, 4.85), 1.6, 0.18, fc=C["metal"], ec="#8a6d10", lw=0.5))
    capas_nc = [(2.5, 3.3, "7 Nanocolumna n-GaN", "crece solo en las aberturas"),
                (3.3, 3.58, "8 Pozo InGaN de 3 nm (In según d)", "más diámetro → más In → más rojo"),
                (3.58, 4.6, "9 p-AlGaN (bloqueo) + p-GaN", "lado p de cada nanocolumna"),
                (4.6, 4.85, "10 Relleno + ITO transparente", "planariza y une los extremos p (V⁺)"),
                (4.85, 5.03, "11 Pad metálico", "fuera del área de emisión")]
    for y0, y1, nom, fun in capas_nc:
        bold = "Pozo" in nom
        ax.text(6.3, (y0 + y1) / 2, nom, va="center", fontsize=9.5, fontweight="bold" if bold else "normal")
        ax.text(12.6, (y0 + y1) / 2, fun, va="center", fontsize=8.5, color=C["txt2"])
    ax.add_patch(Rectangle((0, 0), 6, 5.03, fc="none", ec="#666", lw=0.8))
    ax.annotate("", xy=(1.5, 2.0 + 3.3), xytext=(0.5, 5.3), arrowprops=dict(arrowstyle="<->", color=C["txt2"]))
    ax.text(1.0, 5.4, "periodo a", ha="center", fontsize=8.5, color=C["txt2"])
    ax.annotate("", xy=(3.75, 4.2), xytext=(3.25, 4.2), arrowprops=dict(arrowstyle="<->", color=C["txt"], lw=1))
    ax.text(3.5, 4.27, "d", ha="center", va="bottom", fontsize=9, fontweight="bold", zorder=9)
    ax.annotate("", xy=(-0.35, 5.0), xytext=(-0.35, 0), arrowprops=dict(arrowstyle="-|>", color=C["txt2"]))
    ax.text(-0.5, 2.5, "crecimiento [0001]", rotation=90, ha="right", va="center", fontsize=8.5, color=C["txt2"])
    ax.set_xlim(-1, 20.5); ax.set_ylim(-0.4, 5.8); ax.axis("off")
    fig.savefig(OUT + "figB_pila_epitaxial.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def corte():
    fig, ax = plt.subplots(figsize=(15, 6.6))
    W, TR = 9.0, 0.8
    XT = 3 * W + 2 * TR
    yc0, yc1, yn = 1.6, 2.1, 2.4
    ax.add_patch(Rectangle((0, 0), XT, 0.8, fc=C["sub"], ec="none"))
    ax.add_patch(Rectangle((0, 0.8), XT, 0.8, fc=C["buf"], ec="none"))
    for i, (nom, col, d, lam) in enumerate(PIX):
        x0 = i * (W + TR)
        for j in range(6):
            ax.add_patch(Rectangle((x0, yc0 + 0.5 * j / 6), W, 0.5 / 6, fc=C["cp"], alpha=0.3 + 0.13 * j, ec="none"))
        ax.plot([x0, x0 + W], [1.85, 1.85], color=C["deg"], ls=(0, (3, 2)), lw=1.4, zorder=5)
        # píxel
        xp0, xp1 = x0 + 4.9, x0 + 8.7
        ax.add_patch(Rectangle((xp0, yc1), xp1 - xp0, yn - yc1, fc=C["n"], ec="none"))
        ax.add_patch(Rectangle((xp0, yn), xp1 - xp0, 0.08, fc=TI, ec="none"))
        ax.add_patch(Rectangle((xp0, yn + 0.08), xp1 - xp0, 2.0, fc=FILL, ec="none"))
        per = 0.38 + 0.08 * i
        n = int((xp1 - xp0 - 0.2) / per)
        x_start = xp0 + (xp1 - xp0 - (n - 1) * per) / 2
        for k in range(n):
            columna_nc(ax, x_start + k * per, d * per * 0.6, yn + 0.08, yn + 0.9, yn + 2.0, col)
        ax.add_patch(Rectangle((xp0, yn + 2.08), xp1 - xp0, 0.22, fc=ITO, ec="none"))
        metal(ax, xp0, xp0 + 0.8, yn + 2.3, h=0.15, etiqueta="V⁺", fs=8.5)
        ax.plot([x0, x0, xp0, xp0, xp1, xp1, x0 + W, x0 + W], [0.8, yc1, yc1, yn + 2.3, yn + 2.3, yc1, yc1, 0.8], color="#666", lw=0.8, zorder=6)
        # contactos y compuertas
        metal(ax, x0 + 0.4, x0 + 1.3, yc1, etiqueta="S", fs=9)
        metal(ax, x0 + 2.2, x0 + 2.65, yc1 - 0.06, etiqueta="G$_A$", fs=9)
        ax.add_patch(Rectangle((x0 + 3.4, yc1), 0.45, 0.07, fc="white", ec="#777", lw=0.6, ls=":", zorder=6))
        metal(ax, x0 + 3.4, x0 + 3.85, yc1 + 0.07, etiqueta="G$_B$", fs=9)
        ax.annotate("GND", xy=(x0 + 0.85, yc1 + 0.45), xytext=(x0 + 0.85, yc1 + 1.05), ha="center", fontsize=8,
                    arrowprops=dict(arrowstyle="-", color=C["txt2"], lw=0.8))
        # flujos
        ax.annotate("", xy=(xp0 + 0.5, 1.75), xytext=(x0 + 1.0, 1.75), arrowprops=dict(arrowstyle="-|>", color=C["deg"], lw=1.4), zorder=9)
        ax.annotate("", xy=(xp0 + 0.6, yn + 0.85), xytext=(xp0 + 0.6, 1.78), arrowprops=dict(arrowstyle="-|>", color=C["deg"], lw=1.4), zorder=9)
        # emisión vertical
        xm = (xp0 + xp1) / 2
        for dx in (-0.9, 0, 0.9):
            ax.annotate("", xy=(xm + dx, yn + 3.5), xytext=(xm + dx, yn + 2.55), arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2), zorder=9)
        ax.text(xm, yn + 3.6, f"emite {nom} ({lam}) hacia arriba", ha="center", va="bottom", fontsize=8.5, color=col, fontweight="bold")
        ax.text(x0 + W / 2, 6.75, f"Píxel {nom}", ha="center", fontsize=12, fontweight="bold", color=col)
        ax.text(xm, yn + 1.75, f"d$_{i + 1}$, a$_{i + 1}$", ha="center", fontsize=8, color=C["txt"], zorder=9,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
        if i < 2:
            ax.text(x0 + W + TR / 2, 0.85, "aislamiento", rotation=90, ha="center", va="bottom", fontsize=7, color=C["txt2"])
    ax.annotate("rebaje bajo G$_A$:\nfija V$_{on}$ de cada píxel", xy=(2.42, 2.02), xytext=(0.1, 3.4),
                fontsize=8.5, fontweight="bold", color=C["txt"], arrowprops=dict(arrowstyle="-", color=C["txt"], lw=0.8))
    items = [Patch(fc=C["buf"], ec="#777", label="GaN sustrato / buffer aislante"), Patch(fc=C["cp"], label="canal AlGaN graduado"),
             Patch(fc=C["n"], label="n-GaN"), Patch(fc=TI, label="máscara de Ti"), Patch(fc=C["p"], label="p-AlGaN / p-GaN"),
             Patch(fc=FILL, ec="#999", label="relleno"), Patch(fc=ITO, label="ITO (contacto p)"), Patch(fc=C["metal"], label="metal"),
             Line2D([], [], color=C["deg"], ls=(0, (3, 2)), lw=1.4, label="gas de electrones"),
             Line2D([], [], color=C["deg"], lw=1.4, label="flujo de electrones"), Patch(fc="white", ec="#777", ls=":", label="dieléctrico (MIS)")]
    ax.legend(handles=items, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=6, frameon=False, fontsize=8)
    ax.set_xlim(-0.3, XT + 0.3); ax.set_ylim(0, 7.2); ax.axis("off")
    ax.set_title("Corte transversal: tres píxeles de nanocolumnas crecidos en la misma corrida; el diámetro pone el color",
                 loc="left", fontsize=12, fontweight="bold", pad=4)
    fig.text(0.01, 0.0, "Esquemático, no a escala. Fuente S → canal bajo G$_A$ y G$_B$ → sube a las nanocolumnas del píxel. Cada píxel es su propia cavidad de cristal fotónico: no hay absorción cruzada.",
             fontsize=8, color=C["txt2"])
    fig.savefig(OUT + "figA_corte_transversal.png", dpi=180, bbox_inches="tight"); plt.close(fig)


def superior():
    fig, ax = plt.subplots(figsize=(13, 6.0))
    for i, (nom, col, d, lam) in enumerate(PIX):
        x0 = i * 9.0
        ax.add_patch(Rectangle((x0, 0), 8.2, 8.0, fc=C["cp"], alpha=0.25, ec="#9a9a9a", ls="--"))
        # píxel cuadrado con red triangular
        px0, py0, Lp = x0 + 3.6, 2.6, 4.2
        ax.add_patch(Rectangle((px0, py0), Lp, Lp, fc=FILL, ec="#666"))
        a = 0.42 + 0.07 * i
        r = d * a * 0.32
        yy = py0 + a / 2; row = 0
        while yy < py0 + Lp - a / 3:
            xx = px0 + a / 2 + (a / 2 if row % 2 else 0)
            while xx < px0 + Lp - a / 3:
                ax.add_patch(Circle((xx, yy), r, fc=col, ec="none"))
                xx += a
            yy += a * np.sqrt(3) / 2; row += 1
        ax.add_patch(Rectangle((px0, py0 + Lp - 0.5), 0.9, 0.45, fc=C["metal"], ec="#8a6d10", lw=0.5))
        ax.text(px0 + 0.45, py0 + Lp - 0.28, "V⁺", ha="center", va="center", fontsize=6.5, fontweight="bold")
        # S, G_A, G_B en franjas verticales a la izquierda del píxel
        for xx, ww, lab in [(x0 + 0.3, 0.8, "S"), (x0 + 1.7, 0.3, "G$_A$"), (x0 + 2.5, 0.3, "G$_B$")]:
            ax.add_patch(Rectangle((xx, 2.6), ww, 4.2, fc=C["metal"], ec="#8a6d10", lw=0.5))
            ax.text(xx + ww / 2, 2.35, lab, ha="center", va="top", fontsize=8, fontweight="bold")
        ax.text(x0 + 4.1, 8.35, f"píxel {nom} ({lam})", ha="center", fontsize=10, fontweight="bold", color=col)
        ax.text(px0 + Lp / 2, py0 - 0.3, f"d$_{i + 1}$ y a$_{i + 1}$", ha="center", va="top", fontsize=8, color=C["txt2"])
    ax.text(0, -0.4, "– – celda aislada (canal propio). Los tres píxeles salen de una sola máscara de Ti y una sola corrida de MBE.",
            fontsize=8.5, color=C["txt2"], va="top")
    for i, lab in enumerate(["V⁺", "GND", "V(t)", "−V(t)"]):
        x = 9.0 + i * 2.3
        ax.add_patch(Rectangle((x, -2.4), 1.6, 0.9, fc=C["metal"], ec="#8a6d10")); ax.text(x + 0.8, -1.95, lab, ha="center", va="center", fontsize=9, fontweight="bold")
    ax.text(0, -1.95, "V⁺: ITO de los píxeles · GND: fuentes · V(t): G$_A$ · −V(t): G$_B$", fontsize=8, color=C["txt2"], va="center")
    ax.set_xlim(-0.5, 27); ax.set_ylim(-2.8, 9.0); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Vista superior: tres píxeles de cristal fotónico, cada uno con su fuente y sus dos compuertas", loc="left", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.01, "Esquemático, no a escala (píxel orientativo ~10–50 µm; la luz sale perpendicular a la página).", fontsize=8, color=C["txt2"])
    fig.savefig(OUT + "figC_vista_superior.png", dpi=180, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    pila()
