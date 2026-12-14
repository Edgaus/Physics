# Programa para ver la emision del In en InGaN
import numpy as np
from scipy.optimize import least_squares
from matplotlib import pyplot as plt
import parameters as par
import Schrodinger_Poisson as ps
import pandas as pd


def model_function(a, d, Pdes, Jin, Jga):
    xIn = Jin*(1 - Pdes)/( Jin*(1 - Pdes) * Jga  )


    return energy




xIn = 0.23

Structure =   [ 'GaN', '  InGaN', 'GaN'  ]
thickness =   [ 2000, 30, 2000  ]
composition = [ 0, xIn, 0 ]
points      = [ 1,   5,  1     ]
Nd = 0



df_exp = pd.read_csv(  "Sekiguchi_data.txt" )


mesh = [[int((sum(thickness) - 1000)/2), 2], [200, 5]]
_, _, _, _ , energy = ps.calculator_Schordinger( Structure, "GaN", composition, thickness, mesh, Poisson = False, Nd = Nd, Phi_B = 0.0, T = 300,
                                     archivo=f"S1.png", xmax = sum(thickness),
                                     z0 = thickness[0] + thickness[1]/2, z1 = sum(thickness[:-1]) + 200, zoom_E = (-0.3, 1.4))