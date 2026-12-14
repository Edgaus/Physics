# Corre un caso de S2 con el código de Edgaus y guarda x, Ec, n en un .npz
import sys, numpy as np
import matplotlib; matplotlib.use("Agg")
import Schrodinger_Poisson as sp

variante, Si_bajada = "V0", 1e18


Materials = [ "GaN", "GaN", "AlGaN", "AlGaN", "GaN" ]
thick     = [ 700,   800,   300,     400,     1000  ]
points    = [ 1,     1,     10,      10,      1     ]
x_ini     = [ 0,     0,     0.0,     0.25,    0     ]
x_fin     = [ 0,     0,     0.25,    0.0,     0     ]
Si        = [ 5e18,  5e18,  Si_bajada, 0,     1e16  ]


if variante == "V0":
    for lista in (Materials, thick, points, x_ini, x_fin, Si): del lista[2]

composition = []; thickness = []; structure = []; Nd = []
for j, mat in enumerate(Materials):
    for i in range( points[j] ):
        structure.append(mat)
        composition.append( x_ini[j] + (x_fin[j] - x_ini[j])*(i + 0.5)/points[j] )
        thickness.append( thick[j]/points[j] )
        Nd.append( Si[j] )
mesh = [[int((sum(thick) - 1000)/2), 2], [200, 5]]
x, Ec, n, n2d = sp.calculator_Schordinger( structure, "GaN", composition, thickness, mesh, Nd = Nd, Phi_B = 0.0, T = 300,
                                     archivo=f"S2_{variante}_{Si_bajada:.0e}.png", xmax = sum(thick),
                                     z0 = thick[0] + thick[1]/2, z1 = sum(thick[:-1]) + 200, zoom_E = (-0.3, 1.4))




canal = (x > sum(thick[:-2])) & (x < sum(thick[:-1]))
z_pico = x[canal][np.argmax(n[canal])]
Phi = Ec[(x > thick[0] + thick[1]/2) & (x < z_pico)].max()
ns = np.sum(n[canal]*np.gradient(x)[canal]*1e-10)/1e4
np.savez(f"S2_{variante}_{Si_bajada:.0e}.npz", x=x, Ec=Ec, n=n, Phi=Phi, ns=ns, bordes=np.cumsum([0]+thick))
print(f"RES {variante} {Si_bajada:.0e} Phi={Phi:.4f} ns_canal={ns:.3e}")
