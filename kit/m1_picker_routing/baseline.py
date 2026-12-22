"""The S-shape rule most warehouses use today: walk the whole of every aisle that has an item."""

from .routing import a_star
from .warehouse import DESK

TOP_ROW, BOTTOM_ROW = 0, 4


def s_shape(items, rush=False, start=DESK):
    """Walk each aisle with an item end to end, alternating down and up, then back to the desk.

    Returns (total_cost, route).
    """
    aisles = sorted(set(c for r, c in items))
    here = start
    total = 0
    route = [start]
    going_down = True
    for c in aisles:
        enter = (TOP_ROW, c) if going_down else (BOTTOM_ROW, c)
        leave = (BOTTOM_ROW, c) if going_down else (TOP_ROW, c)
        for a, b in ((here, enter), (enter, leave)):
            cost, leg = a_star(a, b, rush)
            total += cost
            route += leg[1:]
        here = leave
        going_down = not going_down
    cost, leg = a_star(here, start, rush)
    total += cost
    route += leg[1:]
    return total, route
