# S5: color contra voltaje de compuerta (espectro, CIE, saturacion), con S4 simple
import numpy as np
import colour
from matplotlib import pyplot as plt

# ---- S1: lambda(d) de tu solver (corre S1.py antes) ----
dat = np.load("S1_lambda_d.npz")
d1 = np.interp(460, dat["lam"], dat["d"])   # nm, diametro que da 460 nm
d2 = np.interp(530, dat["lam"], dat["d"])   # nm, diametro que da 530 nm
print(f"d de {d1:.0f} a {d2:.0f} nm")

# ---- diseno del pixel (x normalizada 0 -> 1 a lo largo del pixel) ----
x  = np.linspace(0, 1, 400)
# 1) distancia perceptual a lo largo del barrido de color (u'v' ~ uniforme para el ojo)
def uv_de(l0, G=45):
    S = np.exp(-0.5*((lams - l0)/(G/2.355))**2)
    xy = colour.XYZ_to_xy(colour.sd_to_XYZ(colour.SpectralDistribution(dict(zip(lams, S)))))
    return colour.xy_to_Luv_uv(xy)

lams = np.arange(380, 781)
lam_grid = np.linspace(460, 630, 120)          # azul -> rojo
UV = np.array([uv_de(l) for l in lam_grid])
s  = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(UV, axis=0), axis=1))])

# 2) color objetivo: pasos iguales para el ojo a lo largo de x
lx = np.interp(x*s[-1], s, lam_grid)

# 3) de color a diametro con tu curva de S1
d  = np.interp(lx, dat["lam"], dat["d"])
# ---- S3: V_th(t) = c - K t^2 (ajuste de tu curva, t = 10-35 nm) ----
c, K = 0.25, 2.95e-3                    # V, V/nm^2
t1, t2 = 15, 35                         # nm, rebaje en los extremos
t  = np.sqrt(t1**2 + (t2**2 - t1**2)*x) # perfil raiz(x) -> V_th lineal en x
Vth = c - K*t**2

# ---- S4 simple: franja entre dos frentes ----
W   = 0.3                               # V, ancho de la franja en voltaje (~1/10 del rango)
dVs = 0.3                               # V, suavidad del borde (10 -> 90 %)
s   = dVs/4.4
sig = lambda z: 1/(1 + np.exp(-z))
def franja(V):                          # peso de emision de cada columna
    return sig((V - Vth)/s)*sig((Vth - V + W)/s)

# ---- S5: espectro y color ----
lams = np.arange(380, 781)
G    = 45                               # nm, FWHM de una columna (S0: 35-60)
def espectro(V):
    w = franja(V)
    S = (w[:, None]*np.exp(-0.5*((lams - lx[:, None])/(G/2.355))**2)).sum(0)
    return S/S.max()

def color(S):
    XYZ = colour.sd_to_XYZ(colour.SpectralDistribution(dict(zip(lams, S))))
    xy  = colour.XYZ_to_xy(XYZ)
    uv  = colour.xy_to_Luv_uv(xy)
    D65 = colour.CCS_ILLUMINANTS["CIE 1931 2 Degree Standard Observer"]["D65"]
    ld  = colour.dominant_wavelength(xy, D65)[0]
    return xy, uv, ld

Vs = np.linspace(Vth.max() + W/2, Vth.min() + W/2, 25)
res = [color(espectro(V)) for V in Vs]
xy = np.array([q[0] for q in res]); uv = np.array([q[1] for q in res]); ld = np.array([q[2] for q in res])

# saturacion: distancia de la trayectoria a la cuerda azul-verde (mezcla de 2 subpixeles)
A, B = uv[0], uv[-1]
n    = np.array([-(B - A)[1], (B - A)[0]])/np.linalg.norm(B - A)
dist = np.abs((uv - A) @ n)
G_sat = dist.max()/0.0033              # en elipses de MacAdam de 3 pasos
largo = np.sum(np.linalg.norm(np.diff(uv, axis=0), axis=1))/0.0033

print(f"V de {Vs[0]:.2f} a {Vs[-1]:.2f} V")
print(f"lambda_d: {ld[0]:.0f} -> {ld[-1]:.0f} nm  (rango {abs(ld[-1]-ld[0]):.0f} nm, aprobado si >= 60)")
print(f"trayectoria = {largo:.0f} elipses de 3 pasos (aprobado si >= 30)")
print(f"G_sat = {G_sat:.1f} elipses fuera de la cuerda (aprobado si >= 3)")

# ---- figura: espectros contra V_G ----
for V in Vs[::5]:
    plt.plot(lams, espectro(V), label=f"{V:.1f} V")
plt.xlim(400, 700)
plt.xlabel(r"$\lambda$ (nm)"); plt.ylabel("I (u.a.)"); plt.legend(title=r"$V_G$")
plt.savefig("S5_espectros.png", dpi=150)
plt.show()