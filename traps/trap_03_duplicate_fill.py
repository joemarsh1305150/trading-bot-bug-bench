"""Trap 03: The Duplicate Fill That Turned 3 Units Into 4.

On a WebSocket reconnect, exchanges frequently replay recent fill messages.
- A naive tracker sums every fill event -> counts 4 units instead of 3.
- A naive deduper keyed only on (order_id, price) drops a legitimate second partial fill -> counts 2 units.
- Exact idempotency keys on (order_id, fill_id) -> counts the true 3 units.
"""

from dataclasses import dataclass
from typing import List, Set, Tuple


@dataclass(frozen=True)
class FillEvent:
    order_id: str
    fill_id: str
    price: float
    qty: int


def naive_position(events: List[FillEvent]) -> int:
    return sum(e.qty for e in events)


def naive_price_dedupe_position(events: List[FillEvent]) -> int:
    seen: Set[Tuple[str, float]] = set()
    total = 0
    for e in events:
        key = (e.order_id, e.price)
        if key in seen:
            continue
        seen.add(key)
        total += e.qty
    return total


def idempotent_position(events: List[FillEvent]) -> int:
    seen: Set[Tuple[str, str]] = set()
    total = 0
    for e in events:
        key = (e.order_id, e.fill_id)
        if key in seen:
            continue
        seen.add(key)
        total += e.qty
    return total


def run() -> dict:
    events = [
        FillEvent("ORD-1", "F-1", 100.0, 1),
        FillEvent("ORD-1", "F-2", 100.0, 1),
        FillEvent("ORD-1", "F-2", 100.0, 1),
        FillEvent("ORD-1", "F-3", 100.5, 1),
    ]
    naive_qty = naive_position(events)
    bad_dedupe_qty = naive_price_dedupe_position(events)
    exact_qty = idempotent_position(events)

    return {
        "name": "03_duplicate_fill",
        "true_qty": 3,
        "naive_qty": naive_qty,
        "bad_dedupe_qty": bad_dedupe_qty,
        "guarded_qty": exact_qty,
        "summary": f"true=3 | naive={naive_qty} (overcount) | price-dedupe={bad_dedupe_qty} (undercount) | idempotent={exact_qty}",
    }


if __name__ == "__main__":
    print(run())
