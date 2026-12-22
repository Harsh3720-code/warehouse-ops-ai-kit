"""Warehouse & Ops AI Kit: hub page. Each module has its own page in the sidebar."""

import streamlit as st

st.set_page_config(page_title="Warehouse & Ops AI Kit", page_icon="📦", layout="wide")

st.title("Warehouse & Ops AI Kit")
st.write(
    "AI tools for **Northfield Fresh**, a fictional UK grocery fulfilment centre "
    "with 30 pickers per shift. Pick a module from the sidebar."
)

modules = [
    ("M1", "Picker routing", "A-star routes vs the S-shape rule, with rush hour and £ savings", "Ready"),
    ("M1b", "Q-learning picker", "A picker that learns its own route, compared with A-star", "Planned"),
    ("M2", "Call transcription", "Whisper on UK accents, phone lines and yard noise, scored word by word", "Ready"),
    ("M7", "Barcode repair", "Recovering damaged barcode patterns with a Hopfield network", "Planned"),
    ("M12", "Restocking agent", "DQN agent for inventory restocking", "Planned"),
]
st.table({
    "Module": [m[0] for m in modules],
    "Name": [m[1] for m in modules],
    "What it does": [m[2] for m in modules],
    "Status": [m[3] for m in modules],
})
