# Define the layers that define my structure
import Grid as gr
from matplotlib import pyplot as plt
from scipy.interpolate import interp1d
import numpy as np
import finite_differencess_mod as mfd
import Poisson_differences_methods as pfd
import Poisson_modified as pm


# Masses are in m0 units and energy is in eV

AlGaAs = { 
        'mass_e': 0.092,
        'Bandgap' : 1.65,
        'dielectric' : 12.03
        }
GaAs = { 
        'mass_e': 0.067, 
        'Bandgap' : 1.426,
        'dielectric' : 13.18
        }
constant_x = 0.3
Band_offsset = 0.23/0.374      # para que ΔEc = 0.23 eV exacto

AlxGa1_xAs = { 
        'mass_e': (0.067+0.083*constant_x),
        'Bandgap' : (1.426+1.247*constant_x),
        'dielectric' : 13.18-3.12*constant_x
        }


# $$\epsilon_r(x) = 13.18 - 3.12x$$

#structure = [ GaAs, AlGaAs, AlGaAs, GaAs ]
structure = [ AlxGa1_xAs, GaAs, AlxGa1_xAs ]



#Concentration donors
Nd = [0,2E18,0]  # Concentracion de donadores a cm^-3


thickness = [ 150, 200, 50, 5000]   # Thickness is in Armstrongs



mesh_array= [32,2,32]  

Band_Edge_Potential = []
mass_e = []
dielec = []

for layer in structure:
    Band_Edge_Potential.append( layer.get('Bandgap')  )
    mass_e.append( layer.get('mass_e') )
    dielec.append( layer.get('dielectric') )
     


# Convertir a array de NumPy para poder operar
Band_Edge_Potential = np.array(Band_Edge_Potential)
Band_Edge_Potential = (Band_Edge_Potential - Band_Edge_Potential.min()) *Band_offsset


mode = 'variable'  # variable, uniform , constant

# Así
lado = [[4,32],[4,16],[8,8],[10,4],[30,2]]     # [n_puntos, paso] = 356 Å
mesh_array = lado + [[28,2]] + lado[::-1]
grider = gr.Grider(thickness, mode, mesh_array)


######### variable, uniform , constant
x, diff =    grider.grid_axis()

L = np.zeros_like(diff)
L[0] =  ( diff[0] ) 
L[-1] =  ( diff[-1] )
for i in range( 1, len(L)-1 ):
    L[i] = (0.5*( diff[i-1] + diff[i]  ))

######### Constants


mass_e_grid =                   grider.grid_propertie( mass_e,          mode  )
dielec_grid =                   grider.grid_propertie( dielec,          mode  )
Band_Edge_Potential_grid =      grider.grid_propertie( Band_Edge_Potential,       mode  )
Nd_grid                  =      grider.grid_propertie( Nd,          mode  )



# Inicializamos el potencial inducido en cero
inf_sheet_grid = np.zeros_like(Band_Edge_Potential_grid) 

m = 1

print("Iniciando convergencia Poisson-Schrödinger...")
i=0

error_phi = np.ones_like(Band_Edge_Potential_grid)
delta_phi = 0
while (np.max(np.abs(delta_phi)) < 1e-6) and (i<10): 

    # 1. Potencial Total
    V_total = Band_Edge_Potential_grid - inf_sheet_grid    
    
    #  Schrödinger con el nuevo pozo
    values, funct = mfd.finite_differences_mod( V_total , mass_e_grid , diff, L )
    
    print(f'Iteración {i:02d} | Energía del estado base es: {values[0]*1000:.4f} meV')
    print(f'Iteración {i:02d} | Energía del estado exitado es: {values[1]*1000:.4f} meV')
    
    # Poisson
    delta_phi, error_phi = pm.poisson( inf_sheet_grid, Nd_grid, dielec_grid, mass_e_grid, values[0:m], funct[:,0:m], diff, L )
    
    print( np.min(error_phi) )
    
    inf_sheet_grid = inf_sheet_grid + ( delta_phi)
    i +=1

if i == 10:
    print('No convergió')

# --- (Opcional) Graficar el resultado final ---
plt.figure(figsize=(8,5))
plt.plot(x, Band_Edge_Potential_grid * 1000, 'k--', label='Pozo Original')
plt.plot(x, V_total * 1000, 'b-', label='Pozo Deformado (Schrödinger-Poisson)')
plt.axhline(values[0], color='r', linestyle=':', label=f'E0 = {values[0]*1000:.1f} meV')
plt.legend()
plt.title("Perfil de Bandas Autoconsistente")
plt.xlabel("Posición (Å)")
plt.ylabel("Energía (meV)")
plt.show() 