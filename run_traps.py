#!/usr/bin/env python3
"""Run all 5 offline trading-bot & AI-coding-agent failure traps (Python 3.9+ stdlib only)."""

import argparse
import sys

from traps import (
    trap_01_lookahead_units,
    trap_02_empty_suite_pass,
    trap_03_duplicate_fill,
    trap_04_candle_that_lied,
    trap_05_stale_agent_overwrite,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run 5 offline trading bot failure traps.")
    parser.add_argument("--self-test", action="store_true", help="Assert every buggy case fails and every guard catches it.")
    args = parser.parse_args()

    modules = [
        trap_01_lookahead_units,
        trap_02_empty_suite_pass,
        trap_03_duplicate_fill,
        trap_04_candle_that_lied,
        trap_05_stale_agent_overwrite,
    ]
    results = []
    for mod in modules:
        res = mod.run()
        results.append(res)
        print(f"[{res['name']}] {res['summary']}")

    if args.self_test:
        r1, r2, r3, r4, r5 = results
        assert r1["buggy_admitted_future_quote"] is True and r1["guarded_admitted_future_quote"] is False
        assert r2["buggy_false_pass"] is True and r2["guarded_caught_missing_tests"] is True
        assert r3["naive_qty"] == 4 and r3["bad_dedupe_qty"] == 2 and r3["guarded_qty"] == 3
        assert r4["naive_pnl"] == 3.0 and r4["guarded_pnl"] == -2.0 and r4["tick_truth_pnl"] == -2.0
        assert r5["naive_clobbered_cap"] is True and r5["guarded_rejected_stale_write"] is True
        print("\nSELF-TEST PASSED: 5/5 buggy traps reproduced, 5/5 guards verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
