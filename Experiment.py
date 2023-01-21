#########################################################################################################
                # Contains the code to conduct time experiments for the P median problem 
                # P median problem with radius formulation 
######################################################################################################

from Base_P_median_model import * 
from Reformulation_model import * 
import Parser 
from prettytable import PrettyTable
import unittest
import matplotlib.pyplot as plt

# Initialize the table
table = PrettyTable()

# Set the headers for the table
table.field_names = ["Instance", "n", "p", "Objective_val", "T1", "T2"]

list_n = []
list_p = []
list_t1 = []
list_t2 = []

data  =  [f"pmed{i}" for i in range(1,41)] # All data instances 
for i in data[:]: 
    n, m, p, d, D, Gi, temp = Parser.generate_params(i)
    t1, objective_val_1, non_repeated_list_1 = p_median(n, m, p, d, D, Gi, temp)
    t2, objective_val_2, non_repeated_list_2 = p_median_reformulation(n, m, p, d, D, Gi, temp)
    if objective_val_1 == objective_val_2: 
    # Add a row to the table with the values for each data instance
        table.add_row([i, n, p, objective_val_1,round(t1, 2),round(t2, 2)]) # round(t1, 2),round(t2, 2)
        list_n.append(n)
        list_p.append(p)
        list_t1.append(t1)
        list_t2.append(t2)
    #else: 
        #print
    
# Print the table
print(table)

plt.plot(list_n, list_t1)
plt.xlabel("n")
plt.ylabel("T1")
plt.show()
plt.plot(list_n, list_t2)
plt.xlabel("n")
plt.ylabel("T2")
plt.show()
plt.plot(list_p, list_t1)
plt.xlabel("p")
plt.ylabel("T1")
plt.show()
plt.plot(list_p, list_t2)
plt.xlabel("n")
plt.ylabel("T2")
plt.show()
plt.plot(list_t1,list_t2)
plt.xlabel("T1")
plt.ylabel("T2")
plt.show()
    
# In my experiments the radius reformulation is performing worst each time.. 
    


