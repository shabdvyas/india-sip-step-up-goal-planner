#!/usr/bin/env python3
"""
India SIP Step-Up Goal Planner
Finds the starting monthly SIP (with yearly step-up) needed to reach a goal amount, and compares flat vs step-up SIP outcomes.

Author: Shabd Vyas — AI Engineer
Website: https://shabdvyas.in
LinkedIn: https://www.linkedin.com/in/shabdvyas

Stdlib only. Run `python3 india_sip_step_up_goal_planner.py` for a non-interactive demo.
Note: mutual fund investments are market-linked; assumed returns are illustrative.
"""
from __future__ import annotations

import argparse
import math
import statistics
from dataclasses import dataclass, field
from typing import Iterable, Sequence


# ---------------------------------------------------------------------------
# Small shared helpers (kept dependency-free on purpose)
# ---------------------------------------------------------------------------

def clamp(value: float, low: float, high: float) -> float:
    """Return *value* limited to the inclusive [low, high] range."""
    return max(low, min(high, value))


def pct(part: float, whole: float) -> float:
    """Percentage of *part* in *whole*; 0.0 when whole is zero."""
    return 0.0 if whole == 0 else 100.0 * part / whole


def inr(amount: float) -> str:
    """Format an amount in Indian style, e.g. Rs 12,34,567."""
    sign = "-" if amount < 0 else ""
    whole = int(round(abs(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}Rs {s}"


def num(value: float, digits: int = 1) -> str:
    """Compact number formatting without trailing noise."""
    return f"{value:,.{digits}f}"


def bar(label: str, value: float, maximum: float, width: int = 28) -> str:
    """One ASCII bar row, scaled against *maximum*."""
    filled = 0 if maximum <= 0 else int(round(width * clamp(value / maximum, 0, 1)))
    return f"  {label:<26} {'#' * filled}{'.' * (width - filled)} {num(value)}"


def score_band(score: float) -> str:
    """Human label for a 0-100 score."""
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Good"
    if score >= 55:
        return "Fair - room to improve"
    if score >= 40:
        return "Needs attention"
    return "Action needed"


def mean(values: Sequence[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def median(values: Sequence[float]) -> float:
    return statistics.median(values) if values else 0.0


@dataclass
class Report:
    """Structured result returned by analyze()."""

    title: str
    rows: list[tuple[str, str]] = field(default_factory=list)
    chart: list[tuple[str, float]] = field(default_factory=list)
    score: float = 0.0
    recommendations: list[str] = field(default_factory=list)

    def render(self) -> str:
        lines = ["=" * 68, self.title, "=" * 68]
        for key, value in self.rows:
            lines.append(f"  {key:<34} {value}")
        if self.chart:
            lines.append("-" * 68)
            top = max(v for _, v in self.chart) or 1.0
            lines.extend(bar(k, v, top) for k, v in self.chart)
        lines.append("-" * 68)
        lines.append(f"  Overall score: {self.score:.0f}/100  ({score_band(self.score)})")
        if self.recommendations:
            lines.append("  Recommendations:")
            lines.extend(f"   - {r}" for r in self.recommendations)
        return "\n".join(lines)


def validate_positive(**values: float) -> None:
    """Raise ValueError naming the first non-positive input."""
    for name, value in values.items():
        if value is None or (isinstance(value, (int, float)) and value < 0):
            raise ValueError(f"{name} must not be negative, got {value!r}")


def sip_future_value(start_monthly: float, years: int, annual_return: float,
                     step_up_pct: float) -> tuple[float, float]:
    """Return (future value, total invested) for a step-up SIP."""
    r = (1 + annual_return) ** (1 / 12) - 1
    corpus = invested = 0.0
    monthly = start_monthly
    for _ in range(years):
        for _ in range(12):
            corpus = corpus * (1 + r) + monthly
            invested += monthly
        monthly *= 1 + step_up_pct / 100
    return corpus, invested


def required_sip(goal: float, years: int, annual_return: float,
                 step_up_pct: float) -> float:
    """Binary-search the starting SIP that reaches *goal*."""
    lo, hi = 100.0, goal
    for _ in range(60):
        mid = (lo + hi) / 2
        fv, _ = sip_future_value(mid, years, annual_return, step_up_pct)
        if fv < goal:
            lo = mid
        else:
            hi = mid
    return round(hi / 100) * 100


def analyze(goal: float = 10000000, years: int = 15, annual_return_pct: float = 12,
            step_up_pct: float = 10, inflation_pct: float = 6) -> Report:
    """Plan a step-up SIP for a future goal (default: Rs 1 crore in 15 years)."""
    validate_positive(goal=goal)
    r = annual_return_pct / 100
    start = required_sip(goal, years, r, step_up_pct)
    fv, invested = sip_future_value(start, years, r, step_up_pct)
    flat = required_sip(goal, years, r, 0)
    flat_fv, flat_invested = sip_future_value(flat, years, r, 0)
    real = fv / (1 + inflation_pct / 100) ** years
    rows = [("Goal amount", inr(goal)), ("Time horizon", f"{years} years"),
            ("Assumed return", f"{annual_return_pct}% p.a."),
            ("Step-up SIP: start with", f"{inr(start)}/month, +{step_up_pct}%/year"),
            ("Step-up: total invested", inr(invested)),
            ("Step-up: projected value", inr(fv)),
            ("Flat SIP needed instead", f"{inr(flat)}/month"),
            ("Flat: total invested", inr(flat_invested)),
            ("Value in today's money", inr(real))]
    chart = [("Step-up invested", invested), ("Step-up value", fv),
             ("Flat invested", flat_invested), ("Flat value", flat_fv)]
    score = clamp(100 - pct(start, flat) / 2, 0, 100)
    recs = [f"Step-up starts {inr(flat - start)}/month lower than a flat SIP.",
            "Match step-up to expected salary hikes so it never feels heavy.",
            "Equity SIP returns vary; review the goal every year."]
    return Report("Step-up SIP goal plan", rows, chart, score, recs)


def demo_reports() -> list[Report]:
    return [analyze(),
            analyze(goal=2500000, years=7, step_up_pct=5),
            analyze(goal=50000000, years=25, annual_return_pct=11)]

def demo() -> None:
    """Run built-in example scenarios (no keyboard input needed)."""
    print("India SIP Step-Up Goal Planner - demo scenarios\n")
    for report in demo_reports():
        print(report.render())
        print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Finds the starting monthly SIP (with yearly step-up) needed to reach a goal amount, and compares flat vs step-up SIP outcomes.")
    parser.add_argument("--demo", action="store_true",
                        help="run the built-in demo (this is also the default)")
    parser.parse_args()
    demo()


if __name__ == "__main__":
    main()
