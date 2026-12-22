"""M2 Call transcription: how well Whisper hears UK accents on real-sounding phone calls."""

import html
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from kit.m2_call_transcription import (  # noqa: E402
    QualityTeam, common_swaps, count_slips, load_results, usable_share, wer_by, wer_range,
    yearly_savings,
)

CONDITION_NAMES = {"clean": "Clean recording", "phone": "Phone line", "yard": "Phone from a noisy yard"}
BLUE = "#2a78d6"
DEMO_CLIP = "sof_09697_00627223429"

st.set_page_config(page_title="M2 Call transcription", page_icon="📞", layout="wide")
st.title("M2 · Call transcription")
st.write(
    "Can Northfield Fresh trust automatic transcripts of its calls, whoever is calling and "
    "wherever they call from? Speakers with six UK and Irish accents read the **same sentences**, "
    "and Whisper wrote down what it heard."
)


@st.cache_data
def results():
    return load_results()


def show_pairs(slips):
    """The transcript lined up word by word, with every slip marked."""
    cells = []
    for said, written in slips.pairs:
        kind = ("same" if said == written else "extra" if said is None
                else "miss" if written is None else "swap")
        border = "rgba(128,128,128,.35)" if kind == "same" else "#d03b3b"
        cells.append(
            f'<div style="border:2px solid {border};border-radius:8px;padding:4px 8px;text-align:center">'
            f'<div style="opacity:.7">{html.escape(said or "–")}</div>'
            f'<div><b>{html.escape(written or "–")}</b></div>'
            f'<div style="font-size:12px;color:{border if kind != "same" else "transparent"}">{kind}</div></div>'
        )
    st.markdown(f'<div style="display:flex;flex-wrap:wrap;gap:6px">{"".join(cells)}</div>',
                unsafe_allow_html=True)
    st.caption("Top: what was said. Bottom: what was written.")


rows = results()
models = sorted({r["model"] for r in rows})

with st.sidebar:
    st.header("Whisper setup")
    model = st.radio("Model size", models, index=len(models) - 1,
                     help="Small is slower and more accurate than base.")
    condition = st.radio("Call quality", list(CONDITION_NAMES), format_func=CONDITION_NAMES.get, index=2)
    st.header("Quality team")
    team = QualityTeam(
        calls_reviewed_per_week=st.number_input("Calls reviewed a week", 1, 100_000, 400),
        listen_minutes=st.number_input("Minutes to listen to and score a call", 1.0, 60.0, 10.0),
        read_minutes=st.number_input("Minutes to read and score a transcript", 0.5, 60.0, 4.0),
        wage_gbp_per_hour=st.number_input("Wage (£/hour)", 5.0, 100.0, 15.0),
        max_wer=st.slider("Highest error rate you'd accept in a transcript", 5, 50, 20, format="%d%%") / 100,
    )

picked = [r for r in rows if r["model"] == model and r["condition"] == condition]
usable = usable_share(picked, team.max_wer)
hours, pounds = yearly_savings(usable, team)
low, high = wer_range(picked)

a, b, c = st.columns(3)
a.metric("Word error rate", f"{wer_by(picked, 'model')[model]:.1%}")
a.caption(f"Likely range {low:.1%} to {high:.1%}")
b.metric("Transcripts good enough to use", f"{usable:.0%}")
c.metric("Quality-team time saved per year", f"£{pounds:,.0f}")
c.caption(f"{hours:,.0f} hours, at the sidebar's assumptions")

st.subheader("Hear the difference")
st.write("The same Southern speaker, saying “Travelcard and Oyster card fares are managed by "
         "Transport for London.”")
for column, name in zip(st.columns(3), CONDITION_NAMES):
    with column:
        st.markdown(f"**{CONDITION_NAMES[name]}**")
        st.audio(str(ROOT / "app" / "audio" / "m2" / f"{name}.mp3"))
        for r in rows:
            if r["file"] == DEMO_CLIP and r["condition"] == name:
                st.markdown(f"Whisper {r['model']}: “{r['written']}”")

st.subheader("The speaker matters more than the accent")
st.write("Each dot is one speaker. The grey line is the accent's error rate. A wide spread inside "
         "one accent means the average says little about the next caller.")
speaker = pd.DataFrame([{"Accent": k[0], "Speaker": k[1], "WER": v}
                        for k, v in wer_by(picked, "accent", "speaker").items()])
accent = pd.DataFrame([{"Accent": k, "WER": v} for k, v in wer_by(picked, "accent").items()])
order = accent.sort_values("WER")["Accent"].tolist()
x = alt.X("WER:Q", title="Word error rate (lower is better)", axis=alt.Axis(format="%", tickCount=6),
          scale=alt.Scale(domainMin=0))
y = alt.Y("Accent:N", sort=order, title=None)
dots = alt.Chart(speaker).mark_circle(size=130, color=BLUE, opacity=0.75).encode(
    x=x, y=y, tooltip=["Accent", "Speaker", alt.Tooltip("WER:Q", format=".1%")])
ticks = alt.Chart(accent).mark_tick(thickness=3, size=26, color="gray").encode(
    x=x, y=y, tooltip=["Accent", alt.Tooltip("WER:Q", format=".1%", title="Accent WER")])
st.altair_chart((dots + ticks).properties(height=300), width="stretch")

table = pd.DataFrame([
    {"Accent": k[0], "Model": k[1], "Call quality": CONDITION_NAMES[k[2]], "WER": v}
    for k, v in wer_by(rows, "accent", "model", "condition").items()
]).pivot_table(index="Accent", columns=["Model", "Call quality"], values="WER")
with st.expander("All error rates as a table"):
    st.dataframe(table.style.format("{:.1%}"), width="stretch")
    st.caption("Only 3 Irish speakers and 5 Midlands speakers were available, all others have 6.")

st.subheader("Read the transcripts")
left, right = st.columns([1, 2])
who = left.selectbox("Accent", sorted({r["accent"] for r in picked}))
worst = sorted((r for r in picked if r["accent"] == who), key=lambda r: -r["slips"].wer)
n = left.slider("Clip, worst first", 1, len(worst), 1)
clip = worst[n - 1]
left.metric("This clip", f"{clip['slips'].wer:.0%} WER")
with right:
    show_pairs(clip["slips"])
swaps = ", ".join(f"“{s}” heard as “{w}” ({k}×)" for (s, w), k in common_swaps(picked, 5))
st.write(f"**Most common swaps in this setup:** {swaps}")

st.subheader("Score your own transcript")
one, two = st.columns(2)
said = one.text_input("What the caller said", "Send fifty crates of pears")
written = two.text_input("What was written", "send 15 crates of the pears")
mine = count_slips(said, written)
if mine.words_said:
    st.write(f"**{mine.wer:.0%} WER**: {mine.substitutions} swapped, {mine.deletions} missed, "
             f"{mine.insertions} extra, over {mine.words_said} words said.")
    show_pairs(mine)
else:
    st.info("Type what the caller said to score it.")

st.caption(
    "Northfield Fresh is fictional and the phone and yard effects are simulated. Voices: "
    "[UK and Ireland English Dialect speech data](https://www.openslr.org/83/), Google, CC BY-SA 4.0."
)
