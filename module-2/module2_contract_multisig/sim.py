
import numpy as np
import pandas as pd
from typing import List, Dict, Any

from metrics import MetricsRecord
from chain_sim import ChainParams, BlockSimulator
from gas_model import GasConfig, calculate_gas_costs
from multisig_sim import run_single_attempt

def run_simulation(
    n: int,
    m: int,
    dist: str,
    offline_prob: float,
    timeout_seconds: float,
    block_time_seconds: float,
    base_fee_gwei: float,
    max_fee_gwei: float,
    max_priority_fee_gwei: float,
    approval_gas: int,
    execute_gas: int,
    p_nonce_race: float,
    p_censor: float,
    inclusion_timeout_blocks: int,
    num_runs: int,
    seed: int
) -> List[MetricsRecord]:
    
    rng = np.random.Generator(np.random.PCG64(seed))
    
    chain_params = ChainParams(
        block_time_seconds=block_time_seconds,
        base_fee_gwei=base_fee_gwei,
        max_fee_gwei=max_fee_gwei,
        max_priority_fee_gwei=max_priority_fee_gwei,
        p_censor=p_censor,
        inclusion_timeout_blocks=inclusion_timeout_blocks
    )
    
    gas_config = GasConfig(approval_gas=approval_gas, execute_gas=execute_gas)
    block_sim = BlockSimulator(chain_params, rng)
    
    results = []
    
    for run_id in range(num_runs):
        # Run logic
        # Note: We pass rng to keep deterministic behavior across runs
        outcome = run_single_attempt(
            n=n, m=m, dist=dist, offline_prob=offline_prob,
            timeout_seconds=timeout_seconds,
            block_simulator=block_sim,
            p_nonce_race=p_nonce_race,
            rng=rng
        )
        
        # Calculate derived metrics
        
        # time_to_finality
        # If success, use finality_time from outcome (execute mined time)
        # If fail, use 'time until timeout/failure point'
        # The prompt says: "Finality = execute tx inclusion (success) OR timeout/failure point."
        # If we failed due to nonce race, finality_time is when execute finished (failed).
        # If we failed due to censorship, finality_time is timeout.
        # Check outcome logic in multisig_sim.py - I tried to return appropriate times.
        # But let's verify.
        
        finality_time = outcome.get("finality_time", timeout_seconds)
        if finality_time > timeout_seconds:
            finality_time = timeout_seconds # Cap at timeout for metrics if generic failure?
            # Actually prompt says "OR until timeout/failure point".
            # If execute mined at T > timeout, is that success or failure?
            # Usually strict timeout.
        
        success = outcome["success"]
        failure_reason = outcome["reason"]
        
        # On-chain actions
        # "approvals submitted: up to N... +1 execute tx attempt (if M approvals mined)"
        # "if fail before any tx: 0"
        approvals_sub = outcome["approvals_submitted"]
        execute_sub = 1 if outcome.get("execute_submitted", False) else 0
        
        # Logic:
        # if approvals submitted but M never mined: count approvals submitted
        # if execute submitted: approvals_submitted + 1
        # This matches approvals_sub + execute_sub exactly (assuming execute only if M mined).
        onchain_actions = approvals_sub + execute_sub
        
        # Gas Paid
        # "total_gas = approvals_mined*approval_tx_gas + execute_mined*execute_tx_gas"
        # We pay gas only for mined txs.
        # What about failed execute tx (revert)?
        # Prompt: "execute tx inclusion (success) OR timeout/failure point"
        # Usually gas is paid for included txs even if they fail logic (revert), but here failures are mostly "censorship" (not included) or "nonce race" (included but invalid state?).
        # "Model as 'execute nonce race / state race': another execute consumes the approval set first... after M approvals mined."
        # If nonce race happens, does our execute tx land?
        # Usually if "another execute consumes", our tx might fail/revert or be dropped.
        # If dropped (replaced), we pay nothing. If reverted, we pay gas.
        # Prompt says: "invalidates -> failure_reason=nonce_race".
        # Let's assume conservatively we pay generic gas for execute attempt if it was submitted but failed due to race?
        # OR assume strictly "mined" count.
        # The gas formula says: "total_gas = approvals_mined*approval_tx_gas + execute_mined*execute_tx_gas".
        # So I should use `execute_mined` flag. Sim logic sets `execute_mined=False` for nonce race/censorship.
        # Wait, usually for nonce race, someone ELSE paid gas. We didn't pay for success.
        # But if *we* submitted and failed, did we pay?
        # Let's stick to strict `execute_mined` from outcome. If `execute_mined` is false, cost is 0 for that part.
        
        approvals_mined = outcome["approvals_mined"]
        exec_mined = outcome["execute_mined"]
        
        # Calculate effective gas price
        eff_gas_price = block_sim.get_effective_gas_price_wei()
        gas_paid = calculate_gas_costs(approvals_mined, exec_mined, gas_config, eff_gas_price)
        
        # Audit Clarity
        # "success: M + 1"
        # "approvals mined < M and fail: approvals_mined"
        # "no tx: 0"
        # This logic essentially is `approvals_mined + (1 if success else 0)`.
        # Wait, if execute mined (success), we have M+1.
        # If approvals < M, we have `approvals_mined`.
        # What if M approvals mined, but execute failed (censorship)?
        # Then we have M artifacts.
        # So essentially `approvals_mined + (1 if execute_mined else 0)`?
        # Prompt says: "success: M + 1". "approvals mined < M and fail: approvals_mined".
        # It doesn't explicitly cover "M mined, execute failed".
        # But "On-chain approvals are explicit: need M approval tx receipts/logs + execute tx".
        # So if execute fails, we don't have the execute tx artifact (or it's a failed one).
        # Let's assume `approvals_mined + (1 if execute_mined else 0)`.
        # Wait, if `nonce_race` happens, does execute get mined? outcome says `execute_mined=False`.
        
        audit_refs = approvals_mined
        if success:
            audit_refs += 1
            
        # Time to finality blocks
        tt_fin_blocks = block_sim.seconds_to_blocks(finality_time)
        
        rec = MetricsRecord(
            run_id=run_id,
            module_name="Module 2",
            n=n, m=m, dist=dist, offline_prob=offline_prob,
            timeout_seconds=timeout_seconds,
            block_time_seconds=block_time_seconds,
            base_fee_wei=int(base_fee_gwei*1e9),
            max_fee_wei=int(max_fee_gwei*1e9),
            max_priority_fee_wei=int(max_priority_fee_gwei*1e9),
            success=success,
            failure_reason=failure_reason if not success else "None",
            participants=outcome["participants"],
            approvals_count=approvals_sub, # "approvals_count" in CSV usually means submitted
            time_to_ready_seconds=outcome["time_to_ready"],
            approvals_mined_count=approvals_mined,
            execute_submitted=outcome.get("execute_submitted", False),
            execute_mined=exec_mined,
            execute_wait_blocks=outcome.get("execute_wait_blocks", 0),
            time_to_finality_seconds=finality_time,
            time_to_finality_blocks=tt_fin_blocks,
            onchain_actions_per_spend=onchain_actions,
            gas_paid_per_spend_wei=gas_paid,
            audit_clarity_artifacts_count=audit_refs
        )
        results.append(rec)
        
    return results
