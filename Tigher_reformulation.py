""" 
Imports the params from the Params.py and begins generating the model for
P-median problem with radius formulation. 

"""
import Parser 
import gurobipy as gp
import time 

# n,m,p, d, D, Gi, temp = Parser.generate_params("pmed1")

def p_median_reformulation(n,m,p, d, D, Gi, temp): 
    """ 
    Model for P_median problem with radius reformulation 

    """

    epsilon = 1e-6

    # Initialize model
    model = gp.Model()

    # Create variables
    y = {}
    z = {}
    for i in range(n):
        y[i] = model.addVar(lb=0, ub= 1.0, vtype= gp.GRB.CONTINUOUS)
        z[i] = {}
        for k in range(Gi[i]-1):
            z[i][k] = model.addVar(lb = 0, vtype=gp.GRB.CONTINUOUS)

    # Set objective function
    obj = 0
    for i in range(n):
        for k in range(1,Gi[i]):
            obj += (D[i][k] - D[i][k-1]) * z[i][k-1]
    model.setObjective(obj, gp.GRB.MINIMIZE)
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
    t0 = time.time()
    model.optimize()
    t1 = time.time()
    print(f"Time taken to execute the model: {t1-t0}") 
    model.setParam('TimeLimit', 7200)
    model.setParam('Threads', 1)
    objective_val = model.objVal
    print("Optimal=", model.objVal)
    print("BBnodes=", model.getAttr(gp.GRB.Attr.NodeCount))
    print("Status=", model.getAttr(gp.GRB.Attr.Status))
    iterations = model.IterCount
    print("Number of iterations reached: ", iterations)


    for i in range(n):
        for k in range(Gi[i]-1):
            print("z[{},{}] = {}".format(i, k, z[i][k].x)) # Telescopic sum - This is a pattern variable.. 
            
    facility_with_customers = []
    for i in range(n): 
        if y[i].x > 0.5: 
            #print(f"Open facilities are {i} ")
            print("y[{}] = {}".format(i, y[i].x))
            facility_with_customers.append(i)
            
    non_repeated_list = set(facility_with_customers)
    print(non_repeated_list)

    return  t1-t0,  objective_val, iterations, non_repeated_list

# n, m, p, d, D, Gi, temp = Parser.generate_params("pmed39")

# {323, 777, 46, 593, 113, 86}
# p_median_reformulation(n, m, p, d, D, Gi, temp)
# {66, 98, 36, 5, 7, 40, 11, 44, 57, 94}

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




