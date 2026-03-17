
import numpy as np
from typing import List, Tuple
from chain_sim import ChainParams, BlockSimulator
from latency import sample_latency, check_offline

def run_single_attempt(
    n: int, 
    m: int, 
    dist: str, 
    offline_prob: float,
    timeout_seconds: float,
    block_simulator: BlockSimulator,
    p_nonce_race: float,
    rng: np.random.Generator
):
    """
    Simulates a single multisig spend attempt.
    Returns a dictionary of raw results to be processed into MetricsRecord.
    """
    
    # 1. Signer Phase
    is_online = check_offline(n, offline_prob, rng)
    num_online = int(np.sum(is_online))
    
    delays = sample_latency(n, dist, rng) # We sample for all, but only use online
    
    submission_times = []
    approvals_mined_times = []
    
    # Process only online signers
    for i in range(n):
        if not is_online[i]:
            continue
            
        delay = delays[i]
        
        # If delay already exceeds timeout, signer doesn't submit in time?
        # The prompt says: "Signers have delays/offline probability; they broadcast approval tx after delay."
        # And "time_to_finality... OR until timeout"
        # Let's assume they broadcast if delay < timeout? Or they broadcast anyway and we fail later?
        # "signer_delay_timeout (not enough approvals before timeout_seconds)"
        # This implies we check the timeout against the approval times.
        
        submission_times.append(delay)
        
        # Approval Tx Inclusion
        # "inclusion delay in blocks"
        inc_delay_blocks = block_simulator.get_inclusion_delay()
        
        # Check censorship/timeout for inclusion
        # "if censored beyond inclusion_timeout_blocks => approval considered not mined"
        # We also need to check if the total time exceeds the global timeout?
        # The prompt distinguishes "signer_delay_timeout" vs "builder_censorship".
        # Let's track mined time.
        
        if inc_delay_blocks > block_simulator.params.inclusion_timeout_blocks:
            # Censored/Timed out inclusion
            continue
            
        # Time when approval is mined
        # It's submitted at 'delay'. Included after 'inc_delay_blocks'.
        # mined_time = delay + inc_delay_blocks * block_time
        # (Simplified model where block boundaries align or we just add the duration)
        mined_time = delay + (inc_delay_blocks * block_simulator.params.block_time_seconds)
        
        # If mined_time > global timeout, does it count?
        # "signer_delay_timeout (not enough approvals before timeout_seconds)" usually refers to gathering signatures.
        # But here approvals are on-chain.
        # Let's collect all mined approvals, then check logic.
        approvals_mined_times.append(mined_time)

    submission_times.sort()
    approvals_mined_times.sort()
    
    approvals_submitted_count = len(submission_times)
    approvals_mined_count = len(approvals_mined_times)
    
    # Determine Success/Failure
    
    # 2. Check Conditions
    
    # Metric: time_to_ready_seconds
    # "max delay among approvals that were submitted (or time until timeout)"
    # This likely effectively means the timestamp of the last approval that *would* have been needed, or just the max of all submitted?
    # Let's take max(submission_times) if any exist, else timeout.
    if approvals_submitted_count > 0:
        time_to_ready_seconds = max(submission_times)
    else:
        time_to_ready_seconds = timeout_seconds
        
    # Check 1: Did we get M approvals mined?
    if approvals_mined_count < m:
        # Why did we fail?
        # 1. Not enough online signers?
        if num_online < m:
            return {
                "success": False,
                "reason": "signer_dropout_insufficient_quorum",
                "approvals_mined": approvals_mined_count,
                "approvals_submitted": approvals_submitted_count,
                "participants": num_online,
                "time_to_ready": time_to_ready_seconds,
                "finality_time": timeout_seconds, # Failed at timeout
                "execute_submitted": False,
                "execute_mined": False,
                "execute_wait_blocks": 0
            }
        
        # 2. Approvals mined too slowly or signers too slow?
        # The prompt says "signer_delay_timeout (not enough approvals before timeout_seconds)"
        # We need to see if we reached M within timeout_seconds?
        # Let's assume if we haven't reached M by timeout_seconds, it's a signer_delay_timeout.
        # But we also have "builder_censorship" for approvals.
        # If we had enough submissions but they were censored (not mined), that's censorship?
        # Prompt: "if censored beyond inclusion_timeout_blocks => approval considered not mined"
        # If we have < M mined, and we had >= M submitted, did they time out due to inclusion or due to slow signing?
        # It's ambiguous. Let's classify:
        # If we have >= M submissions but < M mined => likely censorship (or they finished after timeout?)
        # Let's look at the "failure tracking" section in prompt:
        # - signer_delay_timeout: not enough approvals before timeout_seconds
        # - builder_censorship: (specific definition for execute tx, but also says "Model censorship... for each approval tx")
        
        # Priority:
        # If (approvals_mined < M):
        #   If (count of approvals that WOULD have been mined if not censored >= M):
        #      maybe builder_censorship?
        #   Else:
        #      signer_delay_timeout? (Signers were too slow or offline)
        
        return {
            "success": False,
            "reason": "signer_delay_timeout", # Generic "couldn't get approvals in time"
            "approvals_mined": approvals_mined_count,
            "approvals_submitted": approvals_submitted_count,
            "participants": num_online,
            "time_to_ready": time_to_ready_seconds,
            "finality_time": timeout_seconds,
            "execute_submitted": False,
                "execute_mined": False,
            "execute_wait_blocks": 0
        }

    # If we are here, we have >= M approvals mined.
    # The time we become "executable" is the time the M-th approval is mined.
    mth_approval_time = approvals_mined_times[m-1]
    
    # Check if M-th approval happened after global timeout?
    if mth_approval_time > timeout_seconds:
         return {
            "success": False,
            "reason": "signer_delay_timeout",
            "approvals_mined": approvals_mined_count, # Report actual mined count even if late
            "approvals_submitted": approvals_submitted_count,
            "participants": num_online,
            "time_to_ready": time_to_ready_seconds,
            "finality_time": timeout_seconds,
            "execute_submitted": False,
            "execute_mined": False,
            "execute_wait_blocks": 0
        }

    # 3. Execution Phase
    # "Once M approvals are mined, an execute tx is broadcast"
    execute_broadcast_time = mth_approval_time
    
    # Execute inclusion
    exec_delay_blocks = block_simulator.get_inclusion_delay()
    
    if exec_delay_blocks > block_simulator.params.inclusion_timeout_blocks:
        # Failed execution due to censorship
        return {
            "success": False,
            "reason": "builder_censorship",
            "approvals_mined": approvals_mined_count,
            "approvals_submitted": approvals_submitted_count,
            "participants": num_online,
            "time_to_ready": time_to_ready_seconds,
            "finality_time": timeout_seconds, # or execution time? Protocol failed.
            "execute_submitted": True,
            "execute_mined": False,
            "execute_wait_blocks": 0   
        }
    
    execute_mined_time = execute_broadcast_time + (exec_delay_blocks * block_simulator.params.block_time_seconds)
    
    # Nonce Race
    # "Apply p_nonce_race after approvals mined but before execute inclusion"
    if rng.random() < p_nonce_race:
        return {
            "success": False,
            "reason": "nonce_race",
            "approvals_mined": approvals_mined_count,
            "approvals_submitted": approvals_submitted_count,
            "participants": num_online,
            "time_to_ready": time_to_ready_seconds,
            "finality_time": execute_mined_time, # It "finished" but failed
            "execute_submitted": True,
            "execute_mined": False, # Effectively not ours
            "execute_wait_blocks": exec_delay_blocks
        }

    # Success!
    return {
        "success": True,
        "reason": "",
        "approvals_mined": approvals_mined_count,
        "approvals_submitted": approvals_submitted_count,
        "participants": num_online,
        "time_to_ready": time_to_ready_seconds,
        "finality_time": execute_mined_time,
        "execute_submitted": True,
        "execute_mined": True,
        "execute_wait_blocks": exec_delay_blocks
    }
