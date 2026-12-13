import Schrodinger_Poisson as sp

Materials = [ "AlGaN", "GaN" ]
thick = [200, 2400]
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
substrate = "Si"
mesh = [[100,2],[100,4],[150,8],[50,16]]
Nd=[0]*len(structure)


sp.calculator_Schordinger( structure, substrate, composition, thickness, mesh, Schordinger = True, Poisson = True, Nd = Nd, Phi_B = 1.0, T = 300 )