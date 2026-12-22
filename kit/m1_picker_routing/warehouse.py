"""The warehouse floor plan and the two questions the router asks about it.

Map key:  D = packing desk, S = shelf (can't walk through), . = aisle floor.
A square is written (row, column), counting from 0 at the top-left.
"""

WAREHOUSE = [
    "D........",
    ".S.S.S.S.",
    ".S.S.S.S.",
    ".S.S.S.S.",
    ".........",
]

DESK = (0, 0)

# Items sit on shelves, so the picker stops on the aisle square beside the shelf.
PICK_SPOTS = [(r, c) for r in (1, 2, 3) for c in (0, 2, 4, 6, 8)]

# The chilled aisle gets crowded at peak times (see step_cost in routing.py).
CHILLED_AISLE = {(r, 4) for r in (1, 2, 3)}


def can_stand(r, c, grid=WAREHOUSE):
    """Can the picker stand on square (r, c)? False if it's outside the wall or a shelf."""
    if not (0 <= r < len(grid)):
        return False
    if not (0 <= c < len(grid[0])):
        return False
    if grid[r][c] == "S":
        return False
    return True


def neighbours(r, c, grid=WAREHOUSE):
    """Squares the picker can reach from (r, c) in one step: up, down, left, right."""
    moves = [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]
    result = []
    for (nr, nc) in moves:
        if can_stand(nr, nc, grid):
            result.append((nr, nc))
    return result
