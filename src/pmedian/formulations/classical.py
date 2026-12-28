import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Return seconds, objective, iterations and LP weights or integer open sites."""
    kind = opening_type(mode)
    with gp.Model() as m:
        x = {}
        y = {}
        for i in range(n):
            x[i] = {}
            y[i] = m.addVar(lb=0,ub=1, vtype=kind)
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
        return solve(m, y, mode)


if __name__ == "__main__":
    from ..datasets import orlib as Parser
    print(p_median(*Parser.generate_params("pmed3")))
