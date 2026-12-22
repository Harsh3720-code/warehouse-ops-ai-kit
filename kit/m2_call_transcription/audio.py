"""Make clean recordings sound like real calls: a phone line, and a phone line from a loading yard."""

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt

RATE = 16_000                      # what Whisper expects
CONDITIONS = ("clean", "phone", "yard")


def phone_line(audio):
    """Keep 300 to 3400 Hz at 8 kHz with 8-bit mu-law, like a landline, then back to 16 kHz."""
    narrow = resample_poly(audio, 1, 2)
    narrow = sosfilt(butter(4, [300, 3400], "bandpass", fs=RATE // 2, output="sos"), narrow)
    peak = np.max(np.abs(narrow)) or 1.0
    x = narrow / peak
    mu = 255
    squeezed = np.sign(x) * np.log1p(mu * np.abs(x)) / np.log1p(mu)
    squeezed = np.round(squeezed * 127) / 127
    x = np.sign(squeezed) * np.expm1(np.abs(squeezed) * np.log1p(mu)) / mu
    return resample_poly(x * peak, 2, 1)[: len(audio)].astype(np.float32)


def yard_noise(n, seed=0):
    """Loading-yard noise: a low engine rumble, broadband hiss and a reversing beeper."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n)
    rumble = sosfilt(butter(2, 200, "lowpass", fs=RATE, output="sos"), white)
    t = np.arange(n) / RATE
    beep = np.sin(2 * np.pi * 1250 * t) * ((t % 1.0) < 0.5)
    parts = [rumble / rumble.std(), 0.6 * white, 0.6 * beep / (beep.std() or 1.0)]
    return sum(parts)


def add_noise(audio, noise, snr_db):
    """Mix noise into speech at a set signal-to-noise ratio in decibels (lower is noisier)."""
    speech_power = np.mean(audio ** 2)
    noise_power = np.mean(noise ** 2)
    scale = np.sqrt(speech_power / (noise_power * 10 ** (snr_db / 10)))
    return (audio + scale * noise).astype(np.float32)


def degrade(audio, condition, seed=0, snr_db=5):
    """The same clip as it would sound in one of CONDITIONS."""
    if condition == "clean":
        return audio.astype(np.float32)
    if condition == "phone":
        return phone_line(audio)
    if condition == "yard":
        return phone_line(add_noise(audio, yard_noise(len(audio), seed), snr_db))
    raise ValueError(f"unknown condition: {condition}")
