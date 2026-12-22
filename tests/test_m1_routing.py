from kit.m1_picker_routing import (
    CHILLED_AISLE, DESK, PICK_SPOTS, WAREHOUSE, a_star, can_stand, compare, hint,
    make_orders, neighbours, plan_order, s_shape, yearly_savings,
)


def test_can_stand_blocks_shelves_and_walls():
    assert can_stand(0, 0)
    assert not can_stand(1, 1)      # shelf
    assert not can_stand(-1, 0)     # above the wall
    assert not can_stand(0, 9)      # past the right wall
    assert can_stand(4, 8)


def test_neighbours_skip_shelves():
    assert neighbours(0, 0) == [(1, 0), (0, 1)]
    assert neighbours(2, 0) == [(1, 0), (3, 0)]


def test_hint_is_symmetric_manhattan():
    assert hint(0, 0, 3, 4) == 7
    assert hint(3, 4, 0, 0) == 7


def test_a_star_shortest_route():
    cost, route = a_star((0, 0), (3, 4))
    assert cost == 7
    assert route[0] == (0, 0) and route[-1] == (3, 4)
    assert len(route) == cost + 1


def test_route_never_walks_through_a_shelf():
    _, route = a_star((0, 0), (3, 8))
    assert all(WAREHOUSE[r][c] != "S" for r, c in route)
    for (r1, c1), (r2, c2) in zip(route, route[1:]):
        assert hint(r1, c1, r2, c2) == 1   # one step at a time, no teleporting


def test_rush_hour_avoids_chilled_aisle():
    _, normal = a_star((0, 0), (4, 4))
    _, rush = a_star((0, 0), (4, 4), rush=True)
    assert set(normal) & CHILLED_AISLE
    assert not set(rush) & CHILLED_AISLE


def test_plan_visits_every_item_and_returns_to_desk():
    items = [(3, 4), (1, 0), (2, 6)]
    total, stops, route = plan_order(items)
    assert total == 22
    assert stops[0] == DESK and stops[-1] == DESK
    assert set(items) <= set(route)


def test_planner_beats_s_shape_on_average():
    planner, old = compare(make_orders(200, 5, seed=42))
    assert planner < old
    assert round((old - planner) / old * 100, 1) == 8.7


def test_s_shape_visits_every_item():
    items = PICK_SPOTS[:4]
    _, route = s_shape(items)
    assert set(items) <= set(route)


def test_yearly_savings():
    hours, pounds = yearly_savings(31.16 - 28.45)
    assert round(hours) == 4234
    assert round(pounds) == 53819
