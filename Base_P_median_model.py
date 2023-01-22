"""
This is a general p-median problem 

"""
# import the Gurobi Python module
import gurobipy as gp
import Parser 
import time 

# n, m, p, d, D, Gi, temp = Parser.generate_params("pmed40")

# d_new = {}
# for i in range(n): 
#     d_new[i] = {}
#     for j in range(n): 
#         d_new[i][j] = d[i][j]
# print(d_new)

def p_median(n, m, p, d, D, Gi, temp): 
    """ 
    
    """
    # create a new model
    m = gp.Model() # Model object 

    x = {}
    y = {} 
    for i in range(n): 
        x[i] = {}
        y[i] = m.addVar(lb=0,ub=1, vtype=gp.GRB.CONTINUOUS)
        for j in range(n): 
            x[i][j] = m.addVar(lb=0,ub=1, vtype = gp.GRB.CONTINUOUS)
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
    t0 = time.time()
    m.optimize()
    t1 = time.time()
    print(f"Time required to execute the model {t1-t0}")
    #m.write("reformulation.lp")
    m.setParam('TimeLimit', 7200)
    m.setParam('Threads', 1)
    iterations = m.IterCount
    print("Number of iterations reached: ", iterations)
    objective_val = m.objVal 
    print("Objective value: ",m.objVal )

    for i in range(n): 
        if y[i].x > 0.5: 
            print("y[{}] = {}".format(i, y[i].x))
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
    
    
    return t1-t0, objective_val, iterations,  non_repeated_list 

n, m, p, d, D, Gi, temp = Parser.generate_params("pmed3")
p_median(n, m, p, d, D, Gi, temp)


# {66, 98, 36, 5, 7, 40, 11, 44, 57, 94}
# {66, 98, 36, 5, 7, 40, 11, 44, 57, 94}
# y[6] = 1.0
# y[12] = 1.0
# y[64] = 1.0
# y[90] = 1.0
# y[98] = 1.0