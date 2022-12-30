""" 
Imports the params from the Params.py and begins generating the model for
P-median problem with radius formulation. 

"""
import Parser 
import gurobipy as gp

n,m,p, d, D, Gi, temp = Parser.generate_params("pmed1")
print(D)


epsilon = 1e-6

# Initialize model
model = gp.Model()

# Create variables
y = {}
z = {}
for i in range(n):
    y[i] = model.addVar(lb=0.0, ub= 1.0, vtype=gp.GRB.BINARY)
    z[i] = {}
    for k in range(Gi[i]-1):
        z[i][k] = model.addVar(lb=0.0, vtype=gp.GRB.CONTINUOUS)

# Set objective function
obj = 0
for i in range(n):
    for k in range(1,Gi[i]):
        obj += (D[i][k] - D[i][k-1]) * z[i][k-1]
model.setObjective(obj, gp.GRB.MINIMIZE)
model.write("abc.lp")
# Add constraints

# Locate P clusters
cons1 = 0
for i in range(n):
    cons1 += y[i]
model.addConstr(cons1 == p)

for i in range(n):
    for k in range(1,Gi[i]):
        cons2 = gp.LinExpr()
        for j in range(n):
            if d[i][j] < (D[i][k] - epsilon):
                cons2 += y[j]
        model.addConstr(z[i][k-1] + cons2 >= 1)

# # Solve model
model.optimize()
model.write("reformulation.lp")
model.setParam('TimeLimit', 7200)
model.setParam('Threads', 1)
print("Optimal=", model.objVal)
print("BBnodes=", model.getAttr(gp.GRB.Attr.NodeCount))
print("Status=", model.getAttr(gp.GRB.Attr.Status))


for i in range(n):
    for k in range(Gi[i]-1):
        print("z[{},{}] = {}".format(i, k, z[i][k].x)) # Telescopic sum - This is a pattern variable.. 
        
for i in range(n): 
    if y[i].x > 0.5: 
        #print(f"Open facilities are {i} ")
        print("y[{}] = {}".format(i, y[i].x))
        

# Solution from base p median problem 
# # y[6] = 1.0
# # y[12] = 1.0
# # y[64] = 1.0
# # y[90] = 1.0
# # y[98] = 1.0

# Solution from the reformulation 
# y[6] = 1.0
# y[12] = 1.0
# y[64] = 1.0
# y[90] = 1.0
# y[98] = 1.0




