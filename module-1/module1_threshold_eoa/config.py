from dataclasses import dataclass
from typing import Dict, Optional, List

@dataclass
class NetworkConfig:
    block_time: float = 12.0  # Seconds per block
    blocks_to_finality: int = 6  # Blocks specific for "finality" metric
    base_gas_cost: int = 21000  # Standard EOA gas
    
    # Probabilities
    censorship_prob: float = 0.0  # Probability of builder censorship (delay)
    nonce_race_prob: float = 0.0  # Probability of tx failing due to nonce race

@dataclass
class SimulationResult:
    run_id: int
    success: bool
    mode: str  # "standard" or "ppc_odd"
    
    # Metrics
    time_to_ready: float  # Off-chain coordination time
    blocks_to_inclusion: int
    time_to_finality: float
    
    gas_used: int
    actions_count: int  # On-chain actions (txs)
    
    failure_reason: str = "None"
    
    # Audit
    audit_artifacts: int = 0
    
    def to_dict(self) -> Dict:
        return {
            "run_id": self.run_id,
            "success": self.success,
            "mode": self.mode,
            "time_to_ready": f"{self.time_to_ready:.4f}",
            "blocks_to_inclusion": self.blocks_to_inclusion,
            "time_to_finality": f"{self.time_to_finality:.4f}",
            "gas_used": self.gas_used,
            "actions_count": self.actions_count,
            "failure_reason": self.failure_reason,
            "audit_artifacts": self.audit_artifacts
        }
