
import sys
import os
from typing import List

inner_path = os.path.join(os.path.dirname(__file__), 'module3_aa_multisig')

# Clean sys.modules to prevent conflict
for mod in ['sim', 'metrics', 'gas_model', 'bundler', 'userop', 'signers', 'latency']:
    if mod in sys.modules:
        del sys.modules[mod]

if inner_path not in sys.path:
    sys.path.insert(0, inner_path)

try:
    from sim import run_simulation, SimConfig
    from gas_model import GasConfig
    from bundler import BundlerConfig
except ImportError as e:
    print(f"Module 3 Import Error: {e}")
    # Proceeding might fail if symbols undefined
finally:
    if inner_path in sys.path:
        sys.path.remove(inner_path)

from benchmark.config import BenchmarkConfig
from benchmark.metrics import MetricsRecord as UnifiedMetricsRecord, FailureReason

def run_module(config: BenchmarkConfig) -> List[UnifiedMetricsRecord]:
    # Construct config objects
    gas_conf = GasConfig() # Uses defaults
    bundler_conf = BundlerConfig(
        p_nonce_race=config.p_nonce_race,
        p_bundler_reject=config.p_bundler_reject,
        p_censor=config.p_censor,
        inclusion_timeout_blocks=config.inclusion_timeout_blocks,
        wait_dist="exponential",
        wait_mean=2.0 # Assume 2s bundler/mempool wait mean
    )
    
    sim_conf = SimConfig(
        n=config.n,
        m=config.m,
        dist=config.dist,
        offline_prob=config.offline_prob,
        timeout_seconds=config.timeout_seconds,
        block_time_seconds=config.block_time_seconds,
        base_fee_wei=int(config.base_fee_gwei * 1e9),
        max_fee_wei=int(config.max_fee_gwei * 1e9),
        max_priority_fee_wei=int(config.max_priority_gwei * 1e9),
        gas_config=gas_conf,
        bundler_config=bundler_conf,
        run_count=config.runs
    )
    
    raw_results = run_simulation(sim_conf)
    
    unified_records = []
    
    for r in raw_results:
        # r is module3 SimulationResult
        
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
            elif "race" in reason_lower:
                fr = FailureReason.NONCE_RACE.value
            elif "bundler" in reason_lower and "reject" in reason_lower:
                # "bundler_rejection" check
                fr = FailureReason.BUNDLER_REJECTION.value
            elif "censor" in reason_lower:
                fr = FailureReason.BUILDER_CENSORSHIP.value
            else:
                fr = FailureReason.OTHER.value
                
        rec = UnifiedMetricsRecord(
            module_name="ERC-4337 AA",
            run_id=r.run_id,
            n=r.n,
            m=r.m,
            time_to_finality_seconds=r.time_to_finality_seconds,
            time_to_finality_blocks=r.time_to_finality_blocks,
            onchain_actions_per_spend=r.onchain_actions_per_spend,
            gas_paid_per_spend_wei=int(r.gas_paid_per_spend_wei),
            failure_reason=fr,
            audit_clarity_artifacts_count=r.audit_clarity_artifacts_count,
            extra_data={
                "bundler_wait": getattr(r, "bundler_wait_seconds", 0),
                "sig_bytes": getattr(r, "onchain_signature_bytes", 0)
            }
        )
        unified_records.append(rec)
        
    return unified_records
