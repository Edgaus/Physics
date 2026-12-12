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

# Polarización espontánea no lineal [Amb02], C/m^2. Ojo: da Psp(GaN) = -0.034, no el -0.029 de
# [BFV97]; no mezcles ambos en una misma interfaz., x = fracción del elemento A en A_xGa_{1-x}N
PSP_NO_LINEAL = {
    "AlGaN": lambda x: -0.090 * x - 0.034 * (1 - x) + 0.019 * x * (1 - x),
    "InGaN": lambda x: -0.042 * x - 0.034 * (1 - x) + 0.038 * x * (1 - x),
}

# Fracción de la discontinuidad de gap que cae en la banda de conducción
DEC_FRACCION = 0.7       # VERIFICAR: valor típico 0.63-0.7 para AlGaN/GaN e InGaN/GaN


# ---------------------------------------------------------------------------
# Funciones de material (relaciones de la sección 2 del reporte)
# ---------------------------------------------------------------------------
def eg_binario(nombre, T=300.0):
    """Gap de un binario con Varshni: Eg(T) = Eg0 - alpha T^2 / (T + beta)."""
    p = BINARIOS[nombre]
    return p["Eg0"] - p["alpha"] * T**2 / (T + p["beta"])


def _binario(elem):
    return {"Al": "AlN", "In": "InN", "Ga": "GaN"}[elem]


def vegard(prop, A, x, B="Ga"):
    """Interpolación lineal de una propiedad de A_xB_{1-x}N."""
    return x * BINARIOS[_binario(A)][prop] + (1 - x) * BINARIOS[_binario(B)][prop]


def eg_aleacion(A, x, T=300.0, B="Ga"):
    """Gap de A_xB_{1-x}N con curvatura: x Eg_A + (1-x) Eg_B - b x (1-x)."""
    b = BOWING_EG[(A, B)]
    return x * eg_binario(_binario(A), T) + (1 - x) * eg_binario(_binario(B), T) - b * x * (1 - x)


def psp(A, x):
    """Polarización espontánea de A_xGa_{1-x}N (no lineal, [Amb02])."""
    return PSP_NO_LINEAL[f"{A}GaN"](x)


def ppz_sobre_gan(A, x):
    """Polarización piezoeléctrica de A_xGa_{1-x}N tensada sobre GaN relajado (ec. de la sección 2).

    P_pz = 2 (a0_GaN - a)/a * (e31 - e33 C13/C33), con a, e_ij, C_ij de la aleación por Vegard.
    """
    a = vegard("a", A, x)
    a0 = BINARIOS["GaN"]["a"]
    e31, e33 = vegard("e31", A, x), vegard("e33", A, x)
    C13, C33 = vegard("C13", A, x), vegard("C33", A, x)
    return 2 * (a0 - a) / a * (e31 - e33 * C13 / C33)


def sigma_interfaz_cm2(A_arriba, x_arriba, A_abajo=None, x_abajo=0.0):
    """Densidad de carga ligada en una interfaz, en cm^-2 (positiva = atrae electrones).

    sigma = P_abajo - P_arriba (P total = espontánea + piezo, capas tensadas sobre GaN).
    Ejemplo: GaN arriba de Al0.25Ga0.75N -> carga negativa (barrera del riesgo 1).
    """
    def p_total(A, x):
        if A is None or x == 0:
            return PSP_NO_LINEAL["AlGaN"](0.0)   # GaN con la misma fórmula, para ser consistente
        return psp(A, x) + ppz_sobre_gan(A, x)

    sigma = p_total(A_abajo, x_abajo) - p_total(A_arriba, x_arriba)
    return sigma / q * 1e-4


def rho_graduado_cm3(A, x_final, espesor_m):
    """Carga ligada volumétrica de una capa graduada linealmente de 0 a x_final (cm^-3).

    rho = -dP/dz  ->  ~ -(P(x_final) - P(0)) / espesor. Positiva -> slab de electrones (Jena 2002).
    """
    dP = (psp(A, x_final) + ppz_sobre_gan(A, x_final)) - psp(A, 0.0)
    return -dP / espesor_m / q * 1e-6


def lambda_nm(E_eV):
    return HC_EV_NM / E_eV


# ---------------------------------------------------------------------------
# Recombinación (modelo ABC). VERIFICAR: valores típicos de InGaN, ajustar a nanocolumnas.
# ---------------------------------------------------------------------------
ABC = dict(
    A=1e7,       # s^-1, Shockley-Read-Hall (nanocolumnas: superficie lateral puede subirlo)
    B=2e-11,     # cm^3/s, radiativo
    C=1e-30,     # cm^6/s, Auger
)

# ---------------------------------------------------------------------------
# Diseño (valores orientativos del reporte, sección 3.1; son elecciones, no datos)
# ---------------------------------------------------------------------------
DISENO = dict(
    x_Al_canal=0.25,           # Al final del canal graduado
    t_canal=40e-9,             # m (30-50 nm)
    t_nGaN_semilla=75e-9,      # m (50-100 nm)
    N_Si_semilla=3e18,         # cm^-3
    N_Si_nanocolumna=3e18,     # cm^-3
    N_Mg_pAlGaN=1e19,          # cm^-3, EBL 10-20 nm
    N_Mg_pGaN=3e19,            # cm^-3 (~1e17-1e18 huecos)
    t_pozo=2.5e-9,             # m
    lambda_azul_nm=450.0,
    lambda_verde_nm=520.0,
    pitch_nanocolumnas=400e-9, # m, fijo (Kishino); el color lo da d(x)
    T=300.0,                   # K
)


if __name__ == "__main__":
    T = DISENO["T"]
    for n in BINARIOS:
        print(f"Eg({n}, {T:.0f} K) = {eg_binario(n, T):.3f} eV")
    x = DISENO["x_Al_canal"]
    print(f"Eg(Al{x}Ga{1-x:.2f}N) = {eg_aleacion('Al', x, T):.3f} eV")
    s = sigma_interfaz_cm2(None, 0, "Al", x)
    print(f"Carga en GaN arriba de Al{x}GaN: {s:.2e} cm^-2  -> delta de Si >= {abs(s):.1e} cm^-2")
    print(f"Carga volumétrica del canal graduado: {rho_graduado_cm3('Al', x, DISENO['t_canal']):.2e} cm^-3")
    for xin in (0.15, 0.20, 0.25):
        E = eg_aleacion("In", xin, T)
        print(f"In{xin:.2f}GaN: Eg = {E:.3f} eV, lambda (sin QCSE ni confinamiento) = {lambda_nm(E):.0f} nm")
