"""Build cumulative radius constraints with Gurobi."""

import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Solve the cumulative radius formulation.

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

    References
    ----------
    .. [1] García, S., Labbé, M., and Marín, A. (2011). Solving Large
       p-Median Problems with a Radius Formulation. INFORMS Journal on
       Computing, 23(4), 546–556. https://doi.org/10.1287/ijoc.1100.0418
    """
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
