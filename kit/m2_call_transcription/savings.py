"""What transcripts are worth to the quality team, in hours and pounds."""

from dataclasses import dataclass


@dataclass
class QualityTeam:
    """Assumptions for the fictional Northfield Fresh contact centre. Change these in the app."""
    calls_reviewed_per_week: int = 400
    listen_minutes: float = 10.0       # listen to a call and score it
    read_minutes: float = 4.0          # skim its transcript and score it
    wage_gbp_per_hour: float = 15.0
    weeks_per_year: int = 52
    max_wer: float = 0.20              # above this, the transcript can't be trusted


def usable_share(rows, max_wer=0.20):
    """Share of transcripts at or under the WER limit."""
    return sum(r["slips"].wer <= max_wer for r in rows) / len(rows)


def yearly_savings(usable, team=QualityTeam()):
    """Hours and pounds saved a year when reviewers read transcripts instead of listening.

    A transcript that turns out unusable costs double: it is read, then the call is heard anyway.
    """
    minutes_with = team.read_minutes + (1 - usable) * team.listen_minutes
    saved = team.listen_minutes - minutes_with
    hours = saved * team.calls_reviewed_per_week * team.weeks_per_year / 60
    return hours, hours * team.wage_gbp_per_hour
