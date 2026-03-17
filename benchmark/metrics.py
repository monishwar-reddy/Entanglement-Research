
from dataclasses import dataclass, asdict, fields
from enum import Enum
from typing import Optional, Dict, Any

class FailureReason(Enum):
    OK = "ok"
    SIGNER_DELAY_TIMEOUT = "signer_delay_timeout"
    SIGNER_DROPOUT_INSUFFICIENT_QUORUM = "signer_dropout_insufficient_quorum"
    NONCE_RACE = "nonce_race"
    BUILDER_CENSORSHIP = "builder_censorship"
    BUNDLER_REJECTION = "bundler_rejection"
    BUNDLE_SPLIT = "bundle_split"
    OTHER = "other"

@dataclass
class MetricsRecord:
    module_name: str
    run_id: int
    n: int
    m: int
    
    # Core unified metrics
    time_to_finality_seconds: float
    time_to_finality_blocks: int
    onchain_actions_per_spend: int
    gas_paid_per_spend_wei: int
    failure_reason: str  # Use string representation of FailureReason
    audit_clarity_artifacts_count: int
    
    # Optional extra details
    extra_data: Optional[Dict[str, Any]] = None

    def to_csv_dict(self) -> Dict[str, Any]:
        """Convert to flat dictionary for CSV writing."""
        base = {
            "module_name": self.module_name,
            "run_id": self.run_id,
            "n": self.n,
            "m": self.m,
            "time_to_finality_seconds": self.time_to_finality_seconds,
            "time_to_finality_blocks": self.time_to_finality_blocks,
            "onchain_actions_per_spend": self.onchain_actions_per_spend,
            "gas_paid_per_spend_wei": self.gas_paid_per_spend_wei,
            "failure_reason": self.failure_reason,
            "audit_clarity_artifacts_count": self.audit_clarity_artifacts_count,
        }
        if self.extra_data:
            # Add extra fields prefixed or as-is? 
            # For simplicity, let's keep it flat if keys don't collide, 
            # or maybe just dump them as a JSON string if needed.
            # The prompt implies "PLUS module-specific fields allowed"
            # So let's merge them in.
            for k, v in self.extra_data.items():
                if k not in base:
                    base[k] = v
        return base

    @staticmethod
    def get_field_names(records: list['MetricsRecord']) -> list[str]:
        """Get all unique field names from a list of records for CSV header."""
        if not records:
            return [f.name for f in fields(MetricsRecord) if f.name != 'extra_data']
        
        keys = set()
        # Always include base fields first in order
        base_fields = ["module_name", "run_id", "n", "m", 
                       "time_to_finality_seconds", "time_to_finality_blocks",
                       "onchain_actions_per_spend", "gas_paid_per_spend_wei", 
                       "failure_reason", "audit_clarity_artifacts_count"]
        
        param_keys = []
        for r in records:
            if r.extra_data:
                for k in r.extra_data.keys():
                    if k not in base_fields and k not in param_keys:
                        param_keys.append(k)
        
        return base_fields + sorted(param_keys)
