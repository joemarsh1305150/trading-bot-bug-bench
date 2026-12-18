"""Trap 04: The Green Candle That Hit Your Stop First.

A single 1-minute OHLCV candle opens at 100, wicks down to 97 (hitting a 98 stop-loss),
then rallies to 105 (above a 103 take-profit) and closes green at 104.
A naive bar backtester checks take-profit first on green candles and books +3.0% instead
of the actual -2.0% stop-out.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class Bar:
    open: float
    high: float
    low: float
    close: float


def naive_bar_pnl(bar: Bar, entry: float, stop: float, target: float) -> float:
    """Buggy: assumes green candle hits high/target before low/stop."""
    if bar.close >= bar.open and bar.high >= target:
        return target - entry
    if bar.low <= stop:
        return stop - entry
    return bar.close - entry


def conservative_bar_pnl(bar: Bar, entry: float, stop: float, target: float) -> float:
    """Guarded: when both stop and target lie inside one bar, assume stop-first unless tick path proves otherwise."""
    hit_stop = bar.low <= stop
    hit_target = bar.high >= target
    if hit_stop and hit_target:
        return stop - entry
    if hit_stop:
        return stop - entry
    if hit_target:
        return target - entry
    return bar.close - entry


def tick_replay_pnl(ticks: List[float], entry: float, stop: float, target: float) -> float:
    """Ground truth from ordered intra-bar ticks."""
    for px in ticks:
        if px <= stop:
            return stop - entry
        if px >= target:
            return target - entry
    return ticks[-1] - entry


def run() -> dict:
    ticks = [100.0, 99.1, 97.4, 98.5, 101.2, 104.8, 104.0]
    bar = Bar(open=ticks[0], high=max(ticks), low=min(ticks), close=ticks[-1])
    entry, stop, target = 100.0, 98.0, 103.0

    naive = naive_bar_pnl(bar, entry, stop, target)
    conservative = conservative_bar_pnl(bar, entry, stop, target)
    truth = tick_replay_pnl(ticks, entry, stop, target)

    return {
        "name": "04_candle_that_lied",
        "naive_pnl": naive,
        "guarded_pnl": conservative,
        "tick_truth_pnl": truth,
        "summary": f"green bar OHLC=({bar.open},{bar.high},{bar.low},{bar.close}) | naive={naive:+.1f} (fake win!) | guarded={conservative:+.1f} | tick_truth={truth:+.1f}",
    }


if __name__ == "__main__":
    print(run())
