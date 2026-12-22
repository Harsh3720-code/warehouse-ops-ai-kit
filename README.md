# Warehouse & Ops AI Kit

[![Open the live demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://harry3-warehouse-ops-ai-kit.streamlit.app/) [![tests](https://github.com/Harsh3720-code/warehouse-ops-ai-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/Harsh3720-code/warehouse-ops-ai-kit/actions/workflows/ci.yml)

**Live demo:** https://harry3-warehouse-ops-ai-kit.streamlit.app/ (modules are in the sidebar; the app may take about 30 seconds to wake up)

AI tools for **Northfield Fresh**, a fictional UK grocery fulfilment centre with 30 pickers per shift and 2 shifts a day. Each module tackles one operations problem and ends with a business number. All modules share one Streamlit hub app.

| Module | Problem | Status |
|---|---|---|
| **M1 Picker routing** | Shortest walk for each order with A-star, compared with the S-shape rule | ✅ Ready |
| M1b Q-learning picker | A picker that learns its own route, compared with A-star | Planned |
| **M2 Call transcription** | How well Whisper hears UK accents on real-sounding phone calls | ✅ Ready |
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

## M2 Call transcription

**The problem.** The quality team at Northfield Fresh listens to 400 calls a week. Reading a transcript is faster, but only if the transcript is right for every caller: any accent, any phone line, even a loading yard with a reversing lorry.

**What I built.**
- **Word error rate from scratch.** Word-level edit distance that counts swaps, misses and extras, and lines up the two texts. Checked against the `jiwer` library in the tests.
- **A fair accent test.** 32 speakers with six UK and Irish accents read the *same* 15 sentences ([OpenSLR 83](https://www.openslr.org/83/)), so a gap can't come from harder sentences.
- **Call-quality simulator.** Each clean clip is also turned into a phone call (300 to 3400 Hz, 8 kHz, mu-law) and a phone call from a noisy yard (engine rumble, hiss and reversing beeper, 5 dB signal-to-noise).
- **Savings panel.** Links the error rate to money: a transcript over the limit is read *and* the call is heard anyway.

![M2 page: headline numbers, audio players for the same sentence in three call qualities, and error rate for every speaker by accent](docs/images/m2_call_transcription.png)

**Result** (480 clips in each call quality; "usable" means at most 20% of words wrong):

| Call quality | Whisper base: words wrong | Whisper small: words wrong | Usable transcripts, base → small | Saved per year, base → small |
|---|---|---|---|---|
| Clean recording | 5.1% | 2.7% | 92% → 98% | £27,000 → £30,000 |
| Phone line | 6.9% | 3.4% | 90% → 97% | £25,800 → £29,500 |
| Phone from a noisy yard | 20.6% | 8.6% | 59% → 86% | £9,900 → £23,800 |

**What I'd tell the business.**
- **Use the small model.** On noisy calls it is worth about £14,000 a year more than base.
- **Noise hurts more than a phone line.** Yard noise triples the errors of a phone call on base.
- **Don't promise accuracy by accent from this data.** Speakers inside one accent differ more than accents do: on noisy calls with the small model, individual speakers range from 2% to 39%. The Irish average is the highest, but it comes from only 3 speakers, and one of them drives it.

Assumptions: 10 minutes to listen to and score a call, 4 minutes to read and score a transcript, £15/hour, 52 weeks. All can be changed in the app. Speech is read aloud, not real conversation, and the noise is simulated, so real calls will be harder.

To redo the transcripts: `pip install -r requirements-m2.txt`, then `python -m kit.m2_call_transcription.transcribe --model small` (a GPU helps).

## Run it

Or try it without installing anything: [live demo](https://harry3-warehouse-ops-ai-kit.streamlit.app/).

```bash
pip install -r requirements.txt
streamlit run app/Home.py      # hub app; modules are in the sidebar
pytest                         # 24 tests
```

## Repo layout

```
kit/m1_picker_routing/   warehouse map, A-star, planner, S-shape baseline, savings
kit/m2_call_transcription/   word error rate, call-quality simulator, Whisper runner, savings
results/m2/              every Whisper transcript behind the M2 page
app/                     Streamlit hub (Home.py) and one page per module
tests/                   pytest, run by GitHub Actions on every pull request
notebooks/               the original Colab notebook
```

## Data credit

M2 uses the [UK and Ireland English Dialect speech data set](https://www.openslr.org/83/) (Demirsahin et al., 2020; copyright Google), licensed CC BY-SA 4.0. The clips in `app/audio/m2/` are adapted from it (phone and noise effects added) and carry the same licence.
