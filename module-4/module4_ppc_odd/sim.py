import numpy as np
from typing import List, Dict
import pandas as pd

from metrics import MetricRecord, CSV_COLUMNS
from latency import get_signer_delay, is_offline
from ppc_protocol import SpendAttempt, PPCOddSigner, SharedNonceState
from chain_sim import ChainSimulator
from gas_model import GasModel

def run_simulation(
    runs: int,
    seed: int,
    dist: str,
    offline_prob: float,
    timeout_seconds: float,
    block_time_seconds: float,
    base_fee_gwei: float,
    max_fee_gwei: float,
    max_priority_gwei: float,
    effect_gas: int,
    p_builder_censor_pair: float,
    inclusion_timeout_blocks: int,
    p_nonce_jam: float,
    nonce_jam_delay_blocks: int
) -> List[MetricRecord]:
    
    np.random.seed(seed)
    
    records = []
    
    # Gas model setup (simplified constants for this module)
    # Effective gas price is usually base_fee + priority (capped). 
    # We'll just assume a static effective price for the 'run' or randomize if needed.
    # The prompt asks for base_fee_wei params, effectively we can calculate it.
    effective_gas_price_wei = int((base_fee_gwei + max_priority_gwei) * 1e9) # Simplified
    gas_model = GasModel(effect_gas, effective_gas_price_wei)
    
    # Shared nonce state
    # "Model shared nonce as a single integer shared across attempts."
    current_nonce = 0
    
    for i in range(runs):
        run_id = i
        nonce_used = current_nonce
        
        # 1. Setup Signers
        signer_a = PPCOddSigner("A", offline_prob, dist)
        signer_b = PPCOddSigner("B", offline_prob, dist)
        
        # 2. Spend Attempt / "Ready" phase
        # We start each run at t=0 relative to that run
        attempt = SpendAttempt(run_id, signer_a, signer_b, 0.0)
        
        ready_time = attempt.get_ready_time()
        
        # Metrics init
        success = False
        failure_reason = "None"
        paired_inclusion_block = 0
        finality_time = 0.0
        finality_blocks = 0
        onchain_actions = 0
        gas_paid = 0
        artifacts_count = 0
        witness_included = False
        witness_gas = 0
        nonce_race_event = False
        
        # Check dropout
        if attempt.is_failure_offline():
            success = False
            failure_reason = "signer_dropout_insufficient_quorum"
            # If offline, ready_time is inf
            if ready_time == float('inf'):
                # We need a value for CSV. Let's say timeout if they never show up?
                # Or just keep it large. 
                # Prompt says: "If any offline => failure_reason=signer_dropout_insufficient_quorum"
                # "time_to_finality... OR failure/timeout point."
                # If dropout, we fail immediately (or at detection).
                # Let's say we detect at 0 or timeout.
                # Usually we detect offline after some timeout waiting for them?
                # Or "Offline" means they never come.
                # We'll set finality time to timeout_seconds for failure consistency.
                finality_time = timeout_seconds
            
        elif ready_time > timeout_seconds:
            success = False
            failure_reason = "signer_delay_timeout"
            finality_time = timeout_seconds
            
        else:
            # Both ready!
            # 3. Bundle Submission
            # Submit at ready_time
            chain_sim = ChainSimulator(
                block_time_seconds, 
                p_builder_censor_pair, 
                inclusion_timeout_blocks,
                p_nonce_jam,
                nonce_jam_delay_blocks
            )
            
            # Try to include
            # inclusion result: success, block_height, reason, jammed
            is_included, block_height, reason, jammed = chain_sim.try_include_bundle(ready_time, 0)
            
            nonce_race_event = jammed
            
            if is_included:
                success = True
                paired_inclusion_block = block_height
                # Finality time = block time
                finality_time = block_height * block_time_seconds
                
                # Check for nonce jam causing failure? 
                # Our logic in chain_sim handles delay. If it delayed past timeout, it logic checks that.
                # Reason comes back "success" or "builder_censorship" (timeout).
                # If reason is "builder_censorship", we set failure.
                if reason != "success":
                     # wait, try_include_bundle returns bool is_included. 
                     # if is_included is True, reason is success.
                     pass
                
                # Post-success metrics
                onchain_actions = 2 # Effect + Witness
                gas_paid = gas_model.calculate_gas_cost(True)
                artifacts_count = 2
                witness_included = True
                witness_gas = 0
                
                # Increment nonce
                current_nonce += 1
                
            else:
                success = False
                failure_reason = reason # "builder_censorship"
                # Finality at timeout block
                finality_time = block_height * block_time_seconds

        # Compute integer blocks for finality
        finality_blocks = int(np.ceil(finality_time / block_time_seconds))

        # Record
        record = MetricRecord(
            run_id=run_id,
            module_name="Module 4 PPC Odd",
            dist=dist,
            timeout_seconds=timeout_seconds,
            block_time_seconds=block_time_seconds,
            base_fee_wei=int(base_fee_gwei * 1e9),
            max_fee_wei=int(max_fee_gwei * 1e9),
            max_priority_fee_wei=int(max_priority_gwei * 1e9),
            success=success,
            failure_reason=failure_reason,
            signerA_ready_seconds=signer_a.ready_time if not signer_a.is_offline else -1, # -1 or inf
            signerB_ready_seconds=signer_b.ready_time if not signer_b.is_offline else -1,
            time_to_ready_seconds=ready_time if ready_time != float('inf') else -1,
            bundle_submitted=(success or failure_reason == "builder_censorship"), # Submitted if ready and no timeout
            paired_inclusion_block=paired_inclusion_block,
            time_to_finality_seconds=finality_time,
            time_to_finality_blocks=finality_blocks,
            onchain_actions_per_spend=onchain_actions,
            gas_paid_per_spend_wei=gas_paid,
            audit_clarity_artifacts_count=artifacts_count,
            witness_included=witness_included,
            witness_gas_used=witness_gas,
            shared_nonce=nonce_used,
            nonce_race_event=nonce_race_event
        )
        records.append(record)
        
    return records
