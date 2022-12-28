
import math
import random
import numpy as np 
import gurobipy as gp

def distance(x1, y1, x2, y2):
    return math.sqrt((x2-x1)**2 + (y2-y1)**2)


def make_data(n):
    random.seed(10)
    x = [random.random() for i in range(n)]
    y = [random.random() for i in range(n)]
    c = {}
    for i in range(n):
        c[i] ={}
        for j in range(n):
            c[i][j] = distance(x[i],y[i],x[j],y[j])
    return c, x, y

n= 10
p =5
d,x,y = make_data(n)
print(d)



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
        print("y[{}] = {}".format(i, y[i].x))

facilites_with_custs = []       
for i in range(n): 
    for j in range(n): 
        if x[i][j].x > 0.5: 
            facilites_with_custs.append(j)
            print(f"customer {i} gets allocated to facility {j}")
            print("x[{}{}] = {}".format(i,j, x[i][j].x))

non_repeated_list = set(facilites_with_custs)
print(non_repeated_list)

