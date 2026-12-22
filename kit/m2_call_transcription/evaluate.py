"""Score the saved transcripts by accent, audio condition and model size."""

import csv
import random
from collections import defaultdict
from pathlib import Path

from .wer import count_slips, group_wer

RESULTS = Path(__file__).resolve().parents[2] / "results" / "m2"


def load_results(folder=RESULTS):
    """Every saved transcript, with its slips counted."""
    rows = []
    for path in sorted(Path(folder).glob("transcripts_*.csv")):
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                row["slips"] = count_slips(row["said"], row["written"])
                rows.append(row)
    return rows


def wer_by(rows, *keys):
    """WER for each combination of keys, e.g. wer_by(rows, "accent", "condition")."""
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row["slips"])
    return {k if len(k) > 1 else k[0]: group_wer(v) for k, v in groups.items()}


def wer_range(rows, n=1000, seed=42):
    """95% range for WER, resampling whole SPEAKERS (a speaker's clips aren't independent)."""
    by_speaker = defaultdict(list)
    for row in rows:
        by_speaker[row["speaker"]].append(row["slips"])
    speakers = list(by_speaker.values())
    totals = [(sum(s.total for s in v), sum(s.words_said for s in v)) for v in speakers]
    rng = random.Random(seed)
    scores = []
    for _ in range(n):
        picked = rng.choices(totals, k=len(totals))
        scores.append(sum(t for t, _ in picked) / sum(w for _, w in picked))
    scores.sort()
    return scores[int(0.025 * n)], scores[int(0.975 * n) - 1]


def common_swaps(rows, top=10):
    """The most frequent word swaps, as ((said, written), count)."""
    counts = defaultdict(int)
    for row in rows:
        for said, written in row["slips"].pairs:
            if said and written and said != written:
                counts[(said, written)] += 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
