#########################################################################################################
# Contains the code to conduct time experiments for the P median problem 
# P median problem with radius formulation solved with Lagragian Relaxation and subgradient optimisation 
                
# Author: Ishaan Jolly 
# Date: 29 Jan 2023 
######################################################################################################

import Parser 
from LR_tighter_reformulation import subgradient_optimization
import matplotlib.pyplot as plt


data  =  [f"pmed{i}" for i in range(1,41)] # All data instances 
for i in data[:]: 
    n, m, p, d, D, Gi, temp = Parser.generate_params(i)
    max_iter = 1000 
    
    # Optimize model with subgradient optimization
    LB_ls = subgradient_optimization(Gi,n, p, d, D,max_iter = max_iter, epsilon = 1e-6)
    plt.plot(range(len(LB_ls)), LB_ls, color = 'm') 
    plt.scatter(range(len(LB_ls)), LB_ls, color = 'm')
    plt.xlabel("Iterations")
    plt.savefig(f"Image/LR_{i}.png")
    # plt.show()
    plt.close()
    
