from dataclasses import dataclass
from typing import Optional

@dataclass
class MetricRecord:
    run_id: int
    module_name: str
    dist: str
    timeout_seconds: float
    block_time_seconds: float
    base_fee_wei: int
    max_fee_wei: int
    max_priority_fee_wei: int
    
    success: bool
    failure_reason: str
    
    signerA_ready_seconds: float
    signerB_ready_seconds: float
    time_to_ready_seconds: float
    
    bundle_submitted: bool
    paired_inclusion_block: int
    time_to_finality_seconds: float
    time_to_finality_blocks: int
    
    onchain_actions_per_spend: int
    gas_paid_per_spend_wei: int
    
    audit_clarity_artifacts_count: int
    
    witness_included: bool
    witness_gas_used: int
    
    shared_nonce: int
    nonce_race_event: bool

CSV_COLUMNS = [
    "run_id", "module_name",
    "dist", "timeout_seconds", "block_time_seconds",
    "base_fee_wei", "max_fee_wei", "max_priority_fee_wei",
    "success", "failure_reason",
    "signerA_ready_seconds", "signerB_ready_seconds",
    "time_to_ready_seconds",
    "bundle_submitted",
    "paired_inclusion_block",
    "time_to_finality_seconds", "time_to_finality_blocks",
    "onchain_actions_per_spend",
    "gas_paid_per_spend_wei",
    "audit_clarity_artifacts_count",
    "witness_included", "witness_gas_used",
    "shared_nonce", "nonce_race_event"
]
