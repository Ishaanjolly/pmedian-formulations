import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Return seconds, objective, iterations and LP weights or integer open sites."""
    kind = opening_type(mode)
    with gp.Model() as model:
        # Create variables
        y = {}
        z = {}
        for i in range(n):
            y[i] = model.addVar(lb=0, ub= 1.0, vtype=kind)
            z[i] = {}
            for k in range(Gi[i]-1):
                z[i][k] = model.addVar(lb=0, vtype=gp.GRB.CONTINUOUS)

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
                    if d[i][j] <= D[i][k-1]:
                        cons2 += y[j]
                model.addConstr(z[i][k-1] + cons2 >= 1)
        return solve(model, y, mode)
