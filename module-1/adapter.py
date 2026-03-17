
import sys
import os
import random
import secrets
from typing import List, Dict, Any

# Ensure we can import from the inner package
sys.path.append(os.path.dirname(__file__))

try:
    from module1_threshold_eoa.protocol import Signer, Coordinator
    from module1_threshold_eoa.latency import LatencySampler
    from module1_threshold_eoa.config import NetworkConfig
    # We might reuse simulate_inclusion from sim.py if it's importable
    from module1_threshold_eoa.sim import simulate_inclusion
except ImportError:
    # If run from root without path adjustment failing, try relative?
    # No, the sys.path append should handle it.
    pass

from benchmark.config import BenchmarkConfig
from benchmark.metrics import MetricsRecord, FailureReason

def run_module(config: BenchmarkConfig) -> List[MetricsRecord]:
    # Map BenchmarkConfig to NetworkConfig
    net_config = NetworkConfig(
        block_time=config.block_time_seconds,
        blocks_to_finality=6, # Default
        base_gas_cost=21000, # EOA standard
        censorship_prob=config.p_censor,
        nonce_race_prob=config.p_nonce_race
    )

    sampler = LatencySampler(config.dist, seed=config.seed)
    random.seed(config.seed)
    
    records = []
    
    for i in range(config.runs):
        # 1. Setup Signers
        signers = []
        for pid in range(config.n):
            secret = secrets.token_bytes(32)
            s = Signer(pid + 1, config.offline_prob, sampler, secret)
            signers.append(s)
            
        coord = Coordinator(config.m, config.timeout_seconds)
        tx_digest = secrets.token_bytes(32)
        
        # 2. Run Coordination (Off-Chain)
        participants, ready_time, coord_success = coord.run_round(signers, tx_digest)
        
        # Default metrics
        time_fin_sec = 0.0
        time_fin_blocks = 0
        actions = 0
        gas = 0
        artifacts = 0
        reason = FailureReason.OK.value
        
        if not coord_success:
            # Determine if it was timeout or offline
            # coord.run_round returns False if ready_time > timeout or not enough sigs
            # If not enough sigs (due to offline), it's DROPOUT
            # If enough sigs but too slow, it's TIMEOUT
            if len(participants) < config.m:
                reason = FailureReason.SIGNER_DROPOUT_INSUFFICIENT_QUORUM.value
            else:
                 reason = FailureReason.SIGNER_DELAY_TIMEOUT.value
            
            # Penalties / Time
            time_fin_sec = config.timeout_seconds
            time_fin_blocks = int(time_fin_sec / config.block_time_seconds) + 1
            
        else:
            # 3. Network Phase (On-Chain)
            # Use module1's simulate_inclusion
            # It returns: (is_included, blocks_taken, finality_time, fail_reason_str)
            included, blocks, fin_time, fail_str = simulate_inclusion(ready_time, net_config, ppc_mode=False)
            
            if included:
                time_fin_sec = fin_time
                time_fin_blocks = int(fin_time / config.block_time_seconds)
                actions = 1
                gas = net_config.base_gas_cost # 21000
                artifacts = 1
                reason = FailureReason.OK.value
            else:
                # Map failure string to Enum
                # fail_str from sim.py: "Nonce Race", "Builder Censorship (Drop)"
                if "Nonce Race" in fail_str:
                    reason = FailureReason.NONCE_RACE.value
                elif "Censorship" in fail_str:
                    reason = FailureReason.BUILDER_CENSORSHIP.value
                else:
                    reason = FailureReason.OTHER.value
                
                # Failed inclusion means no gas paid (usually), or stuck?
                # EOA tx not included = 0 gas.
                gas = 0
                actions = 0 # Not included
                artifacts = 0 # Not included
                
                # Finality time?
                # sim.py returns 0.0 for fail?
                # If dropped/censored, strictly it never finalizes. 
                # Benchmarks usually set it to timeout or large value.
                # sim.py: "finality_time = inclusion_time + ..." but if fail, returns 0.0
                # Let's use timeout + overhead
                time_fin_sec = ready_time + (config.inclusion_timeout_blocks * config.block_time_seconds)
                time_fin_blocks = int(time_fin_sec / config.block_time_seconds)

        rec = MetricsRecord(
            module_name="Threshold EOA",
            run_id=i,
            n=config.n,
            m=config.m,
            time_to_finality_seconds=time_fin_sec,
            time_to_finality_blocks=time_fin_blocks,
            onchain_actions_per_spend=actions,
            gas_paid_per_spend_wei=gas * int(config.base_fee_gwei * 1e9), # Approximate wei cost
            failure_reason=reason,
            audit_clarity_artifacts_count=artifacts,
            extra_data={
                "participants_count": len(participants),
                "dist": config.dist
            }
        )
        records.append(rec)

    return records
