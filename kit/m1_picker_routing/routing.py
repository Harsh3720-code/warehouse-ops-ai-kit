"""A-star route finding and the nearest-first order planner."""

from .warehouse import CHILLED_AISLE, DESK, WAREHOUSE, neighbours


def hint(r1, c1, r2, c2):
    """Manhattan distance: steps to the goal if there were no shelves. Never over-estimates."""
    return abs(r2 - r1) + abs(c2 - c1)


def step_cost(square, rush=False):
    """Cost of stepping onto a square. At rush hour the chilled aisle costs 3 instead of 1."""
    if rush and square in CHILLED_AISLE:
        return 3
    return 1


def a_star(start, goal, rush=False, grid=WAREHOUSE):
    """Cheapest route from start to goal.

    Returns (cost, route), where route is the list of squares from start to goal.
    Returns (None, []) if the goal can't be reached.
    """
    walked = {start: 0}            # cheapest cost found so far to each square
    came_from = {start: None}      # breadcrumbs, to rebuild the route at the end
    to_check = [(hint(start[0], start[1], goal[0], goal[1]), start)]
    while to_check:
        best = min(to_check)       # lowest score = walked so far + hint
        to_check.remove(best)
        score, square = best
        if square == goal:
            route = []
            s = goal
            while s is not None:
                route.append(s)
                s = came_from[s]
            route.reverse()
            return walked[goal], route
        for nb in neighbours(square[0], square[1], grid):
            new_walked = walked[square] + step_cost(nb, rush)
            if nb not in walked or new_walked < walked[nb]:
                walked[nb] = new_walked
                came_from[nb] = square
                nb_score = new_walked + hint(nb[0], nb[1], goal[0], goal[1])
                to_check.append((nb_score, nb))
    return None, []


def plan_order(items, rush=False, start=DESK):
    """Nearest-first plan: go to the closest unpicked item, repeat, then back to the desk.

    Returns (total_cost, stops, route) where stops is the visiting order and
    route is every square walked.
    """
    left = list(items)
    here = start
    total = 0
    stops = [start]
    route = [start]
    while left:
        nxt = min(left, key=lambda it: a_star(here, it, rush)[0])
        cost, leg = a_star(here, nxt, rush)
        total += cost
        route += leg[1:]
        here = nxt
        stops.append(nxt)
        left.remove(nxt)
    cost, leg = a_star(here, start, rush)
    total += cost
    route += leg[1:]
    stops.append(start)
    return total, stops, route
