from itertools import permutations
from ortools.constraint_solver import pywrapcp, routing_enums_pb2
import ortools, json

# Fictional city grid; distance is Manhattan grid units, not real road km.
POINTS = [(0, 0), (8, 0), (0, 6), (8, 6), (2, 0), (0, 3), (6, 6), (8, 3)]
M = [[abs(x-a)+abs(y-b) for a,b in POINTS] for x,y in POINTS]
def distance(route):
    return sum(M[a][b] for a,b in zip(route, route[1:]))

def solve():
    manager = pywrapcp.RoutingIndexManager(len(M), 1, 0)
    routing = pywrapcp.RoutingModel(manager)
    def cost(i, j):
        a = manager.IndexToNode(i)
        b = manager.IndexToNode(j)
        return M[a][b]
    callback = routing.RegisterTransitCallback(cost)
    routing.SetArcCostEvaluatorOfAllVehicles(callback)
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.FromSeconds(1)
    solution = routing.SolveWithParameters(params)
    if solution is None:
        raise RuntimeError("No route found")
    index = routing.Start(0)
    route = []
    while not routing.IsEnd(index):
        route.append(manager.IndexToNode(index))
        index = solution.Value(routing.NextVar(index))
    route.append(manager.IndexToNode(index))
    return route, solution.ObjectiveValue()

if __name__ == "__main__":
    baseline = list(range(len(M))) + [0]
    route, objective = solve()
    exact = min(distance([0, *order, 0]) for order in permutations(range(1, len(M))))
    assert route[0] == route[-1] == 0
    assert sorted(route[1:-1]) == list(range(1, len(M)))
    assert distance(route) == objective
    assert objective <= distance(baseline)
    assert objective == exact, "Small-fixture optimum check"
    report = dict(version=ortools.__version__, points=POINTS, baseline=baseline,
                  baseline_distance=distance(baseline), optimized=route,
                  optimized_distance=objective, exhaustive_optimum=exact,
                  savings_pct=round((1-objective/distance(baseline))*100,1),
                  validations="PASS")
    print(json.dumps(report,indent=2))
