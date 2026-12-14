"""
Parámetros de material y de diseño del LED arcoíris (nanocolumnas InGaN + canal de AlGaN graduado).

Fuentes principales
-------------------
[VM03] I. Vurgaftman y J. R. Meyer, J. Appl. Phys. 94, 3675 (2003). doi:10.1063/1.1600519
[BFV97] F. Bernardini, V. Fiorentini y D. Vanderbilt, Phys. Rev. B 56, R10024 (1997).
[Amb02] O. Ambacher et al., J. Phys.: Condens. Matter 14, 3399 (2002).

Convenciones
------------
- Wurtzita, cara Ga (0001). Polarizaciones en C/m^2 (negativas = apuntan hacia el sustrato).
- Energías en eV, longitudes en m salvo que el nombre diga otra cosa (_nm, _A).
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
# Binarios y aleaciones
# ---------------------------------------------------------------------------
substrate = {
    "Si": dict(
        a=3.840e-10, c=3.840e-10,
    ),
    "GaAs": dict(
        a=5.6533e-10, c=5.6533e-10,
    ),  
    "Al2O3": dict(
        a=4.758e-10, c=12.991e-10,
    ),
    "GaN": dict(
        a=3.189e-10, c=5.185e-10,
    ),
    "AlN": dict(
        a=3.112e-10, c=4.982e-10,
    ),
}



BINARIOS = {
    "GaN": dict(
        Eg0=3.510, alpha=0.909e-3, beta=830.0,
        a=3.189e-10, c=5.185e-10,
        C11=390e9, C12=145e9, C13=106e9, C33=398e9, C44=105e9,
        Psp=-0.029, e31=-0.49, e33=0.73,
        me=0.20, mhh=1.0, eps_r=10.4,
    ),
    "AlN": dict(
        Eg0=6.25, alpha=1.799e-3, beta=1462.0,
        a=3.112e-10, c=4.982e-10,
        C11=396e9, C12=137e9, C13=108e9, C33=373e9, C44=116e9,
        Psp=-0.081, e31=-0.60, e33=1.46,
        me=0.32, mhh=3.5, eps_r=8.5,
    ),
    "InN": dict(
        Eg0=0.78, alpha=0.245e-3, beta=624.0,
        a=3.545e-10, c=5.703e-10,
        C11=223e9, C12=115e9, C13=92e9, C33=224e9, C44=48e9,
        Psp=-0.032, e31=-0.57, e33=0.97,
        me=0.07, mhh=1.6, eps_r=15.3,
    ),
    "AlAs": dict(
        Eg0 =3.10,
        a = 5.6611e-10, c = 5.6611e-10,
        me=0.15, mhh=1.6, eps_r=10.1,
        C11=0, C12=0, C13=0, C33=0, C44=0,
    ),
    "GaAs": dict(
        Eg0 =1.426,
        a = 5.6533e-10, c = 5.6533e-10,
        me=0.067, mhh=1.0, eps_r=13.18,
    ),
    "InAs": dict(
        Eg0 =0.354,
        a = 6.0583e-10, c = 6.0583e-10,
        me=0.023, mhh=0.41, eps_r=15.15,
    ),
}

TERNARIOS = {
    "AlGaN": ("AlN", "GaN"),
    "InGaN": ("InN", "GaN"),
    "AlInN": ("AlN", "InN"),
    "AlGaAs": ("AlAs", "GaAs"),
    "InGaAs": ("InAs", "GaAs"),
    "AlInAs": ("AlAs", "InAs"),
}

BOWING_EG = {
    ("AlN", "GaN"): 0.8,   # [VM03] AlGaN
    ("InN", "GaN"): 1.4,   # [VM03] InGaN
    ("AlN", "InN"): 3.4,   # [VM03] AlInN
    ("AlAs", "GaAs"): 0.61,
}

Nitruros = ["AlN", "GaN", "InN", "AlGaN", "InGaN", "AlInN"]
Arsenuros = ["AlAs", "GaAs", "InAs", "AlGaAs", "InGaAs", "AlInAs"]

def vegard(x, material, param):
    """Interpola A_x B_(1-x) N usando ley de Vegard (con bowing cuadrático en Eg0)."""
    if material not in TERNARIOS:
        raise ValueError(f"Material '{material}' no reconocido. Usa {list(TERNARIOS.keys())}.")

    extreme1, extreme2 = TERNARIOS[material]
    if param not in BINARIOS[extreme1]:
        raise ValueError(f"Parámetro '{param}' no válido.")

    bowing = BOWING_EG.get((extreme1, extreme2), 0.0) if param == "Eg0" else 0.0
    return (
        x * BINARIOS[extreme1][param]
        + (1.0 - x) * BINARIOS[extreme2][param]
        - bowing * x * (1.0 - x)
    )


def campo_polarizacion(material, x=1.0, a_real=None, polariti="Ga", P_ref=0.0):
    """
    Campo eléctrico interno (V/m) por polarización espontánea y piezoeléctrica.

    Parámetros
    ----------
    material : str
        "GaN", "AlN", "InN", "AlGaN", "InGaN" o "AlInN".
    x : float
        Fracción molar del primer catión (0 <= x <= 1). Ignorado para binarios.
    a_real : float o None
        Parámetro de red en el plano (m). Si es None, asume capa relajada (strain = 0).
    polariti : str
        "Ga", "Al" o "In" para cara metal [0001]; "N" para cara nitrógeno [000-1].
    P_ref : float
        Polarización total (C/m^2) de la barrera/sustrato de referencia (0.0 si está aislada).
    """
    if polariti in ("Ga", "Al", "In"):
        sign = 1.0
    elif polariti == "N":
        sign = -1.0
    else:
        raise ValueError(f"Polaridad '{polariti}' no reconocida. Usa 'Ga', 'Al', 'In' o 'N'.")

    if material in BINARIOS:
        props = BINARIOS[material]
    elif material in TERNARIOS:
        claves = ("a", "C13", "C33", "Psp", "e31", "e33", "eps_r")
        props = {k: vegard(x, material, k) for k in claves}
    else:
        raise ValueError(f"Material '{material}' no reconocido.")

    a0 = props["a"]
    eps1 = 0.0 if a_real is None else (a_real - a0) / a0

    P_pz = 2.0 * eps1 * (props["e31"] - props["e33"] * (props["C13"] / props["C33"]))
    P_tot = sign * (props["Psp"] + P_pz)

    return -(P_tot - P_ref) / (eps0 * props["eps_r"])


def varshni(material, T, x=1.0):
    if material in BINARIOS:
        b = BINARIOS[material]
        return b['Eg0'] - b.get('alpha', 0)*T**2/(T + b.get('beta', 1))
    if material in TERNARIOS:
        A, B = TERNARIOS[material]
        bow = BOWING_EG.get((A, B), 0.0)
        return x*varshni(A, T) + (1 - x)*varshni(B, T) - bow*x*(1 - x)