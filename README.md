# trading-bot-bug-bench

**5 silent bugs that pass unit tests — and break live trading bots (especially when AI coding agents write the code).**

Zero external dependencies. Zero API keys. Offline Python 3.9+ standard library only.

```bash
python3 run_traps.py --self-test
```

## Why This Exists

When you build a trading bot — or coordinate multiple AI coding agents (Claude, GPT, Gemini, Grok, local models) on the same codebase — the bugs that blow up accounts are rarely syntax errors. They are **integration, causality, and state-synchronization traps** where every isolated unit test passes green.

Each script in `traps/` reproduces one real failure mode side-by-side with the minimal deterministic guard that catches it:

| # | Trap | Why Unit Tests Miss It | Deterministic Guard |
| --- | --- | --- | --- |
| 01 | [`trap_01_lookahead_units.py`](traps/trap_01_lookahead_units.py) | Feed emits seconds (`12`), replay checks ms (`10_000`); `12 <= 10_000` silently admits a quote from 2s in the future | Normalize every receive timestamp to ms before causal filtering |
| 02 | [`trap_02_empty_suite_pass.py`](traps/trap_02_empty_suite_pass.py) | `all([]) == True` in Python — refactored test prefix runs 0 tests and reports 100% PASS | Fail closed on empty discovery + required check manifest |
| 03 | [`trap_03_duplicate_fill.py`](traps/trap_03_duplicate_fill.py) | WebSocket reconnect replays a partial fill (3 -> 4 units); naive `(order_id, price)` dedupe drops valid partial fills (3 -> 2) | Exact `(order_id, fill_id)` idempotency |
| 04 | [`trap_04_candle_that_lied.py`](traps/trap_04_candle_that_lied.py) | Green 1-minute OHLCV bar hits stop-loss *before* rallying to take-profit; bar backtest books `+3.0` instead of `-2.0` | Conservative stop-first intra-bar ordering + tick replay |
| 05 | [`trap_05_stale_agent_overwrite.py`](traps/trap_05_stale_agent_overwrite.py) | Agent B writes a formatting edit from stale `v1` and silently reverts Agent A's `v2` risk cap | Preimage SHA-256 compare-and-swap (lease lock) |

## Try the Interactive Browser Puzzles & Free Guides

Want to test your own backtest intuition in 60 seconds without cloning anything — or read the full engineering teardowns?
- **Free Interactive Python Labs**: https://autonomousaitrading.com/labs?src=github
- **Technical Guides & Silent-Bug Teardowns**: https://autonomousaitrading.com/guides
- **Pro AI Agent Skills for Claude Code, Cursor & Codex**: https://autonomousaitrading.com/skills
- **Agensi.io Creator Storefront (Free Skill + $79 Pro Pack)**: https://www.agensi.io/creators/joe-marsh

## Full Architecture Manual

These 5 traps are excerpted from **Edition 2** of *Autonomous AI Trading Systems: A Multi-Platform Blueprint for Building Your Own Trading System* by **Joe Marsh** (16 chapters across stocks, options, crypto, perpetual futures, and prediction markets — plus a 4-chapter workshop, *Make AI Your Engineering Team*):
- **Builder Edition Portal + 4 Pro AI Agent Skills ($49.99)**: https://autonomousaitrading.com/#pricing
- **Amazon Kindle Edition 2 ($9.99)**: https://www.amazon.com/dp/B0HTKHZD5C

## License

MIT — see [`LICENSE`](LICENSE).
