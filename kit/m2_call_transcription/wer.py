"""Word error rate (WER), written from scratch.

WER = (substitutions + deletions + insertions) / words the caller really said.
The smallest number of slips between two lines is the word-level edit distance.
"""

import re
from dataclasses import dataclass

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
        "fourteen fifteen sixteen seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()

# Spelling differences that aren't mistakes: US spelling, and words written as one or two.
SAME = {"colored": "coloured", "travel card": "travelcard"}


def number_to_words(n):
    """0 to 99 as words, so '3' and 'three' count as the same word."""
    if n < 20:
        return ONES[n]
    word = TENS[n // 10 - 2]
    return word if n % 10 == 0 else f"{word} {ONES[n % 10]}"


def normalise(text):
    """Make two transcripts look alike: lower case, no punctuation, small numbers as words,
    one spelling."""
    text = text.lower().replace("’", "'").replace("-", " ")
    text = re.sub(r"\b\d{1,2}\b", lambda m: number_to_words(int(m.group())), text)
    text = re.sub(r"[^\w\s']", " ", text)
    text = " ".join(text.split())
    for variant, standard in SAME.items():
        text = re.sub(rf"\b{variant}\b", standard, text)
    return text.split()


@dataclass
class Slips:
    """The slips in one transcript. `pairs` lines up said and written words, None for a gap."""
    substitutions: int
    deletions: int
    insertions: int
    words_said: int
    pairs: list

    @property
    def total(self):
        return self.substitutions + self.deletions + self.insertions

    @property
    def wer(self):
        if self.words_said == 0:
            return 0.0 if self.total == 0 else float("inf")
        return self.total / self.words_said


def count_slips(said, written):
    """Compare what was said with what was written and count each kind of slip."""
    a, b = normalise(said), normalise(written)
    # cost[i][j] = fewest slips to turn the first i words said into the first j words written
    cost = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        cost[i][0] = i                     # every word missed
    for j in range(len(b) + 1):
        cost[0][j] = j                     # every word is extra
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cost[i][j] = cost[i - 1][j - 1]
            else:
                cost[i][j] = 1 + min(cost[i - 1][j - 1],   # swap
                                     cost[i - 1][j],       # miss
                                     cost[i][j - 1])       # extra

    # Walk back from the bottom-right corner to see which slips were made.
    i, j = len(a), len(b)
    subs = dels = ins = 0
    pairs = []
    while i or j:
        if i and j and a[i - 1] == b[j - 1] and cost[i][j] == cost[i - 1][j - 1]:
            i, j = i - 1, j - 1
            pairs.append((a[i], b[j]))
        elif i and j and cost[i][j] == cost[i - 1][j - 1] + 1:
            i, j = i - 1, j - 1
            subs += 1
            pairs.append((a[i], b[j]))
        elif i and cost[i][j] == cost[i - 1][j] + 1:
            i -= 1
            dels += 1
            pairs.append((a[i], None))
        else:
            j -= 1
            ins += 1
            pairs.append((None, b[j]))
    pairs.reverse()
    return Slips(subs, dels, ins, len(a), pairs)


def group_wer(slips):
    """WER for many transcripts: all slips over all words, so long clips count for more."""
    slips = list(slips)
    return sum(s.total for s in slips) / sum(s.words_said for s in slips)
