import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# Un color por bloque (identidad = color de emision real), mismo en todas las figuras
COL = {0.15: "#257de0", 0.20: "#00b894", 0.25: "#008a17"}
NOMBRE = {0.15: "Azul (In 15%)", 0.20: "Cian (In 20%)", 0.25: "Verde (In 25%)"}
GRIS, GRIS_CL, TXT, TXT2 = "#8c8c8c", "#d9d9d9", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 10, "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "axes.edgecolor": GRIS, "axes.labelcolor": TXT, "xtick.color": TXT2, "ytick.color": TXT2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#eeeeee",
    "grid.linewidth": 0.8, "lines.linewidth": 2, "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
def guardar(fig, nombre):
    fig.savefig(f"figuras/{nombre}.png", dpi=170)
    plt.close(fig)
