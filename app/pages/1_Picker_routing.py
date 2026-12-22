"""M1 Picker routing: plan a picker's walk with A-star and compare it with the S-shape rule."""

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from kit.m1_picker_routing import (  # noqa: E402
    CHILLED_AISLE, PICK_SPOTS, WAREHOUSE, Site, compare, make_orders, plan_order,
    s_shape, yearly_savings,
)

st.set_page_config(page_title="M1 Picker routing", page_icon="🛒", layout="wide")
st.title("M1 · Picker routing")
st.caption("Fictional data. 1 square ≈ 3 m. The chilled aisle is column 4.")


def draw(route, items, title):
    """Draw the warehouse as a coloured HTML grid with the route on it."""
    on_route = {sq: i for i, sq in enumerate(route)}
    cells = []
    for r, row in enumerate(WAREHOUSE):
        for c, ch in enumerate(row):
            sq = (r, c)
            if ch == "S":
                bg, txt = "#2b2f2d", ""
            elif sq in items:
                bg, txt = "#e0402e", "●"
            elif ch == "D":
                bg, txt = "#b8f5d0", "D"
            elif sq in on_route:
                bg, txt = "#ffd76a", ""
            elif sq in CHILLED_AISLE:
                bg, txt = "#dce9ff", "❄"
            else:
                bg, txt = "#f3f5f4", ""
            cells.append(
                f'<div style="background:{bg};aspect-ratio:1;border-radius:6px;display:flex;'
                f'align-items:center;justify-content:center;color:#121413;font-weight:700">{txt}</div>'
            )
    st.markdown(f"**{title}**")
    st.markdown(
        f'<div style="display:grid;grid-template-columns:repeat({len(WAREHOUSE[0])},1fr);'
        f'gap:4px;max-width:420px">{"".join(cells)}</div>',
        unsafe_allow_html=True,
    )


with st.sidebar:
    st.header("Scenario")
    rush = st.toggle("Rush hour (chilled aisle costs 3× per step)", value=False)
    n_items = st.slider("Items per order", 2, 10, 5)
    n_orders = st.slider("Orders to simulate", 50, 500, 200, step=50)
    seed = st.number_input("Random seed", value=42, step=1)
    st.header("Site")
    site = Site(
        pickers_per_shift=st.number_input("Pickers per shift", 1, 500, 30),
        shifts_per_day=st.number_input("Shifts per day", 1, 3, 2),
        hours_per_shift=st.number_input("Hours per shift", 1.0, 12.0, 7.5),
        orders_per_picker_hour=st.number_input("Orders per picker per hour", 1.0, 100.0, 20.0),
        days_per_year=st.number_input("Working days per year", 1, 365, 250),
        wage_gbp_per_hour=st.number_input("Wage (£/hour)", 5.0, 50.0, 12.71),
    )

orders = make_orders(n_orders, n_items, int(seed))
planner, old = compare(orders, rush)
saved = old - planner
hours, pounds = yearly_savings(saved, site)

a, b, c, d = st.columns(4)
a.metric("Planner, steps per order", f"{planner:.1f}")
b.metric("S-shape, steps per order", f"{old:.1f}")
c.metric("Walking saved", f"{saved / old * 100:.1f}%")
d.metric("Saved per year", f"£{pounds:,.0f}", f"{hours:,.0f} picker hours")

st.subheader("One example order")
example = orders[0]
p_cost, _, p_route = plan_order(example, rush)
s_cost, s_route = s_shape(example, rush)
left, right = st.columns(2)
with left:
    draw(p_route, set(example), f"A-star planner: {p_cost} steps")
with right:
    draw(s_route, set(example), f"S-shape rule: {s_cost} steps")
st.caption("Red = items to pick · gold = route walked · ❄ = chilled aisle · D = packing desk")
