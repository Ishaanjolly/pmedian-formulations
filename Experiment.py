#########################################################################################################
                # Contains the code to conduct time experiments for the P median problem 
                # P median problem with radius formulation 
                
# Author: Ishaan Jolly 
# Date: 20 December 2022 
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
table.field_names = ["Instance", "n", "p", "Objective_val", "I1", "I2" ,"T1", "T2"]

list_n = []
list_p = []
list_t1 = []
list_t2 = []
list_I1 = []
list_I2 = []

data  =  [f"pmed{i}" for i in range(1,41)] # All data instances 
for i in data[:3]: 
    
    n, m, p, d, D, Gi, temp = Parser.generate_params(i)
    t1, objective_val_1, iterations_1, non_repeated_list_1 = p_median(n, m, p, d, D, Gi, temp)
    t2, objective_val_2, iterations_2, non_repeated_list_2 = p_median_reformulation(n, m, p, d, D, Gi, temp)
    if round(objective_val_1,2) == round(objective_val_2,2): 
    # Add a row to the table with the values for each data instance
        table.add_row([i, n, p, iterations_1, iterations_2, round(objective_val_1,2),round(t1, 2),round(t2, 2)]) # round(t1, 2),round(t2, 2)
        list_n.append(n)
        list_p.append(p)
        list_t1.append(t1)
        list_t2.append(t2)
        list_I1.append(iterations_1)
        list_I2.append(iterations_2)
    else: 
        print(f"Objective for P median Problem, general: {objective_val_1}")
        print(f"Objective for P median Problem with Reformulation, general: {objective_val_2}")
    
# Print the table
print(table)

plt.plot(list_n, list_I1)
plt.xlabel("n")
plt.ylabel("Iterations to reach optimality")
plt.title("n vs Iteration count")
plt.show()
plt.savefig("Image/n_iterations_count1.png")
plt.plot(list_n, list_I2)
plt.xlabel("n")
plt.ylabel("Iterations to reach optimality")
plt.title("n vs Iteration count")
plt.show()
plt.savefig("Image/n_iterations_count2.png")
plt.plot(list_n, list_t1)
plt.xlabel("n")
plt.ylabel("T1")
plt.title("n vs T1")
plt.show()
plt.savefig("Image/n_T1.png")
plt.plot(list_n, list_t2)
plt.xlabel("n")
plt.ylabel("T2")
plt.title("n vs T2")
plt.show()
plt.savefig("Image/n_T2.png")
# plt.plot(list_p, list_t1)
# plt.xlabel("p")
# plt.ylabel("T1")
# plt.title("p vs T1")
# plt.show()
# plt.plot(list_p, list_t2)
# plt.xlabel("p")
# plt.ylabel("T2")
# plt.title("p vs T2")
# plt.show()
plt.plot(list_t1,list_t2)
plt.xlabel("T1")
plt.ylabel("T2")
plt.title("T1 vs T2")
plt.show()
plt.savefig("Image/T1_T2.png")
    

    


