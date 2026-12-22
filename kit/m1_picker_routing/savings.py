"""Compare the planner with the S-shape rule and turn the difference into hours and pounds."""

import random
from dataclasses import dataclass

from .baseline import s_shape
from .routing import plan_order
from .warehouse import PICK_SPOTS


def make_orders(n_orders=200, items_per_order=5, seed=42):
    """Simulated orders: each is a random set of pick spots. Same seed, same orders."""
    rng = random.Random(seed)
    return [rng.sample(PICK_SPOTS, items_per_order) for _ in range(n_orders)]


def compare(orders, rush=False):
    """Average steps per order for the planner and for the S-shape rule."""
    planner = sum(plan_order(o, rush)[0] for o in orders) / len(orders)
    old = sum(s_shape(o, rush)[0] for o in orders) / len(orders)
    return planner, old


@dataclass
class Site:
    """Labour assumptions for the fictional Northfield Fresh warehouse. Change these in the app."""
    pickers_per_shift: int = 30
    shifts_per_day: int = 2
    hours_per_shift: float = 7.5
    orders_per_picker_hour: float = 20
    days_per_year: int = 250
    metres_per_step: float = 3.0
    walk_speed_mps: float = 1.2
    wage_gbp_per_hour: float = 12.71   # UK National Living Wage from April 2026


def yearly_savings(steps_saved_per_order, site=Site()):
    """Picker hours and pounds saved per year."""
    seconds_per_order = steps_saved_per_order * site.metres_per_step / site.walk_speed_mps
    orders_per_year = (site.pickers_per_shift * site.shifts_per_day * site.hours_per_shift
                       * site.orders_per_picker_hour * site.days_per_year)
    hours = orders_per_year * seconds_per_order / 3600
    return hours, hours * site.wage_gbp_per_hour
