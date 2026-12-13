import Schrodinger_Poisson as sp

Materials = [ "AlGaN", "GaN" ]
thick = [ 200E-10, 40E-10 ]
points = [ 200, 1 ]
factor = [ 0.3, 1 ]
composition = []
thickness = []
numpoints = []

structure = []
j = 0
for mat in Materials:
    for i in range(  points[j] ):
        structure.append(mat)
        composition.append( factor[j]*( points[j] -  i )/points[j]  )
        thickness.append( thick[j]/points[j] )
        numpoints.append( 1 )

    j +=1
substrate = "GaN"
sp.calculator_Schordinger( structure, substrate, composition, thickness, numpoints, Schordinger = True, Poisson = True, Nd = [0], Phi_B = 0.0, T = 300 )