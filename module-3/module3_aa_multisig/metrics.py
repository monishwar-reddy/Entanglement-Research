from dataclasses import dataclass, field
from typing import Optional

@dataclass
class SimulationResult:
    run_id: int
    module_name: str
    n: int
    m: int
    dist: str
    offline_prob: float
    timeout_seconds: float
    block_time_seconds: float
    base_fee_wei: int
    max_fee_wei: int
    max_priority_fee_wei: int
    success: bool
    failure_reason: str
    participants: str
    approvals_count: int
    time_to_ready_seconds: float
    bundler_wait_seconds: float
    inclusion_delay_blocks: int
    time_to_finality_seconds: float
    time_to_finality_blocks: int
    onchain_actions_per_spend: int
    gas_paid_per_spend_wei: int
    audit_clarity_artifacts_count: int
    onchain_signature_bytes: int

    def to_csv_row(self) -> dict:
        return {
            "run_id": self.run_id,
            "module_name": self.module_name,
            "n": self.n,
            "m": self.m,
            "dist": self.dist,
            "offline_prob": self.offline_prob,
            "timeout_seconds": self.timeout_seconds,
            "block_time_seconds": self.block_time_seconds,
            "base_fee_wei": self.base_fee_wei,
            "max_fee_wei": self.max_fee_wei,
            "max_priority_fee_wei": self.max_priority_fee_wei,
            "success": self.success,
            "failure_reason": self.failure_reason,
            "participants": self.participants,
            "approvals_count": self.approvals_count,
            "time_to_ready_seconds": self.time_to_ready_seconds,
            "bundler_wait_seconds": self.bundler_wait_seconds,
            "inclusion_delay_blocks": self.inclusion_delay_blocks,
            "time_to_finality_seconds": self.time_to_finality_seconds,
            "time_to_finality_blocks": self.time_to_finality_blocks,
            "onchain_actions_per_spend": self.onchain_actions_per_spend,
            "gas_paid_per_spend_wei": self.gas_paid_per_spend_wei,
            "audit_clarity_artifacts_count": self.audit_clarity_artifacts_count,
            "onchain_signature_bytes": self.onchain_signature_bytes
        }

CSV_HEADERS = [
    "run_id", "module_name",
    "n", "m", "dist", "offline_prob", "timeout_seconds",
    "block_time_seconds",
    "base_fee_wei", "max_fee_wei", "max_priority_fee_wei",
    "success", "failure_reason",
    "participants", "approvals_count",
    "time_to_ready_seconds",
    "bundler_wait_seconds",
    "inclusion_delay_blocks",
    "time_to_finality_seconds", "time_to_finality_blocks",
    "onchain_actions_per_spend",
    "gas_paid_per_spend_wei",
    "audit_clarity_artifacts_count",
    "onchain_signature_bytes"
]
