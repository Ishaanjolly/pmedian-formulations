"""
This is a general p-median problem 


"""
# import the Gurobi Python module
import gurobipy as gp
import Parser 

n,m,p, d, D, Gi, temp = Parser.generate_params("pmed1")

# create a new model
m = gp.Model()

# # define the decision variables
# x = m.addVars(range(n), range(n), vtype=gp.GRB.BINARY, name='x')
# y = m.addVars(range(n), vtype=gp.GRB.BINARY, name='y')

x = {}
y = {} 
for i in range(n): 
    x[i] = {}
    y[i] = m.addVar(vtype=gp.GRB.BINARY)
    for j in range(n): 
        x[i][j] = m.addVar(vtype = gp.GRB.BINARY)
    

# define the objective function
m.setObjective(gp.quicksum(d[i][j]*x[i][j] for i in range(n) for j in range(n)), sense=gp.GRB.MINIMIZE)

# define the constraints
for i in range(n):
    m.addConstr(gp.quicksum(x[i][j] for j in range(n)) == 1)

m.addConstr(gp.quicksum(y[j] for j in range(n)) == p)

for i in range(n):
    for j in range(n):
        m.addConstr(x[i][j] - y[j] <= 0)

# optimize the model
m.optimize()   
m.write("Pmedian.lp")
print(f'Objective value: {m.objVal}')

# print(f'x: {[v.x for v in x.values()]}')
# print(f'y: {[v.x for v in y.values()]}')


