import random
from dataclasses import dataclass
from typing import List, Optional
import math

from metrics import SimulationResult
from signers import Signer, collect_signatures
from userop import UserOperation
from bundler import BundlerConfig, simulate_bundler_wait_and_inclusion
from gas_model import GasConfig, calculate_gas_needed, calculate_gas_cost_wei

@dataclass
class SimConfig:
    n: int
    m: int
    dist: str
    offline_prob: float
    timeout_seconds: float
    block_time_seconds: float
    base_fee_wei: int
    max_fee_wei: int
    max_priority_fee_wei: int
    gas_config: GasConfig
    bundler_config: BundlerConfig
    run_count: int

def run_simulation(config: SimConfig) -> List[SimulationResult]:
    results = []
    
    # Pre-create signers
    signers = [Signer(i, config.dist, config.offline_prob) for i in range(config.n)]

    for i in range(config.run_count):
        # 1. Signing Phase
        success_sign, time_ready, participant_ids, reason_sign = collect_signatures(
            signers, config.m, config.timeout_seconds
        )
        
        # Default metric values
        time_finality_sec = 0.0
        time_finality_blocks = 0
        onchain_actions = 0
        gas_paid = 0
        audit_artifacts = 0
        sig_bytes = 0
        
        failure_reason = reason_sign if not success_sign else "success" # temp success, check bundler next
        
        bundler_wait = 0.0
        inclusion_blocks = 0
        
        if success_sign:
            # Construct UserOp (mock)
            # Gas calculation happens regardless of success if submitted
            # But we only pay gas if execution attempts (handleOps) are included
            # Prompt: "if fail before submission: 0" actions.
            
            # 2. Submission Phase
            # We have a UserOp ready. Now submit to mempool.
            # Simulate Bundler/Network
            # Check nonce race, bundler reject, censorship
            
            # Nonce race happens - does it count as onchain action?
            # Prompt: "p_nonce_race: ... (if occurs after submission, onchain_actions=1)"
            # Let's assume nonce race primarily means another tx got in first.
            # We check the bundler simulation.
            
            # Custom simulation call
            # We need to pass the time_ready to bundler? No, just wait and delays.
            
            # Bundler logic
            # Use our custom function
            # To match the implementation in bundler.py, we need to adapt slightly
            # We implemented simulate_bundler_wait_and_inclusion there.
            
            # But wait, nonce_race logic is slightly tricky.
            # Prompt: "p_nonce_race... if occurs after submission, onchain_actions=1"
            # This implies the user op was broadcast but conflicted.
            
            # Let's handle bundler return
            # (Function is already imported at top level)

            
            # bundler.py signature: (config, time_ready, block_time) -> (success, reason, wait, delay_blocks)
            # Wait, the prompt definition in bundler.py I wrote takes args.
            
            # Actually, I'll direct call it.
            # We need to reconstruct the config object or pass dict?
            # I passed BundlerConfig in SimConfig.
            
            # Need to adapt bundler.py call
            bundler_params = config.bundler_config
            
            # Check simulate call
            # Wait, I implemented it in bundler.py to take (config, time_to_ready, block_time)
            # Let's double check signature in step 31
            # "def simulate_bundler_wait_and_inclusion(config: BundlerConfig, time_to_ready: float, block_time: float) -> tuple:"
            # Yes.
            
            b_success, b_reason, b_wait, b_delay_blocks = simulate_bundler_wait_and_inclusion(
                bundler_params, time_ready, config.block_time_seconds
            )
            
            bundler_wait = b_wait
            inclusion_blocks = b_delay_blocks
            
            if not b_success:
                failure_reason = b_reason
                # Map failure to onchain actions
                # Prompt: "if submitted but never included: 1"
                # nonce_race: "onchain_actions=1"
                # bundler_rejection: "onchain_actions=1"
                # censorship: "submitted but never included" implies 1?
                # Yes, builder censorship typically means it was valid but ignored? 
                # Or dropped? 1 seems appropriate if it hit the mempool.
                onchain_actions = 1
                audit_artifacts = 1
                
                # Gas paid?
                # "gas_paid_per_spend_wei: ... Must include ... UserOp validation gas ... execution gas"
                # If failed, usually 0 gas paid by US (unless it reverted onchain).
                # But if nonce race, maybe we paid nothing?
                # Prompt doesn't explicitly say "gas=0 on fail".
                # It says "fees should be based on tx params... since handleOps is a tx".
                # If transaction didn't land/finalize (was dropped/replaced), gas paid is 0.
                # If it reverted on-chain, gas is paid.
                # "nonce_race" -> replaced -> 0 gas?
                # "bundler_rejection" -> off-chain -> 0 gas?
                # "builder_censorship" -> never included -> 0 gas?
                # Let's assume 0 gas for failures that prevent inclusion in a block.
                # "handleOps tx that includes it" -> if not included, no handleOps, no gas.
                gas_paid = 0
                
                # Time to finality on fail?
                # "time_to_finality_seconds to the time spent until failure"
                # If nonce race or reject, immediate failure after submission? 
                # Or maybe after some check?
                # Let's assume negligible time for reject/race after ready, or just small constant
                # If censorship (timeout), it waits full timeout period.
                if failure_reason == "builder_censorship":
                    time_finality_sec = time_ready + bundler_wait + (config.bundler_config.inclusion_timeout_blocks * config.block_time_seconds)
                else:
                    time_finality_sec = time_ready + bundler_wait
                
                time_finality_blocks = math.ceil(time_finality_sec / config.block_time_seconds)
                
            else:
                # Success
                # Finality
                time_finality_sec = time_ready + bundler_wait + (inclusion_blocks * config.block_time_seconds)
                time_finality_blocks = math.ceil(time_finality_sec / config.block_time_seconds)
                
                onchain_actions = 2 # UserOp + HandleOps
                audit_artifacts = 2
                
                # Gas Calculation
                # Only calculated on success (since it landed)
                gas_units = calculate_gas_needed(config.gas_config, config.m)
                
                # effective gas price
                # effective_priority = min(max_priority, max_fee - base_fee)
                # effective_fee = base_fee + effective_priority
                # The prompt has a simpler formula or implies EIP-1559 standard
                # "effective_gas_price = min(maxFeePerGas, baseFeePerGas + maxPriorityFeePerGas)"
                # My gas_model.py implements this (assuming passed max_fee > base_fee)
                
                # Cost
                # Calculate strictly
                cost_wei = calculate_gas_cost_wei(
                    gas_units, 
                    config.base_fee_wei, 
                    config.max_fee_wei, 
                    config.max_priority_fee_wei
                )
                gas_paid = cost_wei
                
                # Signature size
                # M signatures (aggregated or list)
                # userop.py has helper
                mock_op = UserOperation(sender="0x...", nonce=0, call_data="0x", signatures=participant_ids)
                sig_bytes = mock_op.get_signature_bytes()
        
        else:
            # Failed signing phase (timeout / dropout)
            # Result: Fail pre-submission
            onchain_actions = 0
            audit_artifacts = 0
            gas_paid = 0
            time_finality_sec = time_ready # Time spent waiting until timeout/dropout
            time_finality_blocks = math.ceil(time_finality_sec / config.block_time_seconds)
            sig_bytes = 0

        # Construct Result
        res = SimulationResult(
            run_id=i,
            module_name="Module 3: AA Multisig",
            n=config.n,
            m=config.m,
            dist=config.dist,
            offline_prob=config.offline_prob,
            timeout_seconds=config.timeout_seconds,
            block_time_seconds=config.block_time_seconds,
            base_fee_wei=config.base_fee_wei,
            max_fee_wei=config.max_fee_wei,
            max_priority_fee_wei=config.max_priority_fee_wei,
            success=(failure_reason == "success"),
            failure_reason=failure_reason,
            participants=str(participant_ids) if success_sign else "[]",
            approvals_count=len(participant_ids) if success_sign else 0, # Note: if dropout, might be < M
            time_to_ready_seconds=time_ready,
            bundler_wait_seconds=bundler_wait,
            inclusion_delay_blocks=inclusion_blocks,
            time_to_finality_seconds=time_finality_sec,
            time_to_finality_blocks=time_finality_blocks,
            onchain_actions_per_spend=onchain_actions,
            gas_paid_per_spend_wei=gas_paid,
            audit_clarity_artifacts_count=audit_artifacts,
            onchain_signature_bytes=sig_bytes
        )
        results.append(res)
        
    return results

