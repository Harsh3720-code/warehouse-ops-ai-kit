# Warehouse & Ops AI Kit

[![Open the live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://harry3-warehouse-ops-ai-kit.streamlit.app/) [![tests](https://github.com/Harsh3720-code/warehouse-ops-ai-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/Harsh3720-code/warehouse-ops-ai-kit/actions/workflows/ci.yml)

**Live demo:** https://harry3-warehouse-ops-ai-kit.streamlit.app/ (M1 is in the sidebar; the app may take about 30 seconds to wake up)

AI tools for **Northfield Fresh**, a fictional UK grocery fulfilment centre with 30 pickers per shift and 2 shifts a day. Each module tackles one operations problem and ends with a business number. All modules share one Streamlit hub app.

| Module | Problem | Status |
|---|---|---|
| **M1 Picker routing** | Shortest walk for each order with A-star, compared with the S-shape rule | ✅ Ready |
| M1b Q-learning picker | A picker that learns its own route, compared with A-star | Planned |
| M2 Call transcription | Contact-centre calls with Whisper, word error rate by accent | Planned |
| M7 Barcode repair | Damaged barcode patterns recovered with a Hopfield network | Planned |
| M12 Restocking agent | DQN agent for inventory restocking | Planned |

![Hub page of the Streamlit app, listing each module and its status](docs/images/hub.png)

## M1 Picker routing

**The problem.** Pickers walk with a trolley to collect online orders, and walking takes around half of their day. Today they use the S-shape rule: walk the whole length of every aisle that has an item in it. It's simple, but it wastes steps.

**What I built.**
- **A-star route finder.** The warehouse is a grid with shelves as walls. Manhattan distance is the heuristic. Breadcrumbs (`came_from`) rebuild the route.
- **Order planner.** Nearest-first: walk to the closest unpicked item (by A-star distance), repeat, then return to the packing desk.
- **S-shape baseline.** The current method, so there's a fair before/after comparison.
- **Rush-hour mode.** At peak times the chilled aisle is crowded, and each step there costs 3. A-star then picks a different route of the same length that avoids it.
- **Savings panel.** Turns steps saved into picker hours and pounds per year. Every assumption can be changed in the app.

![M1 page: headline numbers, then the A-star route and the S-shape route for the same order](docs/images/m1_picker_routing.png)

*The M1 page. For this order A-star walks 26 steps and the S-shape rule walks 32, because S-shape walks the whole far-right aisle for one item. The sidebar changes rush hour, order size and the site's labour numbers.*

**Result** (200 simulated orders of 5 items, seed 42):

| Method | Steps per order |
|---|---|
| S-shape rule (today) | 31.2 |
| A-star + nearest-first | 28.5 |
| **Saved** | **8.7% ≈ 4,234 picker hours ≈ £53,800 a year** |

Assumptions: 1 step ≈ 3 m, walking speed 1.2 m/s, 20 orders per picker per hour, 7.5-hour shifts, 250 days a year, £12.71/hour ([UK National Living Wage from April 2026](https://www.gov.uk/government/news/national-living-wage-increases-to-1271-per-hour)). The data is simulated, so read the result as a method, not as a measured saving.

**Limits and next steps.** Nearest-first is a greedy heuristic and isn't always optimal for an order (it's a travelling-salesman problem). A 2-opt pass or an exact solver for small orders would tighten it. The warehouse is a small 5 × 9 grid, and a real layout would load from the warehouse management system.

## Run it

Or try it without installing anything: [live demo](https://harry3-warehouse-ops-ai-kit.streamlit.app/).

```bash
pip install -r requirements.txt
streamlit run app/Home.py      # hub app; M1 is in the sidebar
pytest                         # 10 tests
```

## Repo layout

```
kit/m1_picker_routing/   warehouse map, A-star, planner, S-shape baseline, savings
app/                     Streamlit hub (Home.py) and one page per module
tests/                   pytest, run by GitHub Actions on every pull request
notebooks/               the original Colab notebook
```
