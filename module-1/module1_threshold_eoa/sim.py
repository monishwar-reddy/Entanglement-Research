import csv
import secrets
import random
from typing import Dict, List, Tuple
import numpy as np
from module1_threshold_eoa.protocol import Signer, Coordinator
from module1_threshold_eoa.latency import LatencySampler
from module1_threshold_eoa.config import NetworkConfig, SimulationResult

def simulate_inclusion(
    ready_time: float, 
    config: NetworkConfig, 
    ppc_mode: bool
) -> Tuple[bool, int, float, str]:
    """
    Simulates the network inclusion phase.
    Returns: (is_included, blocks_taken, finality_time, failure_reason)
    """
    # 1. Check for Nonce Race (e.g. conflicting tx mined first)
    if random.random() < config.nonce_race_prob:
        return False, 0, 0.0, "Nonce Race"

    # 2. Check for Builder Censorship (Delay or Drop)
    blocks_delay = 0
    if random.random() < config.censorship_prob:
        # Censored!
        # Simple model: 50% chance they never include it (Fail), 50% they delay it significantly.
        if random.random() < 0.5:
             return False, 0, 0.0, "Builder Censorship (Drop)"
        else:
             blocks_delay = random.randint(5, 50) # Major delay
    else:
        # Normal inclusion: 0 to 1 block delay usually (next block)
        blocks_delay = 1 # Next block

    # Calculate times
    inclusion_time = ready_time + (blocks_delay * config.block_time)
    finality_time = inclusion_time + (config.blocks_to_finality * config.block_time)
    
    return True, blocks_delay, finality_time, "None"


def run_simulation(
    n: int, 
    t: int, 
    runs: int, 
    seed: int, 
    offline_prob: float, 
    timeout: float, 
    dist: str,
    ppc_mode: bool = False,
    output_file: str = "runs.csv"
) -> Dict[str, float]:
    """
    Runs the simulation and returns statistics.
    """
    # Initialize Config (Hardcoded defaults for now, could act as params)
    net_config = NetworkConfig(
        block_time=12.0,
        blocks_to_finality=6,
        base_gas_cost=21000,
        censorship_prob=0.05, # Example 5% censorship
        nonce_race_prob=0.05  # Example 5% race fail
    )
    
    sampler = LatencySampler(dist, seed=seed)
    random.seed(seed)
    
    results: List[SimulationResult] = []
    
    for i in range(runs):
        # 1. Setup Signers
        signers = []
        for pid in range(n):
            secret = secrets.token_bytes(32)
            s = Signer(pid + 1, offline_prob, sampler, secret)
            signers.append(s)
            
        coord = Coordinator(t, timeout)
        tx_digest = secrets.token_bytes(32)
        
        # 2. Run Coordination (Off-Chain)
        participants, ready_time, coord_success = coord.run_round(signers, tx_digest)
        
        # 3. Network Phase (On-Chain)
        sim_res = SimulationResult(
            run_id=i, 
            success=False, 
            mode="ppc_odd" if ppc_mode else "standard",
            time_to_ready=0.0,
            blocks_to_inclusion=0,
            time_to_finality=0.0,
            gas_used=0,
            actions_count=0,
            failure_reason="None",
            audit_artifacts=0
        )

        if not coord_success:
            sim_res.failure_reason = "Coordination Timeout"
            # Coordination assumes failed.
        else:
            sim_res.time_to_ready = ready_time
            
            # Simulate Inclusion
            included, blocks, fin_time, reason = simulate_inclusion(ready_time, net_config, ppc_mode)
            
            if included:
                # Success Main Path
                sim_res.success = True
                sim_res.blocks_to_inclusion = blocks
                sim_res.time_to_finality = fin_time
                sim_res.gas_used = net_config.base_gas_cost
                sim_res.actions_count = 1 # The tx
                sim_res.audit_artifacts = 1 # The sig
            else:
                # Inclusion Failed (Race or Censorship)
                if ppc_mode:
                    # PPC Witness Logic:
                    sim_res.success = True
                    sim_res.failure_reason = f"Witnessed ({reason})"
                    sim_res.gas_used = 0
                    sim_res.actions_count = 1 # Witness tx
                    sim_res.audit_artifacts = 1 # Witness artifact
                    sim_res.blocks_to_inclusion = 0 
                    sim_res.time_to_finality = ready_time 
                else:
                    sim_res.success = False
                    sim_res.failure_reason = reason
        
        results.append(sim_res)

    # Write to CSV
    if results:
        keys = results[0].to_dict().keys()
        with open(output_file, "w", newline='') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in results:
                writer.writerow(r.to_dict())
        
    # Compute Stats
    success_runs = [r for r in results if r.success]
    total_finality = sum(float(r.time_to_finality) for r in success_runs)
    
    stats = {
        "success_rate": len(success_runs) / runs if runs > 0 else 0,
        "avg_finality_time": total_finality / len(success_runs) if success_runs else 0,
        "avg_blocks_inclusion": sum(r.blocks_to_inclusion for r in success_runs) / len(success_runs) if success_runs else 0,
        "avg_gas": sum(r.gas_used for r in success_runs) / len(success_runs) if success_runs else 0,
        "avg_audit_artifacts": sum(r.audit_artifacts for r in success_runs) / len(success_runs) if success_runs else 0,
        "avg_actions": sum(r.actions_count for r in success_runs) / len(success_runs) if success_runs else 0
    }
        
    return stats
