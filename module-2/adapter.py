
import sys
import os
from typing import List

# Ensure we can import from the inner package
# Append inner directory to allow local imports within the module
inner_path = os.path.join(os.path.dirname(__file__), 'module2_contract_multisig')

# Clean sys.modules to prevent conflict with other modules
for mod in ['sim', 'metrics', 'chain_sim', 'gas_model', 'multisig_sim', 'latency']:
    if mod in sys.modules:
        del sys.modules[mod]

if inner_path not in sys.path:
    sys.path.insert(0, inner_path)

try:
    from sim import run_simulation
except ImportError as e:
    print(f"Module 2 Import Error: {e}")
    path_debug = sys.path[:]
    print(f"Sys Path: {path_debug}")
finally:
    # Cleanup path to avoid pollution
    if inner_path in sys.path:
        sys.path.remove(inner_path)

from benchmark.config import BenchmarkConfig
from benchmark.metrics import MetricsRecord as UnifiedMetricsRecord
from benchmark.metrics import FailureReason

def run_module(config: BenchmarkConfig) -> List[UnifiedMetricsRecord]:
    # Call module's sim
    # run_simulation(n, m, dist, offline_prob, timeout, ...)
    # args mapping
    
    # Check signature of run_simulation in module2/sim.py
    # def run_simulation(n, m, dist, offline_prob, timeout_seconds, block_time_seconds, base_fee_gwei, max_fee_gwei, max_priority_fee_gwei, approval_gas, execute_gas, p_nonce_race, p_censor, inclusion_timeout_blocks, num_runs, seed)
    
    raw_records = run_simulation(
        n=config.n,
        m=config.m,
        dist=config.dist,
        offline_prob=config.offline_prob,
        timeout_seconds=config.timeout_seconds,
        block_time_seconds=config.block_time_seconds,
        base_fee_gwei=config.base_fee_gwei,
        max_fee_gwei=config.max_fee_gwei,
        max_priority_fee_gwei=config.max_priority_gwei,
        approval_gas=45000, # Approx for multisig approval
        execute_gas=100000, # Approx for multisig execute
        p_nonce_race=config.p_nonce_race,
        p_censor=config.p_censor,
        inclusion_timeout_blocks=config.inclusion_timeout_blocks,
        num_runs=config.runs,
        seed=config.seed
    )
    
    unified_records = []
    for r in raw_records:
        # Convert module2 metrics to unified metrics
        # r is module2.metrics.MetricsRecord (dataclass or similar)
        
        # Map failure reason string to Enum
        fr = FailureReason.OTHER.value
        if r.success:
            fr = FailureReason.OK.value
        elif "timeout" in r.failure_reason.lower():
             fr = FailureReason.SIGNER_DELAY_TIMEOUT.value
        elif "race" in r.failure_reason.lower():
             fr = FailureReason.NONCE_RACE.value
        elif "censor" in r.failure_reason.lower():
             fr = FailureReason.BUILDER_CENSORSHIP.value
        
        # Using getattr to be safe if fields differ slightly
        rec = UnifiedMetricsRecord(
            module_name="Contract Multisig",
            run_id=r.run_id,
            n=r.n,
            m=r.m,
            time_to_finality_seconds=r.time_to_finality_seconds,
            time_to_finality_blocks=r.time_to_finality_blocks,
            onchain_actions_per_spend=r.onchain_actions_per_spend,
            gas_paid_per_spend_wei=r.gas_paid_per_spend_wei,
            failure_reason=fr,
            audit_clarity_artifacts_count=r.audit_clarity_artifacts_count,
            extra_data={
                "approvals_mined": getattr(r, "approvals_mined_count", 0),
                "execute_mined": getattr(r, "execute_mined", False)
            }
        )
        unified_records.append(rec)
        
    return unified_records
