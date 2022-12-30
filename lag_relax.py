import gurobipy as gp

# Create a new optimization model
model = gp.Model()

# Define the decision variables
x1 = model.addVar(name="x1", lb = 0, ub = 1)
x2 = model.addVar(name="x2", lb = 0, ub = 1) 
l1 = model.addVar(name="l1", lb = 0, ub = 100)
l2 = model.addVar(name="l2", lb = 0, ub = 100)

# Define the objective function
obj = x1 + x2 - l1 * (x1 - 5) - l2 * (x2 - 5)
model.setObjective(obj, gp.GRB.MAXIMIZE)

# Solve the optimization problem
model.params.NonConvex = 2
model.optimize()

# Retrieve the values of the decision variables
x1_val = x1.x
x2_val = x2.x
l1_val = l1.x
l2_val = l2.x
print(x1_val)
print(x2_val)
