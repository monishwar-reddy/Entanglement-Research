
from dataclasses import dataclass, asdict
from typing import Optional

@dataclass
class MetricsRecord:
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
    
    # Simulation Outcome
    success: bool
    failure_reason: str
    participants: int  # Number of online signers
    approvals_count: int # Number of signers who attempted to approve
    time_to_ready_seconds: float # Max(delay) of included approvals if failed, or successful approvals.
    
    # On-chain specific
    approvals_mined_count: int
    execute_submitted: bool
    execute_mined: bool
    execute_wait_blocks: int # Wait time for execute tx inclusion
    
    # Core unified metrics
    time_to_finality_seconds: float
    time_to_finality_blocks: int
    onchain_actions_per_spend: int
    gas_paid_per_spend_wei: int
    audit_clarity_artifacts_count: int

    def to_csv_dict(self):
        return asdict(self)
