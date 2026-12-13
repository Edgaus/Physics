# Define the layers that define my structure
import Grid as gr
from matplotlib import pyplot as plt
from scipy.interpolate import interp1d
import numpy as np
import finite_differencess_mod as mfd
import Poisson_differences_methods as pfd
import Poisson_modified as pm
import graficas
import parameters as par



def calculator_Schordinger(structure, substrate, composition, thickness, mesh_array, mode='variable', Schordinger = True, Poisson = True, Nd = [0], Phi_B = 0.0, T = 300):
    
    Band_Edge_Potential = []
    mass_e = []
    dielec = []
    C13 = []
    C33 = []
    Psp = []
    e31 = []
    e33 = []
    strain = []

    
    for layer, x in zip(structure, composition):
        if layer in par.BINARIOS:
            Band_Edge_Potential.append( par.BINARIOS[layer]['Eg0'] )
            mass_e.append( par.BINARIOS[layer]['me'] )
            dielec.append( par.BINARIOS[layer]['eps_r'] )
            strain.append( (  par.substrate[substrate]['a'] -     par.BINARIOS[layer]['a'] ) / par.BINARIOS[layer]['a'] )

            if layer in par.Nitruros:
                C13.append( par.BINARIOS[layer]['C13'] )
                C33.append( par.BINARIOS[layer]['C33'] )
                Psp.append( par.BINARIOS[layer]['Psp'] )
                e31.append( par.BINARIOS[layer]['e31'] )
                e33.append( par.BINARIOS[layer]['e33'] )


        elif layer in par.TERNARIOS:
            # Interpolación lineal para obtener las propiedades del material ternario
            mat1, mat2 = par.TERNARIOS[layer]
            Band_Edge_Potential.append(  par.vegard(x, layer, 'Eg0') )
            mass_e.append(  par.vegard(x, layer, 'me') )
            dielec.append(  par.vegard(x, layer, 'eps_r') )
            strain.append( (  par.substrate[substrate]['a'] -     par.vegard(x, layer, 'a') ) / par.vegard(x, layer, 'a')) 

            if layer in par.Nitruros:
                C13.append(  par.vegard(x, layer, 'C13') )
                C33.append(  par.vegard(x, layer, 'C33') )
                Psp.append(  par.vegard(x, layer, 'Psp') )
                e31.append(  par.vegard(x, layer, 'e31') )
                e33.append(  par.vegard(x, layer, 'e33') )

        else: raise ValueError(f"{layer} no está en parameters.py")


    if layer in par.Nitruros:
        frac_Ec = 0.7
    elif layer in par.Arsenuros:
        frac_Ec = 0.65
    else:
        raise ValueError(f"{layer} no está en parameters.py")

# Convertir a array de NumPy para poder operar
    Band_Edge_Potential = np.array(Band_Edge_Potential)
    Eg = Band_Edge_Potential.copy()
    Band_Edge_Potential = (Band_Edge_Potential - Band_Edge_Potential.min()) * frac_Ec
    grider = gr.Grider(thickness, 'variable', mesh_array)


######### variable, uniform , constant
    x, _ = grider.grid_axis(); 
    d = np.diff(x); 
    diff = np.append(d, d[-1])

    L = np.zeros_like(diff)  
    L[0] = diff[0] 
    L[-1] =  ( diff[-1] )
    for i in range( 1, len(L)-1 ):
        L[i] = (0.5*( diff[i-1] + diff[i]  ))

    mass_e_grid =                   grider.grid_propertie( mass_e,          "step"  )
    dielec_grid =                   grider.grid_propertie( dielec,          "step"  )
    Band_Edge_Potential_grid =      grider.grid_propertie( Band_Edge_Potential,       "step"  )
    strain_grid =                    grider.grid_propertie( strain,         "step"  )
    Eg_grid = grider.grid_propertie(Eg, "step")

    rho_polar = np.zeros_like(x)

    if layer in par.Nitruros:
        C13_grid =                     grider.grid_propertie( C13,          "step"  )
        C33_grid =                     grider.grid_propertie( C33,          "step"  )
        Psp_grid =                     grider.grid_propertie( Psp,          "step"  )
        e31_grid =                     grider.grid_propertie( e31,          "step"  )
        e33_grid =                     grider.grid_propertie( e33,          "step"  )

   
        polar = polarization_field( e31_grid, e33_grid, C13_grid, C33_grid, strain_grid, dielec_grid, Psp_grid, REF = 0.0)
        rho_polar = np.gradient(polar, x*1E-10)


    if Poisson:
# Inicializamos el potencial inducido en cero
        Fermi_E = 0.0
        inf_sheet_grid = np.full_like(x, -Phi_B)
        Nd_grid                  =      grider.grid_propertie( Nd,          "step"  )
        m = 20

        print("Iniciando convergencia Poisson-Schrödinger...")
        i=0

        delta_phi =  1.0
        while (np.max(np.abs(delta_phi)) > 1e-5) and (i<200):

    # 1. Potencial Total
            V_total = Band_Edge_Potential_grid - inf_sheet_grid    
    
    #  Schrödinger con el nuevo pozo
            values, funct = mfd.finite_differences_mod( V_total , mass_e_grid , diff, L )
    
            print(f'Iteración {i:02d} | Energía del estado base es: {values[0]*1000:.4f} meV')
            print(f'Iteración {i:02d} | Energía del estado exitado es: {values[1]*1000:.4f} meV')
    
    # Poisson
            delta_phi, n3d = pm.poisson( inf_sheet_grid, Nd_grid, dielec_grid, mass_e_grid, Fermi_E, values[0:m], funct[:,0:m], diff, L, x, T, -Phi_B, rho_polar )
    
            print( np.max(np.abs(delta_phi)) )

            inf_sheet_grid = inf_sheet_grid +  0.3*delta_phi
            i +=1
        if i == 200:
            print('No convergió')
# --- (Opcional) Graficar el resultado final ---

    else:
        Nd_grid = grider.grid_propertie(Nd, "step")
        inf_sheet_grid = np.zeros_like(x)
        n3d = n3d = np.zeros_like(x)
        V_total = Band_Edge_Potential_grid


        values, funct = mfd.finite_differences_mod( V_total , mass_e_grid , diff, L )
        print(f' Energía del estado base es: {values[0]*1000:.4f} meV')
        print(f' Energía del estado exitado es: {values[1]*1000:.4f} meV')
# --- (Opcional) Graficar el resultado final

    V_total = Band_Edge_Potential_grid - inf_sheet_grid
    graficas.plot_resultados(x, V_total, values, funct, n3d, Nd_grid, thickness,
                        structure, archivo='heterounion.png', Eg_grid=Eg_grid)


def polarization_field( e31_grid, e33_grid, C13_grid, C33_grid, strain_grid, dielec_grid, Psp_grid, REF = 0.0):

    P_pz = 2.0 * strain_grid * (e31_grid - e33_grid * (C13_grid / C33_grid))
    P_sp = Psp_grid
    P_tot = P_sp + P_pz
    
    return P_tot