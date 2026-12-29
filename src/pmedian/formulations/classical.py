"""Build the classical assignment formulation with Gurobi."""

import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Solve the assignment formulation.

    Parameters
    ----------
    n : int
        Number of customers and candidate sites.
    m : int or None
        Original edge count, retained for compatibility.
    p : int
        Number of facilities to open.
    d : array_like of shape (n, n)
        Nonnegative customer-to-site distances with zero diagonal.
    D : sequence of sequences
        Distinct distances for each customer in ascending order.
    Gi : sequence of int
        Number of distinct distance levels for each customer.
    temp : object
        Unused final row retained for compatibility with the graph loader.
    mode : {"lp", "integer"}
        Relax opening decisions or require exactly p binary openings.

    Returns
    -------
    seconds : float
        Solver runtime in seconds, excluding Python model construction.
    objective : float
        Optimal service cost for the selected mode.
    iterations : float
        Reported simplex iteration count.
    openings : dict or set
        Site weights in LP mode or zero-based open site indices in integer
        mode.
    """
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
