# Define the layers that define my structure
import Grid as gr
from matplotlib import pyplot as plt
from scipy.interpolate import interp1d
import numpy as np
import finite_differencess_mod as mfd
import graficas
import parameters as par
from scipy.linalg import solve_banded
from scipy.special import expit


def calculator_Schordinger(structure, substrate, composition, thickness, mesh_array, Schordinger = True, 
                           Poisson = True, Nd = [0], Phi_B = 0.0, T = 300, f_pol = 1.0, archivo=None,  **kw_plot):

    
    Band_Edge_Potential = []
    mass_e = []
    mass_h = []
    dielec = []
    C13 = []
    C33 = []
    Psp = []
    e31 = []
    e33 = []
    strain = []

    
    for layer, x in zip(structure, composition):
        if layer in par.BINARIOS:
            Band_Edge_Potential.append( par.varshni( layer, T=T, x=0 ) )
            mass_e.append( par.BINARIOS[layer]['me'] )
            dielec.append( par.BINARIOS[layer]['eps_r'] )
            strain.append( (  par.substrate[substrate]['a'] -     par.BINARIOS[layer]['a'] ) / par.BINARIOS[layer]['a'] )
            
            if layer in par.Nitruros:
                mass_h.append( par.BINARIOS[layer]['mhh'] )
                C13.append( par.BINARIOS[layer]['C13'] )
                C33.append( par.BINARIOS[layer]['C33'] )
                Psp.append( par.BINARIOS[layer]['Psp'] )
                e31.append( par.BINARIOS[layer]['e31'] )
                e33.append( par.BINARIOS[layer]['e33'] )


        elif layer in par.TERNARIOS:
            # Interpolación lineal para obtener las propiedades del material ternario
            mat1, mat2 = par.TERNARIOS[layer]
            Band_Edge_Potential.append( par.varshni( layer, T=T, x=x ) )
            mass_e.append(  par.vegard(x, layer, 'me') )
            dielec.append(  par.vegard(x, layer, 'eps_r') )
            strain.append( (  par.substrate[substrate]['a'] -     par.vegard(x, layer, 'a') ) / par.vegard(x, layer, 'a')) 

            if layer in par.Nitruros:
                mass_h.append( par.vegard(x, layer, 'mhh') ) 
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
    mass_h_grid = grider.grid_propertie( mass_h, "step" )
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

   
        polar = polarization_field( e31_grid, e33_grid, C13_grid, C33_grid, strain_grid, Psp_grid)
        Pm = 0.5*(polar[1:] + polar[:-1])                     # P en los puntos medios
        rho_polar = np.zeros_like(x)
        rho_polar[1:-1] = f_pol*(Pm[1:] - Pm[:-1])/(L[1:-1]*1E-10)


    if Poisson:
# Inicializamos el potencial inducido en cero
        Fermi_E = 0.0
        inf_sheet_grid = np.full_like(x, -Phi_B)
        Nd_grid                  =      grider.grid_propertie( Nd,          "step"  )
        

        print("Iniciando convergencia Poisson-Schrödinger...")
        i=0

        delta_phi =  1.0
        while (np.max(np.abs(delta_phi)) > 1e-5) and ((i<500)):

    # 1. Potencial Total
            V_total = Band_Edge_Potential_grid - inf_sheet_grid    
    
    #  Schrödinger con el nuevo pozo
            values, funct = mfd.finite_differences_mod( V_total , mass_e_grid , diff, L )
    
            m = max(20, int(np.sum(values < Fermi_E + 0.4)))
    # Poisson
            delta_phi, n3d = poisson( inf_sheet_grid, Nd_grid, dielec_grid, mass_e_grid, Fermi_E, values[0:m], funct[:,0:m], diff, L, x, T, -Phi_B, rho_polar )


            inf_sheet_grid = inf_sheet_grid +  0.3*delta_phi
            i +=1
        if i == 500:
            print('No convergió')
        else:
            print('Convergió')
            print(f'Iteración {i:02d} | Energía del estado base es: {values[0]*1000:.4f} meV')
            print(f'Iteración {i:02d} | Energía del estado exitado es: {values[1]*1000:.4f} meV')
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
    graficas.plot_resultados(x, V_total, values, funct, n3d, Nd_grid, thickness, structure, archivo=archivo, Eg_grid=Eg_grid, **kw_plot)


    ns = np.sum(n3d*np.gradient(x))*1e-10/1e4
    Ev = V_total - Eg_grid
    values_h, _ = mfd.finite_differences_mod( -Ev, mass_h_grid, diff, L )
    E_PL = values[0] + values_h[0]          # E_e1 - E_h1 (absolutas)
    
    return x, V_total, n3d, ns, E_PL



def polarization_field( e31_grid, e33_grid, C13_grid, C33_grid, strain_grid, Psp_grid):

    P_pz = 2.0 * strain_grid * (e31_grid - e33_grid * (C13_grid / C33_grid))
    P_sp = Psp_grid
    P_tot = P_sp + P_pz
    
    return P_tot


def poisson(phi, Nd, epsilon, Mass, Fermi_E, eigen_energies, eigen_vectors, diff, L, x, T, phi_left, rho_pol=0.0):
    vacuum_permitivity = 8.854E-12
    m0 = 9.109E-31
    qe = 1.602E-19
    hbar = 1.0546E-34
    kB_SI = 1.380649E-23

    m = len(epsilon)
    diff_m = np.asarray(diff) * 1E-10      # diff[i] = x[i+1]-x[i]
    Nd_m = np.asarray(Nd) * 1E6            # cm^-3 -> m^-3
    kT = kB_SI*T/qe                        # eV

    ####### Matriz de Poisson
    csup = np.zeros(m-1); cinf = np.zeros(m-1); cdiag = np.zeros(m)
    for i in range(m - 1):
        h_left_sup = diff_m[i-1] if i > 0 else diff_m[0]
        csup[i] = (epsilon[i] + epsilon[i+1]) / (diff_m[i] * (h_left_sup + diff_m[i]))
        h_right_inf = diff_m[i+1] if i < m - 2 else diff_m[i]
        cinf[i] = (epsilon[i] + epsilon[i+1]) / (diff_m[i] * (diff_m[i] + h_right_inf))
    for i in range(1, m - 1):
        cdiag[i] = -csup[i] - cinf[i-1]
    # Neumann en el sustrato (nodo fantasma: el acople se duplica)
    cinf[-1] = 2*cinf[-1]
    cdiag[-1] = -cinf[-1]
    # Dirichlet en la superficie: phi[0] = phi_left
    csup[0] = 0.0
    cdiag[0] = 1.0

    ####### Densidad electronica de las subbandas
    n3d = np.zeros(m); dn = np.zeros(m)
    for k in range(len(eigen_energies)):
        psi2_A = eigen_vectors[:, k]**2               # 1/A (normalizada con L)
        mk = np.sum(Mass*psi2_A*L)                    # masa efectiva del estado k
        D = mk*m0*qe/(np.pi*hbar**2)                  # 1/(m^2 eV)
        eta = (Fermi_E - eigen_energies[k])/kT
        n3d += D*kT*np.logaddexp(0, eta)*psi2_A*1E10  # 1/m^3
        dn  += D*expit(eta)*psi2_A*1E10       # dn/dphi, 1/(m^3 V)

    ####### Newton
    Cij = np.diag(cdiag) + np.diag(cinf, -1) + np.diag(csup, 1)
    xi = Cij @ phi + (qe*(Nd_m - n3d) + rho_pol)/vacuum_permitivity
    main_band = cdiag - qe*dn/vacuum_permitivity
    xi[0] = phi[0] - phi_left; main_band[0] = 1.0

    ab = np.array([np.append(0, csup), main_band, np.append(cinf, 0)])
    delta_phi = solve_banded((1, 1), ab, -xi)
    return delta_phi, n3d
