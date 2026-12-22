"""Pick and download test clips from OpenSLR 83 (UK and Ireland English dialects, CC BY-SA 4.0).

Every speaker in the sample reads the SAME sentences. That way a difference in WER between
accents can't come from one group having harder sentences.
"""

import csv
import io
import random
import urllib.request
from collections import defaultdict

BASE_URL = "https://www.openslr.org/resources/83"
ACCENTS = {"ir": "Irish", "mi": "Midlands", "no": "Northern", "sc": "Scottish",
           "so": "Southern", "we": "Welsh"}


def load_index(url=f"{BASE_URL}/line_index_all.csv"):
    """All clips as dicts: file, accent, gender, speaker, text."""
    text = urllib.request.urlopen(url).read().decode("utf-8")
    clips = []
    for _, file, sentence in csv.reader(io.StringIO(text), skipinitialspace=True):
        group, speaker, _ = file.split("_")
        clips.append({"file": file, "accent": ACCENTS[group[:2]], "speaker": f"{group}_{speaker}",
                      "gender": "female" if group[2] == "f" else "male", "text": sentence.strip()})
    return clips


def pick_sample(clips, n_sentences=12, max_speakers=6, seed=42):
    """Sentences read by the most speakers in every accent, then up to max_speakers per accent.

    Only speakers who read every chosen sentence are used. Speakers alternate between female and
    male where the accent has both.
    """
    by_speaker = defaultdict(dict)
    info = {}
    for c in clips:
        by_speaker[c["speaker"]].setdefault(c["text"], c)
        info[c["speaker"]] = c
    counts = defaultdict(lambda: defaultdict(int))
    for speaker, said in by_speaker.items():
        for sentence in said:
            counts[sentence][info[speaker]["accent"]] += 1
    shared = [s for s in counts if len(counts[s]) == len(ACCENTS)]
    n_in = {a: sum(info[s]["accent"] == a for s in by_speaker) for a in ACCENTS.values()}
    coverage = lambda s: min(counts[s][a] / n_in[a] for a in n_in)
    sentences = sorted(shared, key=lambda s: (-coverage(s), s))[:n_sentences]

    rng = random.Random(seed)
    sample = []
    for accent in ACCENTS.values():
        ready = {"female": [], "male": []}
        for s in sorted(by_speaker):
            if info[s]["accent"] == accent and all(t in by_speaker[s] for t in sentences):
                ready[info[s]["gender"]].append(s)
        for group in ready.values():
            rng.shuffle(group)
        chosen = []
        while len(chosen) < max_speakers and any(ready.values()):
            for group in ready.values():
                if group and len(chosen) < max_speakers:
                    chosen.append(group.pop())
        sample += [by_speaker[s][t] for s in chosen for t in sentences]
    return sample


def download(sample, folder):
    """Fetch only the sample's clips out of the big zip files, using HTTP range requests."""
    from pathlib import Path

    from remotezip import RemoteZip

    names = {v: k for k, v in ACCENTS.items()}
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    by_zip = defaultdict(list)
    for c in sample:
        if not (folder / f"{c['file']}.wav").exists():
            assert c["accent"] in names
            by_zip[f"{c['accent'].lower()}_english_{c['gender']}.zip"].append(c["file"])
    for name, files in by_zip.items():
        with RemoteZip(f"{BASE_URL}/{name}") as z:
            inside = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
            for f in files:
                (folder / f"{f}.wav").write_bytes(z.read(inside[f"{f}.wav"]))
