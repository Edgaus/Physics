 # S6a: corrimiento de color con la corriente (apantallamiento del campo del pozo)
import numpy as np
from scipy.optimize import brentq
from matplotlib import pyplot as plt
import parameters as par
import Schrodinger_Poisson as ps

q     = 1.602e-19
f_pol = 0.55                     # calibrado en S1 con Sekiguchi
Lw    = 30                       # Å, grosor del pozo (prueba 20 y 25)
A, B, C = 1e7, 1e-11, 1e-30      # s^-1, cm^3/s, cm^6/s (modelo ABC)
J_list  = [10, 30, 100]          # A/cm^2
colores = {"azul": 0.187, "cian": 0.224, "verde": 0.271}   # x_In de S1

def P(x):                        # polarizacion total (C/m^2) de InGaN tensionado sobre GaN
    g = (lambda k: par.BINARIOS["GaN"][k]) if x == 0 else (lambda k: par.vegard(x, "InGaN", k))
    eps = (par.BINARIOS["GaN"]["a"] - g("a"))/g("a")
    return g("Psp") + 2*eps*(g("e31") - g("e33")*g("C13")/g("C33"))

def n2D(J):                      # J (A/cm^2) -> portadores por area en el pozo (cm^-2)
    lw = Lw*1e-8
    n = brentq(lambda n: q*lw*(A*n + B*n**2 + C*n**3) - J, 1e10, 1e22)
    return n*lw

structure = ['GaN', 'InGaN', 'GaN']
thickness = [2000, Lw, 2000]
mesh      = [[int((sum(thickness) - 1000)/2), 2], [200, 5]]

res = {}
for nombre, x in colores.items():
    sigma = f_pol*abs(P(x) - P(0))/q*1e-4          # carga de polarizacion (cm^-2)
    res[nombre] = []
    for J in J_list:
        f_eff = f_pol*(1 - n2D(J)/sigma)           # campo apantallado por los portadores
        _, _, _, _, E = ps.calculator_Schordinger(structure, "GaN", [0, x, 0], thickness, mesh,
                                                  Poisson=True, Nd=[0, 0, 0], Phi_B=0.0, T=300,
                                                  f_pol=f_eff, archivo=f"S6_{nombre}_{J}.png",
                                                  xmax=sum(thickness))
        res[nombre].append(1239.84/E)
    dl = res[nombre][-1] - res[nombre][0]
    print(f"{nombre}: x={x}  lambda = {np.round(res[nombre],1)} nm  ->  dlambda = {dl:.1f} nm (aprobado si |dl| <= 6)")

for nombre in colores:
    plt.plot(J_list, res[nombre], "o-", label=nombre)
plt.xscale("log"); plt.xlabel(r"J (A/cm$^2$)"); plt.ylabel(r"$\lambda$ (nm)")
plt.title(f"L_w = {Lw/10:.1f} nm"); plt.legend()
plt.savefig("S6a_lambda_J.png", dpi=150)
plt.show()
