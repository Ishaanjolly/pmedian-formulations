"""
This is a general p-median problem 


"""
# import the Gurobi Python module
import gurobipy as gp
import Parser 

n, m, p, d, D, Gi, temp = Parser.generate_params("pmed1")

# d_new = {}
# for i in range(n): 
#     d_new[i] = {}
#     for j in range(n): 
#         d_new[i][j] = d[i][j]
# print(d_new)

# create a new model
m = gp.Model() # Model object 

x = {}
y = {} 
for i in range(n): 
    x[i] = {}
    y[i] = m.addVar(lb=0,ub=1, vtype=gp.GRB.BINARY)
    for j in range(n): 
        x[i][j] = m.addVar(lb=0,ub=1, vtype = gp.GRB.BINARY)
m.update()

# define the objective function
m.setObjective(gp.quicksum(d[i][j]*x[i][j] for i in range(n) for j in range(n)), sense=gp.GRB.MINIMIZE)
m.update()
# define the constraints
for i in range(n):
    m.addConstr(gp.quicksum(x[i][j] for j in range(n)) == 1)

m.addConstr(gp.quicksum(y[j] for j in range(n)) == p)

for i in range(n):
    for j in range(n):
        m.addConstr(x[i][j] - y[j] <= 0)
        
m.update()
m.optimize()   

print(f'Objective value: {m.objVal}')

for i in range(n): 
    if y[i].x > 0.5: 
        #print("y[{}] = {}".format(i, y[i].x))
        print(f"There is a facility at {i} that's open")
        

facilites_with_custs = []       
for i in range(n): 
    for j in range(n): 
        if x[i][j].x > 0.5: 
            facilites_with_custs.append(j)
            print(f"customer {i} gets allocated to facility {j}")
            #print("x[{}{}] = {}".format(i,j, x[i][j].x))

non_repeated_list = set(facilites_with_custs)
print(non_repeated_list)
m.write("pmedian.lp")


# y[6] = 1.0
# y[12] = 1.0
# y[64] = 1.0
# y[90] = 1.0
# y[98] = 1.0