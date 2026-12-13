import numpy as np
import Schrodinger_Poisson as sp

# Capas de arriba (x = 0) hacia abajo: columna, semilla, bajada, canal, buffer
# Para V0 borra la tercera columna (la bajada) de cada lista
Materials = [ "GaN", "GaN", "AlGaN", "AlGaN", "GaN" ]
thick     = [ 700,   800,   300,     400,     1000  ]   # Å
points    = [ 1,     1,     10,      10,      1     ]   # subcapas
x_ini     = [ 0,     0,     0.0,     0.25,    0     ]   # x_Al arriba de la capa
x_fin     = [ 0,     0,     0.25,    0.0,     0     ]   # x_Al abajo de la capa



for Si_bajada in [4e18, 5e18, 6e18]:
    Si = [5e18, 5e18, Si_bajada, 0, 1e16]   # cm^-3
    composition = []; thickness = []; structure = []; Nd = []
    for j, mat in enumerate(Materials):
        for i in range( points[j] ):
            structure.append(mat)
            composition.append( x_ini[j] + (x_fin[j] - x_ini[j])*(i + 0.5)/points[j] )
            thickness.append( thick[j]/points[j] )
            Nd.append( Si[j] )

    mesh = [[int((sum(thick) - 1000)/2), 2], [200, 5]]
    
    x, Ec, n = sp.calculator_Schordinger( structure, "GaN", composition, thickness, mesh, Nd = Nd, Phi_B = 0.0, T = 300, archivo=f"S2_Si_{Si_bajada:.0e}.png",
                                         xmax = sum(thick), z0 = thick[0] + thick[1]/2, z1 = sum(thick[:-1]) + 200, zoom_E = (-0.3, 0.3))

    canal = (x > sum(thick[:-2])) & (x < sum(thick[:-1]))
    z_pico = x[canal][np.argmax(n[canal])]
    Phi = Ec[(x > thick[0] + thick[1]/2) & (x < z_pico)].max()
    print(f"Si bajada = {Si_bajada:.0e}  Phi = {Phi:.3f} eV ->", "PASA" if Phi < 0.1 else "NO PASA")