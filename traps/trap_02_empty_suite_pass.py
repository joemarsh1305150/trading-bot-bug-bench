"""Trap 02: Zero Tests Ran. Every Test Passed.

In Python, all([]) evaluates to True (vacuous truth). When an AI coding agent refactors
a test file and accidentally breaks test discovery (e.g. wrong prefix or filtered list),
a naive runner reports 100% PASS with zero assertions executed.
"""

from typing import Callable, Dict, Iterable, Set


def naive_test_runner(checks: Dict[str, Callable[[], bool]], prefix: str) -> bool:
    """Buggy: returns True when zero checks match the prefix."""
    selected = [fn for name, fn in checks.items() if name.startswith(prefix)]
    return all(fn() for fn in selected)


def guarded_test_runner(
    checks: Dict[str, Callable[[], bool]],
    prefix: str,
    required_names: Iterable[str],
) -> bool:
    """Guarded: fails closed if zero tests run or any required check is missing."""
    selected = {name: fn for name, fn in checks.items() if name.startswith(prefix)}
    required: Set[str] = set(required_names)
    if not selected:
        raise AssertionError(f"Zero tests discovered for prefix {prefix!r}")
    missing = required - set(selected.keys())
    if missing:
        raise AssertionError(f"Required checks did not run: {sorted(missing)}")
    return all(fn() for fn in selected.values())


def run() -> dict:
    checks = {
        "verify_risk_cap": lambda: False,
        "verify_causal_ts": lambda: True,
    }
    buggy_passed = naive_test_runner(checks, prefix="check_")
    try:
        guarded_test_runner(checks, prefix="check_", required_names=["check_risk_cap"])
        guarded_caught = False
    except AssertionError:
        guarded_caught = True

    return {
        "name": "02_empty_suite_pass",
        "buggy_false_pass": buggy_passed,
        "guarded_caught_missing_tests": guarded_caught,
        "summary": f"buggy returned pass={buggy_passed} with 0 tests run; guarded fail-closed={guarded_caught}",
    }


if __name__ == "__main__":
    print(run())
