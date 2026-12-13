# Schrödinger–Poisson autoconsistente, 1D, malla no uniforme
# Heterounión modulada GaAs/Al0.3Ga0.7As de Tan et al., J. Appl. Phys. 68, 4071 (1990), Fig. 3
import Grid as gr
from matplotlib import pyplot as plt
import numpy as np
import finite_differencess_mod as mfd
import Poisson_modified as pm


# Masses are in m0 units and energy is in eV

constant_x = 0.3
Band_offsset = 0.23/0.374      # para que ΔEc = 0.23 eV exacto (paper)

GaAs = {
        'mass_e': 0.067,
        'Bandgap' : 1.426,
        'dielectric' : 13.18
        }

AlxGa1_xAs = {
        'mass_e': (0.067+0.083*constant_x),
        'Bandgap' : (1.426+1.247*constant_x),
        'dielectric' : 13.18-3.12*constant_x
        }

# Estructura desde la superficie: cap GaAs, AlGaAs dopado, spacer AlGaAs, GaAs sin dopar
structure = [ GaAs, AlxGa1_xAs, AlxGa1_xAs, GaAs ]
Nd        = [ 1E18, 1E18, 0, 0 ]        # Concentración de donadores en cm^-3
thickness = [ 150, 200, 50, 4100 ]      # Å; dominio total 4500 Å como en el paper

# Malla [n_puntos, paso]: 2 Å cerca de la interfaz (x = 400 Å), luego crece hasta 16 Å
mesh_array = [[75,2],[100,2],[25,2],[100,2],[50,4],[50,8],[50,16],[150,16],[25,4]]

T = 4.0                 # K
Fermi_E = 0.0           # eV, referencia
Phi_B = 0.75            # eV, Ec en la superficie (leído de la Fig. 4 del paper)
n_states = 20           # estados que se ocupan en Poisson
tol = 1E-5              # V, criterio del paper


########################## Bandas ##########################

Band_Edge_Potential = []
mass_e = []
dielec = []

for layer in structure:
    Band_Edge_Potential.append( layer.get('Bandgap')  )
    mass_e.append( layer.get('mass_e') )
    dielec.append( layer.get('dielectric') )

Band_Edge_Potential = np.array(Band_Edge_Potential)
Band_Edge_Potential = (Band_Edge_Potential - Band_Edge_Potential.min()) *Band_offsset


########################## Malla ##########################

grider = gr.Grider(thickness, 'variable', mesh_array)
x, _ = grider.grid_axis()

d = np.diff(x)
diff = np.append(d, d[-1])              # diff[i] = x[i+1]-x[i]

L = np.zeros_like(diff)
L[0] =  ( diff[0] )
L[-1] =  ( diff[-1] )
for i in range( 1, len(L)-1 ):
    L[i] = (0.5*( diff[i-1] + diff[i]  ))

mass_e_grid =                   grider.grid_propertie( mass_e,                'step' )
dielec_grid =                   grider.grid_propertie( dielec,                'step' )
Band_Edge_Potential_grid =      grider.grid_propertie( Band_Edge_Potential,   'step' )
Nd_grid =                       grider.grid_propertie( Nd,                    'step' )


########################## Ciclo autoconsistente ##########################

# phi = potencial electrostático (V); energía de conducción V = Ec - phi
phi = np.full_like(x, -Phi_B)

print("Iniciando convergencia Poisson-Schrödinger...")
converged = False
for i in range(200):

    V_total = Band_Edge_Potential_grid - phi
    values, funct = mfd.finite_differences_mod( V_total, mass_e_grid, diff, L )

    delta_phi, n3d = pm.poisson( phi, Nd_grid, dielec_grid, mass_e_grid, Fermi_E,
                                 values[:n_states], funct[:, :n_states], diff, L, x, T, -Phi_B )

    alpha = 0.3 if i < 4 else 1.0       # amortiguamiento en las primeras iteraciones
    phi = phi + alpha*delta_phi

    err = np.max(np.abs(delta_phi))
    print(f'Iteración {i:02d} | E0 = {values[0]*1000:8.3f} meV | E1 = {values[1]*1000:8.3f} meV | max|dphi| = {err:.2e} V')
    if err < tol:
        converged = True
        break

if not converged:
    print('No convergió')

V_total = Band_Edge_Potential_grid - phi
ns = np.sum(n3d*L*1E-10)/1E4            # cm^-2
i_pk = np.argmax(n3d*(x > 400))
print(f'n_s = {ns:.3e} cm^-2 | pico de n a {x[i_pk]-400:.0f} Å de la interfaz (paper: 85 Å)')


########################## Gráficas ##########################

fig, ax1 = plt.subplots(figsize=(8,5))
ax1.plot(x, V_total, 'b-', label='E_c autoconsistente')
ax1.axhline(Fermi_E, color='k', linestyle=':', label='E_F')
for k in range(2):
    ax1.axhline(values[k], color='r', linestyle='--', lw=0.8)
ax1.set_xlim(0, 2000)
ax1.set_ylim(-0.2, 0.8)
ax1.set_xlabel("Posición (Å)")
ax1.set_ylabel("Energía (eV)")

ax2 = ax1.twinx()
ax2.semilogy(x, np.maximum(n3d/1E6, 1E10), 'g-', label='n (cm$^{-3}$)')
ax2.set_ylim(1E15, 1E18)
ax2.set_ylabel("n (cm$^{-3}$)")

ax1.legend(loc='upper right')
plt.title("Heterounión GaAs/Al$_{0.3}$Ga$_{0.7}$As (Tan et al. 1990, Fig. 4)")
plt.tight_layout()
plt.show()
