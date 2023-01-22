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
for i in data[:-1]: 
    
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
plt.savefig("Image/n_iterations_count1.png")
plt.show()
plt.close()
plt.plot(list_n, list_I2)
plt.xlabel("n")
plt.ylabel("Iterations to reach optimality")
plt.title("n vs Iteration count")

plt.savefig("Image/n_iterations_count2.png")
plt.show()
plt.close()
plt.plot(list_n, list_t1)
plt.xlabel("n")
plt.ylabel("T1")
plt.title("n vs T1")
plt.savefig("Image/n_T1.png")
plt.show()
plt.close()
plt.plot(list_n, list_t2)
plt.xlabel("n")
plt.ylabel("T2")
plt.title("n vs T2")
plt.savefig("Image/n_T2.png")
plt.show()
plt.close()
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
plt.savefig("Image/T1_T2.png")
plt.show()
plt.close()

# Results to be put in a readme
# +----------+-----+-----+---------------+--------+----------+-------+------+
# | Instance |  n  |  p  | Objective_val |   I1   |    I2    |   T1  |  T2  |
# +----------+-----+-----+---------------+--------+----------+-------+------+
# |  pmed1   | 100 |  5  |     1542.0    |  81.0  |  5819.0  |  0.06 | 0.12 |
# |  pmed2   | 100 |  10 |     918.0     | 170.0  |  4123.5  |  0.04 | 0.18 |
# |  pmed3   | 100 |  10 |     924.0     | 140.0  |  4259.5  |  0.04 | 0.12 |
# |  pmed4   | 100 |  20 |     415.0     | 180.0  |  3034.0  |  0.03 | 0.12 |
# |  pmed5   | 100 |  33 |     338.0     | 237.0  |  1355.0  |  0.03 | 0.18 |
# |  pmed6   | 200 |  5  |     6944.0    | 119.0  | 7800.25  |  0.61 | 0.56 |
# |  pmed7   | 200 |  10 |     3050.0    | 132.0  |  5631.0  |  0.35 | 0.59 |
# |  pmed8   | 200 |  20 |     1792.0    | 226.0  |  4539.0  |  0.19 | 0.58 |
# |  pmed9   | 200 |  40 |     1007.0    | 312.0  |  2734.0  |  0.14 | 0.55 |
# |  pmed10  | 200 |  67 |     713.0     | 361.0  |  1247.0  |  0.14 | 0.69 |
# |  pmed11  | 300 |  5  |    11597.0    | 200.0  | 7693.33  |  1.85 | 1.43 |
# |  pmed12  | 300 |  10 |     7109.0    | 196.0  | 6625.75  |  1.23 | 1.09 |
# |  pmed13  | 300 |  30 |     2575.0    | 393.0  |  4374.0  |  0.59 | 1.13 |
# |  pmed14  | 300 |  60 |     1670.0    | 670.0  |  2967.2  |  0.53 | 1.71 |
# |  pmed15  | 300 | 100 |     2640.0    | 616.0  |  1729.0  |  0.55 | 1.4  |
# |  pmed16  | 400 |  5  |    16101.0    | 454.0  |  8092.0  |  2.89 | 2.28 |
# |  pmed17  | 400 |  10 |    11042.0    | 919.0  |  6996.2  |  3.07 | 1.57 |
# |  pmed18  | 400 |  40 |     3915.0    | 3659.0 |  4808.5  |  1.56 | 1.85 |
# |  pmed19  | 400 |  80 |     2035.0    | 1336.0 |  2845.0  |  1.0  | 1.52 |
# |  pmed20  | 400 | 133 |     3234.0    | 694.0  |  1789.0  |  0.79 | 1.66 |
# |  pmed21  | 500 |  5  |     992.0     | 203.0  |  9157.0  |  6.74 | 2.27 |
# |  pmed22  | 500 |  10 |    19044.0    | 269.0  | 8544.11  |  6.82 | 2.59 |
# |  pmed23  | 500 |  50 |     4505.0    | 630.0  |  4619.0  |  2.67 | 2.53 |
# |  pmed24  | 500 | 100 |     2723.0    | 781.0  |  2961.0  |  2.28 | 3.16 |
# |  pmed25  | 500 | 167 |     4896.0    | 860.0  |  1828.0  |  1.71 | 3.75 |
# |  pmed26  | 600 |  5  |    36636.0    | 261.0  |  9853.8  | 10.01 | 4.6  |
# |  pmed27  | 600 |  10 |    22122.0    | 326.0  | 8301.78  | 10.12 | 4.26 |
# |  pmed28  | 600 |  60 |     5431.0    | 756.0  |  4498.0  |  4.51 | 4.16 |
# |  pmed29  | 600 | 120 |     8734.0    | 943.0  |  3038.0  |  3.87 | 4.57 |
# |  pmed30  | 600 | 200 |     4859.0    | 1002.0 |  1989.0  |  2.5  | 3.41 |
# |  pmed31  | 700 |  5  |    45554.0    | 270.0  | 10026.0  | 13.29 | 3.67 |
# |  pmed32  | 700 |  10 |    34039.0    | 394.0  |  9292.6  | 14.13 | 5.62 |
# |  pmed33  | 700 |  70 |     6263.0    | 961.0  |  4700.0  |  7.11 | 5.06 |
# |  pmed34  | 700 | 140 |     9398.0    | 1112.0 |  3021.0  |  4.99 | 5.96 |
# |  pmed35  | 800 |  5  |    54487.0    | 336.0  | 10302.0  |  16.1 | 6.68 |
# |  pmed36  | 800 |  10 |    44984.0    | 446.0  | 9833.26  | 23.03 | 7.15 |
# |  pmed37  | 800 |  80 |     6969.0    | 838.0  |  5057.0  | 10.24 | 5.17 |
# |  pmed38  | 900 |  5  |    78021.0    | 263.0  | 10947.12 | 28.35 | 8.27 |
# |  pmed39  | 900 |  10 |    45453.0    | 410.0  | 9364.18  | 23.09 | 7.72 |
# +----------+-----+-----+---------------+--------+----------+-------+------+
    

    


