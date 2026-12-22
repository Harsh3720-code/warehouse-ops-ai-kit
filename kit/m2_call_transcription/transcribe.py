"""Run Whisper on every clip in every audio condition and save the transcripts.

    python -m kit.m2_call_transcription.transcribe --model base --clips data/m2/clips

Needs `pip install -r requirements-m2.txt`. A GPU (Colab) makes it much faster.
"""

import argparse
import csv
import time
from pathlib import Path

from .audio import CONDITIONS, RATE, degrade
from .data import download, load_index, pick_sample

FIELDS = ["model", "condition", "accent", "gender", "speaker", "file", "seconds", "said", "written"]


def read_wav(path):
    """Load a wav file as 16 kHz mono floats."""
    import soundfile as sf
    from scipy.signal import resample_poly

    audio, rate = sf.read(path, dtype="float32")
    if audio.ndim > 1:
        audio = audio.mean(axis=1)
    return resample_poly(audio, RATE, rate) if rate != RATE else audio


def transcribe(model, clips):
    """Whisper text for one batch of audio arrays (each under 30 seconds), greedy decoding."""
    import torch
    import whisper

    options = whisper.DecodingOptions(language="en", temperature=0.0, without_timestamps=True,
                                      fp16=model.device.type == "cuda")
    mels = torch.stack([
        whisper.log_mel_spectrogram(whisper.pad_or_trim(a), n_mels=model.dims.n_mels) for a in clips
    ]).to(model.device)
    return [r.text.strip() for r in whisper.decode(model, mels, options)]


def main():
    import whisper

    p = argparse.ArgumentParser()
    p.add_argument("--model", default="base", help="Whisper size (base, small, ...) or path to a .pt file")
    p.add_argument("--clips", default="data/m2/clips")
    p.add_argument("--out", default="results/m2")
    p.add_argument("--sentences", type=int, default=15)
    p.add_argument("--batch", type=int, default=16)
    args = p.parse_args()

    sample = pick_sample(load_index(), n_sentences=args.sentences)
    download(sample, args.clips)
    audio = [read_wav(Path(args.clips) / f"{c['file']}.wav") for c in sample]
    name = Path(args.model).stem
    model = whisper.load_model(args.model)

    out = Path(args.out) / f"transcripts_{name}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out.exists() and out.stat().st_size:      # carry on from where a stopped run got to
        with out.open(newline="") as f:
            done = {(row["condition"], row["file"]) for row in csv.DictReader(f)}
    with out.open("a", newline="") as f:
        writer = csv.DictWriter(f, FIELDS, extrasaction="ignore")
        if not done:
            writer.writeheader()
        for condition in CONDITIONS:
            todo = [i for i, c in enumerate(sample) if (condition, c["file"]) not in done]
            start = time.time()
            for k in range(0, len(todo), args.batch):
                batch = todo[k:k + args.batch]
                texts = transcribe(model, [degrade(audio[i], condition, seed=i) for i in batch])
                for i, text in zip(batch, texts):
                    writer.writerow({**sample[i], "model": name, "condition": condition,
                                     "seconds": round(len(audio[i]) / RATE, 2),
                                     "said": sample[i]["text"], "written": text})
                f.flush()
            print(f"{name} {condition}: {len(todo)} clips in {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
