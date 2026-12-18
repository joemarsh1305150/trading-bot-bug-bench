"""Trap 01: The 2-Second Look-Ahead Unit Mismatch.

Agent A writes a feed adapter that emits quote timestamps in seconds (quote_ts = 12).
Agent B writes a replay filter that compares against decision_ts in milliseconds (10_000).
Both modules pass their own unit tests. Together, 12 <= 10_000 silently admits a quote
that actually arrived at 12,000 ms — 2 seconds AFTER the decision.
"""

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class RawQuote:
    symbol: str
    price: float
    quote_ts_raw: int  # seconds in Agent A's feed
    unit: str          # "s" or "ms"


def naive_replay_visible(quotes: List[RawQuote], decision_ts_ms: int) -> List[RawQuote]:
    """Buggy: compares raw integer timestamps without unit normalization."""
    return [q for q in quotes if q.quote_ts_raw <= decision_ts_ms]


def to_receive_ms(ts: int, unit: str) -> int:
    if unit == "ms":
        return ts
    if unit == "s":
        return ts * 1000
    raise ValueError(f"Unsupported timestamp unit: {unit!r}")


def causal_replay_visible(quotes: List[RawQuote], decision_ts_ms: int) -> List[RawQuote]:
    """Guarded: normalizes every receive timestamp to ms before causal filtering."""
    return [q for q in quotes if to_receive_ms(q.quote_ts_raw, q.unit) <= decision_ts_ms]


def run() -> dict:
    quotes = [
        RawQuote("BTC-USD", 95000.0, 9, "s"),   # 9,000 ms (valid: 1s before decision)
        RawQuote("BTC-USD", 95450.0, 12, "s"),  # 12,000 ms (FUTURE: 2s after decision!)
    ]
    decision_ts_ms = 10_000

    buggy = naive_replay_visible(quotes, decision_ts_ms)
    guarded = causal_replay_visible(quotes, decision_ts_ms)

    return {
        "name": "01_lookahead_units",
        "buggy_admitted_future_quote": any(q.price == 95450.0 for q in buggy),
        "guarded_admitted_future_quote": any(q.price == 95450.0 for q in guarded),
        "summary": f"buggy admitted {len(buggy)} quotes (future leak!); guarded admitted {len(guarded)} causal quote",
    }


if __name__ == "__main__":
    print(run())
