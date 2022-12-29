""" 
Parses through the text files and generates the params based on the input file. 

"""

import numpy as np
import time
import copy
from typing import List, Tuple

def generate_params(path: str): 
    """ 
    Generates parameters d, D, G from the paper. 
    
    """
    with open("./Data/" + f"{path}" +".txt", "r") as in_file:
        read_lines = [line.rstrip() for line in in_file]
        n = int(read_lines[0].split()[0])
        m = int(read_lines[0].split()[1])
        p = int(read_lines[0].split()[2])
        print(f"The value of n: {n}") # Size of problem, number of customers 
        print(f"The value of p: {p}") # Facilities to locate value using value in the file 
        
        x = [int(read_lines[i].split()[0]) for i in range(1, m)]
        y = [int(read_lines[i].split()[1]) for i in range(1, m)]
        line = [int(read_lines[i].split()[2]) for i in range(1, m)]
        
        d = np.array([[0] * (n+1) for _ in range(n+1)])
        #print(d.shape)
        for i, j, k in zip(x,y,line):
            #if (i ==1, j ==29, k ==6): 
            
            d[i][j] = k # Lower triangular 
            d[j][i] = k # Upper triangular 
            d[i][i] = 0 # Diagonal should be 0  
            
    
        d = np.delete(d,(0), axis =0) # Remove the first row 
        d = np.delete(d,(0), axis = 1) # Remove the first column 
        
        d = floyd_marshall_cost_matrix(d)
        
        D = []
        Gi = [[] for _ in range(n)]
        for i in range(n):
            dist_temp = []
            temp = copy.copy(d[i])
            #temp.sort()  # Sort the distances in ascending order.
            temp = list(set(temp))  # Eliminates repeated distances
            temp.sort()
            Gi[i] = len(temp)
            D.append(temp)
    
    return n,m,p, d, D, Gi,temp 




def floyd_marshall_cost_matrix(d: np.array, verbose = False): 
    """ 
    Shortage of time called for quick generation of floyd_mashall_cost_matrix
    
    """
    
    v = len(d)

    # path reconstruction matrix
    p = np.zeros(d.shape)
    for i in range(0,v):
        for j in range(0,v):
            p[i,j] = i
            if (i != j and d[i,j] == 0): 
                p[i,j] = -30000 
                d[i,j] = 30000 # set zeros to any large number which is bigger then the longest way

    for k in range(0,v):
        for i in range(0,v):
            for j in range(0,v):
                if d[i,j] > d[i,k] + d[k,j]:
                    d[i,j] = d[i,k] + d[k,j]
                    p[i,j] = p[k,j]
                    

    # show p matrix
    if verbose: 
        print(p[0])
        
    return d
    

n,m,p, d, D, Gi,temp  = generate_params("pmed1")
#print(d[0])


