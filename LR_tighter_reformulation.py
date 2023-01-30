""" 
Imports the params from the Params.py and begins generating the model for
P-median problem with radius formulation. 

"""
import Parser 
import gurobipy as gp
import time 
import numpy as np
import matplotlib.pyplot as plt 

# n,m,p, d, D, Gi, temp = Parser.generate_params("pmed1")

def p_median_lagrangian(n,p, d, D, Gi, lambda_ik): 
    """ 
    Model for P_median problem with radius reformulation and lagragina relaxation 

    """

    epsilon = 1e-6

    # Initialize model
    model = gp.Model()

    # Create variables
    y = {}
    z = {}
    for i in range(n):
        y[i] = model.addVar(lb=0, ub= 1.0, vtype= gp.GRB.BINARY) # Relaxed 
        z[i] = {}
        for k in range(1, Gi[i]):
            z[i][k] = model.addVar(lb = 0, vtype=gp.GRB.BINARY) # Relaxed
    
    
       
    # Objective function 
    obj = 0
    for i in range(n):
        for k in range(1, Gi[i]-1):
            obj += (D[i][k] - D[i][k-1] - lambda_ik[i][k]) * z[i][k]
            obj += lambda_ik[i][k]
            for j in range(n):
                if d[i][j] < (D[i][k] - epsilon):
                    obj -= lambda_ik[i][k] * y[j]

    model.setObjective(obj , gp.GRB.MINIMIZE)
    
    model.update() # Update the model with new lagrangian values


    # Locate P clusters
    cons1 = 0
    for i in range(n):
        cons1 += y[i]
    model.addConstr(cons1 == p)

    return model, z, y 

def p_median_reformulation(n,p, d, D, Gi): 
    """ 
    Reformulation without lagragian relaxation to the upper bound 

    """

    epsilon = 1e-6

    # Initialize model
    model = gp.Model()

    # Create variables
    y = {}
    z = {}
    for i in range(n):
        y[i] = model.addVar(lb=0, ub= 1.0, vtype= gp.GRB.BINARY)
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

    # 1. Locate P clusters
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


    model.optimize()

    objective_val = model.objVal

    return  objective_val


def subgradient_optimization(Gi,n, p, d, D,max_iter = 1000, epsilon = 1e-6 ): 
    """ 
    Creates a subgradient optimizer for solving the p median problem 
    We take max_iter = 1000 for instance 
    
    """
    # Fix the intial value of lambda 
    
    alphah = 10
    th = 0 
    LB_ls = []
    best_lb = float("-inf") 
    
    lambda_ik = {}
    for i in range(n):
        lambda_ik[i] = {}
        for k in range(1, Gi[i]):
            lambda_ik[i][k] = 0.01
    
    UB = p_median_reformulation(n,p, d, D, Gi) # Without Lagrangian - required only once
    print("Upper bound: ", UB)
    
    
    for h in range(max_iter): 
        model, z, y= p_median_lagrangian(n,p, d, D, Gi, lambda_ik) # Lagrangian
        model.optimize()
        if model.status == gp.GRB.OPTIMAL:
            LB = model.objVal
            print("Lower bound: ", LB)
            LB_ls.append(LB)
            
            # Controlling the ascent
            if LB > best_lb:
                best_lb = LB
                consecutive_worse = 0
                alphah *= 0.995  # update step size
            else:
                consecutive_worse += 1
                if consecutive_worse >= 10:  # if the lower bound is worse for 10 consecutive iterations
                    alphah *= 0.5  # halve the step size
                    consecutive_worse = 0  # reset the number of consecutive worse lower bounds
                    
        #Compute subgradient by accessing the variable values
        sh = {}
        for i in range(n):
            sh[i] = {}
            for k in range(1,Gi[i]):
                sh[i][k] = 1 - z[i][k].X - sum(y[j].X for j in range(n) if d[i][j] < (D[i][k] - epsilon))
        
        
        th = alphah * (UB - LB) / sum(sh[i][k] ** 2 for i in range(n) for k in range(1, Gi[i]))
        
             
        for i in range(n):
            for k in range(1, Gi[i]):
                lambda_ik[i][k] = max(0, lambda_ik[i][k] + th * sh[i][k])
        
        print("Optimality GAP: ", round(((UB - LB)/UB)*100,2), "%") 
        print("Step size: ", round(th,2))    
            
        if round(((UB-LB)/UB)*100,2) <= 1.5: 
            break  
        
    return LB_ls
            


# def main(): 
    
#     n, m, p, d, D, Gi, temp = Parser.generate_params("pmed1")
#     max_iter = 1000 
    
#     # Optimize model with subgradient optimization
#     LB_ls = subgradient_optimization(Gi,n, p, d, D,max_iter = max_iter, epsilon = 1e-6)
#     plt.plot(range(len(LB_ls)), LB_ls, color = 'm') 
#     plt.scatter(range(len(LB_ls)), LB_ls, color = 'm')
#     plt.show()
#     plt.savefig("Image/LR.png")

    
# main() 

    
    
        
    
            
    
    
    
            

# def subgradient_optimization(lambda_ik , z, y, n, Gi, D, d, model, epsilon=1e-6, alpha=0.1, max_iter=1000):
 
#     # Initialize loop
#     UB = model.getAttr(gp.GRB.Attr.ObjVal)
#     for h in range(max_iter):
#         model.optimize()
#         # Compute subgradient
#         sh = {}
#         for i in range(n):
#             for k in range(2,Gi[i]):
#                 sh[i][k] = 1 - z[i][k] - sum(y[j] for j in range(n) if d[i][j] < (D[i][k] - epsilon))
        
#         # Compute step size
#         th = alpha * (UB - model.getAttr(gp.GRB.Attr.ObjVal)) * sum(sh[i][k] ** 2 for i in range(n) for k in range(2, Gi[i]))
#         print(th)
#         # Update Lagrangian multipliers
#         for i in range(n):
#             for k in range(2, Gi[i]):
#                 lambda_ik[i][k-1] = max(0, lambda_ik[i][k-1] + th * (1 - z[i][k-1] - sum(y[j] for j in range(n) if c[i][j] < D[i][k])))

#         # Update upper bound
#         L = model.getAttr(gp.GRB.Attr.ObjVal)
#         th = alpha * (UB - L) / sum((1 - z[i][k-1] - sum(y[j] for j in range(n) if d[i][j] < (D[i][k] - epsilon))) ** 2 for i in range(n) for k in range(2, Gi[i]))
#         if th < epsilon:
#             break

#     return model
                


# n, m, p, d, D, Gi, temp = Parser.generate_params("pmed1")

# # # {323, 777, 46, 593, 113, 86}
# p_median_tight_reformulation(n, m, p, d, D, Gi, temp)
# # {66, 98, 36, 5, 7, 40, 11, 44, 57, 94}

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




