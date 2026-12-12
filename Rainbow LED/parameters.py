"""
Parámetros de material y de diseño del LED arcoíris (nanocolumnas InGaN + canal de AlGaN graduado).

Fuentes principales
-------------------
[VM03] I. Vurgaftman y J. R. Meyer, J. Appl. Phys. 94, 3675 (2003). doi:10.1063/1.1600519
[BFV97] F. Bernardini, V. Fiorentini y D. Vanderbilt, Phys. Rev. B 56, R10024 (1997).
[Amb02] O. Ambacher et al., J. Phys.: Condens. Matter 14, 3399 (2002).

Convenciones
------------
* Wurtzita, cara Ga (0001). Polarizaciones en C/m^2 (negativas = apuntan hacia el sustrato).
* Energías en eV, longitudes en m salvo que el nombre diga otra cosa (_nm, _A).
* Todo lo que dice "VERIFICAR" está escrito de memoria o es un valor típico: confírmalo
  contra la fuente antes de usarlo en el reporte.
"""

import numpy as np

# ---------------------------------------------------------------------------
# Constantes físicas (CODATA)
# ---------------------------------------------------------------------------
q = 1.602176634e-19        # C
eps0 = 8.8541878128e-12    # F/m
kB = 8.617333262e-5        # eV/K
h = 6.62607015e-34         # J s
hbar = h / (2 * np.pi)
c0 = 299792458.0           # m/s
m0 = 9.1093837015e-31      # kg
HC_EV_NM = 1239.841984     # E[eV] = HC_EV_NM / lambda[nm]

# ---------------------------------------------------------------------------
# Binarios
# ---------------------------------------------------------------------------
BINARIOS = {
    "GaN": dict(
        Eg0=3.510, alpha=0.909e-3, beta=830.0,     # [VM03] Varshni: eV, eV/K, K
        a=3.189e-10, c=5.185e-10,                  # [VM03] constantes de red (m)
        C11=390e9, C12=145e9, C13=106e9, C33=398e9, C44=105e9,  # [VM03] Pa
        Psp=-0.029, e31=-0.49, e33=0.73,           # [BFV97] C/m^2
        me=0.20,                                   # [VM03] m*/m0 electrones
        mhh=1.0,                                   # VERIFICAR: hueco pesado, valor típico
        eps_r=10.4,                                # VERIFICAR: estática, paralela a c
    ),
    "AlN": dict(
        Eg0=6.25, alpha=1.799e-3, beta=1462.0,     # [VM03]
        a=3.112e-10, c=4.982e-10,                  # [VM03]
        C11=396e9, C12=137e9, C13=108e9, C33=373e9, C44=116e9,  # [VM03]
        Psp=-0.081, e31=-0.60, e33=1.46,           # [BFV97]
        me=0.32,                                   # VERIFICAR [VM03]
        mhh=3.5,                                   # VERIFICAR: valor típico
        eps_r=8.5,                                 # VERIFICAR
    ),
    "InN": dict(
        Eg0=0.78, alpha=0.245e-3, beta=624.0,      # [VM03] (gap "nuevo" ~0.7 eV a 300 K)
        a=3.545e-10, c=5.703e-10,                  # [VM03]
        C11=223e9, C12=115e9, C13=92e9, C33=224e9, C44=48e9,    # [VM03]
        Psp=-0.032, e31=-0.57, e33=0.97,           # [BFV97]
        me=0.07,                                   # [VM03]
        mhh=1.6,                                   # VERIFICAR: valor típico
        eps_r=15.3,                                # VERIFICAR
    ),
}

# Parámetros de curvatura (bowing) del gap, eV
BOWING_EG = {
    ("Al", "Ga"): 0.8,   # [VM03] AlGaN. VERIFICAR (otras fuentes usan 1.0)
    ("In", "Ga"): 1.4,   # [VM03] InGaN
    ("Al", "In"): 3.4,   # VERIFICAR [VM03] AlInN
}

