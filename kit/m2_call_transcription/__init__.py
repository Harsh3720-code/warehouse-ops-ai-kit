"""M2: contact-centre call transcription with Whisper, scored across UK accents and call quality."""

from .evaluate import common_swaps, load_results, wer_by, wer_range
from .savings import QualityTeam, usable_share, yearly_savings
from .wer import Slips, count_slips, group_wer, normalise

__all__ = [
    "Slips", "count_slips", "group_wer", "normalise",
    "load_results", "wer_by", "wer_range", "common_swaps",
    "QualityTeam", "usable_share", "yearly_savings",
]
