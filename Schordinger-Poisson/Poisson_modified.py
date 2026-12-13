import numpy as np
from scipy.linalg import solve_banded
from scipy.special import expit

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
