# Programa para ver la emision del In en InGaN
import numpy as np
from scipy.optimize import least_squares
from matplotlib import pyplot as plt
import parameters as par
import Schrodinger_Poisson as ps
import pandas as pd



df = pd.read_csv("Sekiguchi_data.txt", sep=r"\s+")
d_exp, x_exp = df["Diametro"].values, df["X_In"].values

a, alpha = 400, np.radians(35)      # pon el periodo que usa Sekiguchi

def x_model(d, r, lam_Ga, lam_In):
    sombra = (a - d)/np.tan(alpha)
    l_In = np.minimum(lam_In, sombra)
    l_Ga = np.minimum(lam_Ga, sombra)
    In = r*(1 + 4*l_In*np.tan(alpha)/(np.pi*d))
    Ga =    1 + 4*l_Ga*np.tan(alpha)/(np.pi*d)
    return In/(In + Ga)

fit = least_squares(lambda p: x_model(d_exp, *p) - x_exp, x0=[0.5, 200, 10],
                    bounds=([0.01, 1, 0], [5, 2000, 2000]))
r, lam_Ga, lam_In = fit.x
print(r, lam_Ga, lam_In, "rms =", np.sqrt(np.mean(fit.fun**2)))


diamter = list( range(100, 301, 20)  )
energy_d = []

for d in diamter:
    xIn = x_model(d, r, lam_Ga, lam_In)


    Structure =   [ 'GaN', 'InGaN', 'GaN'  ]
    thickness =   [ 2000, 30, 2000  ]
    composition = [ 0, xIn, 0 ]
    points      = [ 1,   5,  1     ]
    Nd = [0,0,0]



    mesh = [[int((sum(thickness) - 1000)/2), 2], [200, 5]]
    _, _, _, _ , energy = ps.calculator_Schordinger( Structure, "GaN", composition, thickness, mesh, Poisson = True, Nd = Nd, Phi_B = 0.0, T = 300, f_pol = 0.55,
                                     archivo=f"S1.png", xmax = sum(thickness),
                                     z0 = thickness[0] + thickness[1]/2, z1 = sum(thickness[:-1]) + 200, zoom_E = (-0.3, 1.4))

    energy_d.append(energy)

lam_d = [1239.84/E for E in energy_d]
plt.plot(diamter, lam_d, "o-")
plt.xlabel("d (nm)"); plt.ylabel(r"$\lambda$ (nm)")
plt.show()
np.savez("S1_lambda_d.npz", d=np.array(diamter), lam=np.array(lam_d))