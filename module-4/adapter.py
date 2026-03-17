
import sys
import os
from typing import List

inner_path = os.path.join(os.path.dirname(__file__), 'module4_ppc_odd')

# Clean sys.modules
for mod in ['sim', 'metrics', 'chain_sim', 'gas_model', 'ppc_protocol', 'latency']:
    if mod in sys.modules:
        del sys.modules[mod]

if inner_path not in sys.path:
    sys.path.insert(0, inner_path)

try:
    from sim import run_simulation
except ImportError as e:
    print(f"Module 4 Import Error: {e}")
finally:
    if inner_path in sys.path:
        sys.path.remove(inner_path)

from benchmark.config import BenchmarkConfig
from benchmark.metrics import MetricsRecord as UnifiedMetricsRecord, FailureReason

def run_module(config: BenchmarkConfig) -> List[UnifiedMetricsRecord]:
    # Call sim
    raw_records = run_simulation(
        runs=config.runs,
        seed=config.seed,
        dist=config.dist,
        offline_prob=config.offline_prob,
        timeout_seconds=config.timeout_seconds,
        block_time_seconds=config.block_time_seconds,
        base_fee_gwei=config.base_fee_gwei,
        max_fee_gwei=config.max_fee_gwei,
        max_priority_gwei=config.max_priority_gwei,
        effect_gas=21000, # Base effect cost
        p_builder_censor_pair=config.ppc_pair_censor_prob,
        inclusion_timeout_blocks=config.inclusion_timeout_blocks,
        p_nonce_jam=config.ppc_nonce_jam_prob,
        nonce_jam_delay_blocks=config.ppc_nonce_jam_delay_blocks
    )
    
    unified_records = []
    
    for r in raw_records:
        # r is module4.metrics.MetricRecord
        
        # Map failure reason
        fr = FailureReason.OTHER.value
        if r.success:
            fr = FailureReason.OK.value
        else:
            reason_lower = r.failure_reason.lower()
            if "timeout" in reason_lower:
                fr = FailureReason.SIGNER_DELAY_TIMEOUT.value
            elif "dropout" in reason_lower or "insufficient" in reason_lower:
                fr = FailureReason.SIGNER_DROPOUT_INSUFFICIENT_QUORUM.value
            elif "race" in reason_lower or "jam" in reason_lower:
                # "Nonce Jam" is similar to Race
                fr = FailureReason.NONCE_RACE.value
            elif "censor" in reason_lower:
                fr = FailureReason.BUILDER_CENSORSHIP.value
            else:
                 fr = FailureReason.OTHER.value
                 
        rec = UnifiedMetricsRecord(
            module_name="PPC Odd Pair",
            run_id=r.run_id,
            n=2, # Fixed for PPC Pair
            m=2, # Fixed for PPC Pair
            time_to_finality_seconds=r.time_to_finality_seconds,
            time_to_finality_blocks=r.time_to_finality_blocks,
            onchain_actions_per_spend=r.onchain_actions_per_spend,
            gas_paid_per_spend_wei=int(r.gas_paid_per_spend_wei),
            failure_reason=fr,
            audit_clarity_artifacts_count=r.audit_clarity_artifacts_count,
            extra_data={
                "witness_included": getattr(r, "witness_included", False),
                "nonce_race_event": getattr(r, "nonce_race_event", False)
            }
        )
        unified_records.append(rec)
        
    return unified_records
