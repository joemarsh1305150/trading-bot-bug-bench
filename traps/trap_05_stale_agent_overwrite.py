"""Trap 05: The Stale Multi-Agent Edit Overwrite.

Two AI coding agents read the same config v1 (max_notional = 50_000).
Agent A ships an emergency risk cap fix -> v2 (max_notional = 500).
Agent B finishes a logging edit based on v1 and writes it blindly -> silently reverts
max_notional back to 50_000.

A preimage SHA-256 compare-and-swap (lease lock) deterministically rejects Agent B's stale write.
"""

import hashlib
import json


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class ConfigStore:
    def __init__(self, initial_text: str) -> None:
        self.text = initial_text

    @property
    def digest(self) -> str:
        return sha256_text(self.text)

    def naive_write(self, new_text: str) -> None:
        self.text = new_text

    def guarded_write(self, expected_preimage_sha256: str, new_text: str) -> bool:
        if self.digest != expected_preimage_sha256:
            return False
        self.text = new_text
        return True


def run() -> dict:
    v1 = json.dumps({"max_notional": 50_000, "log_level": "INFO"})
    v2_agent_a = json.dumps({"max_notional": 500, "log_level": "INFO"})
    v1_agent_b_stale = json.dumps({"max_notional": 50_000, "log_level": "DEBUG"})

    naive_store = ConfigStore(v1)
    naive_store.naive_write(v2_agent_a)
    naive_store.naive_write(v1_agent_b_stale)
    naive_final_cap = json.loads(naive_store.text)["max_notional"]

    guarded_store = ConfigStore(v1)
    v1_digest = guarded_store.digest
    ok_a = guarded_store.guarded_write(v1_digest, v2_agent_a)
    ok_b = guarded_store.guarded_write(v1_digest, v1_agent_b_stale)
    guarded_final_cap = json.loads(guarded_store.text)["max_notional"]

    return {
        "name": "05_stale_agent_overwrite",
        "naive_clobbered_cap": naive_final_cap == 50_000,
        "guarded_rejected_stale_write": ok_a and (not ok_b) and (guarded_final_cap == 500),
        "summary": f"naive final max_notional={naive_final_cap} (risk fix clobbered!); guarded final max_notional={guarded_final_cap} (stale write rejected)",
    }


if __name__ == "__main__":
    print(run())
