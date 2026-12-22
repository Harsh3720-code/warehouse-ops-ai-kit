from functools import lru_cache

import numpy as np
import pytest

from kit.m2_call_transcription.audio import RATE, add_noise, degrade
from kit.m2_call_transcription.evaluate import load_results, wer_by, wer_range
from kit.m2_call_transcription.data import ACCENTS, pick_sample
from kit.m2_call_transcription.savings import QualityTeam, yearly_savings
from kit.m2_call_transcription.wer import count_slips, group_wer, normalise


def kinds(said, written):
    s = count_slips(said, written)
    return s.substitutions, s.deletions, s.insertions


def test_perfect_note_scores_zero():
    assert count_slips("send two boxes", "send two boxes").wer == 0


def test_each_kind_of_slip():
    assert kinds("ten boxes of eggs", "ten foxes of eggs") == (1, 0, 0)
    assert kinds("do not deliver", "do deliver") == (0, 1, 0)
    assert kinds("call back", "call me back") == (0, 0, 1)


def test_wer_divides_by_words_said():
    assert count_slips("please cancel order number nine", "please cancel the order nine").wer == 0.4


def test_wer_can_go_over_100_percent():
    assert count_slips("yes", "yes thank you").wer == 2


def test_empty_transcripts():
    assert count_slips("send milk", "").wer == 1
    assert count_slips("", "").wer == 0
    assert count_slips("", "thank you").wer == float("inf")


def test_normalising_ignores_case_punctuation_and_digits():
    assert normalise("Three crates, please.") == normalise("3 crates please")
    assert normalise("42") == ["forty", "two"]


def test_matches_jiwer():
    jiwer = pytest.importorskip("jiwer")
    words = "a b c d e".split()
    rng = np.random.default_rng(0)
    for _ in range(200):
        said = " ".join(rng.choice(words, rng.integers(1, 9)))
        written = " ".join(rng.choice(words, rng.integers(1, 9)))
        assert count_slips(said, written).wer == pytest.approx(jiwer.wer(said, written))


@lru_cache(None)
def recursive_slips(said, wrote):
    """The recursive version from the Colab notebook: compare last words, then the rest."""
    if len(said) == 0:
        return len(wrote)
    if len(wrote) == 0:
        return len(said)
    if said[-1] == wrote[-1]:
        return recursive_slips(said[:-1], wrote[:-1])
    swap = recursive_slips(said[:-1], wrote[:-1])
    miss = recursive_slips(said[:-1], wrote)
    extra = recursive_slips(said, wrote[:-1])
    return 1 + min(swap, miss, extra)


def test_matches_the_recursive_version_on_real_transcripts():
    for r in load_results()[::20]:
        said, wrote = tuple(normalise(r["said"])), tuple(normalise(r["written"]))
        assert r["slips"].total == recursive_slips(said, wrote)


def test_group_wer_weights_by_words():
    short, long = count_slips("yes", "no"), count_slips("a b c d e f g h i", "a b c d e f g h i")
    assert group_wer([short, long]) == 0.1


def test_noise_is_mixed_at_the_asked_level():
    speech = np.sin(np.arange(RATE) / 10)
    noise = np.random.default_rng(0).standard_normal(RATE)
    added = add_noise(speech, noise, snr_db=5) - speech
    snr = 10 * np.log10(np.mean(speech ** 2) / np.mean(added ** 2))
    assert snr == pytest.approx(5, abs=0.01)


def test_degraded_clips_keep_their_length():
    speech = np.sin(np.arange(RATE + 1) / 10)
    for condition in ("clean", "phone", "yard"):
        assert len(degrade(speech, condition)) == RATE + 1
    with pytest.raises(ValueError):
        degrade(speech, "underwater")


def test_every_speaker_reads_the_same_sentences():
    clips = [{"file": f"{a}{s}{t}", "accent": a, "speaker": f"{a}{s}", "gender": "female", "text": f"t{t}"}
             for a in ACCENTS.values() for s in range(3) for t in range(5)]
    sample = pick_sample(clips, n_sentences=2, max_speakers=2)
    assert len(sample) == len(ACCENTS) * 2 * 2
    assert len({c["text"] for c in sample}) == 2


def test_savings():
    team = QualityTeam(calls_reviewed_per_week=60, listen_minutes=10, read_minutes=4,
                       wage_gbp_per_hour=10, weeks_per_year=1)
    assert yearly_savings(1.0, team) == (6, 60)
    assert yearly_savings(0.0, team) == (-4, -40)      # every transcript useless: slower than today


def test_saved_results_are_complete_and_noise_hurts():
    rows = load_results()
    for model in {r["model"] for r in rows}:
        mine = [r for r in rows if r["model"] == model]
        assert len(mine) == 480 * 3
        by_condition = wer_by(mine, "condition")
        assert by_condition["clean"] < by_condition["phone"] < by_condition["yard"]
        low, high = wer_range(mine)
        assert low < wer_by(mine, "model")[model] < high
