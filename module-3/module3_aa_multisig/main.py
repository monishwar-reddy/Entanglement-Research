import argparse
import csv
import sys
import numpy as np
import random
from typing import List

from sim import SimConfig, run_simulation, SimulationResult
from metrics import CSV_HEADERS
from gas_model import GasConfig
from bundler import BundlerConfig
from plot import plot_finality_histogram

def main():
    parser = argparse.ArgumentParser(description="Module 3: AA Multisig Simulation")
    
    # Simulation Parameters
    parser.add_argument("--n", type=int, default=5, help="Total signers")
    parser.add_argument("--m", type=int, default=3, help="Required signatures")
    parser.add_argument("--runs", type=int, default=500, help="Number of simulation runs")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--offline", type=float, default=0.1, dest="offline_prob", help="Signer offline probability")
    parser.add_argument("--timeout", type=float, default=2.5, dest="timeout_seconds", help="Quorum collection timeout")
    parser.add_argument("--dist", type=str, default="lognormal", help="Latency distribution (uniform, normal, lognormal, exponential)")
    
    # Blockchain Parameters
    parser.add_argument("--block-time", type=float, default=12.0, dest="block_time_seconds", help="Seconds per block")
    parser.add_argument("--base-fee-gwei", type=float, default=20.0, help="Base fee in Gwei")
    parser.add_argument("--max-fee-gwei", type=float, default=40.0, help="Max fee per gas in Gwei")
    parser.add_argument("--max-priority-gwei", type=float, default=2.0, help="Max priority fee in Gwei")
    
    # Bundler/Network Failure Parameters
    parser.add_argument("--p-nonce-race", type=float, default=0.05, help="Probability of nonce race failure")
    parser.add_argument("--p-bundler-reject", type=float, default=0.05, help="Probability of bundler rejection")
    parser.add_argument("--p-censor", type=float, default=0.05, help="Probability of builder censorship")
    parser.add_argument("--inclusion-timeout-blocks", type=int, default=6, help="Max blocks to wait for inclusion")
    
    # Bundler Wait Parameters
    parser.add_argument("--bundler-wait-dist", type=str, default="exponential", help="Wait time distribution in mempool")
    parser.add_argument("--bundler-wait-mean", type=float, default=6.0, help="Mean wait time in mempool (seconds)")

    args = parser.parse_args()

    # Set seed
    random.seed(args.seed)
    np.random.seed(args.seed)
    
    # Convert Gwei to Wei
    base_fee_wei = int(args.base_fee_gwei * 1e9)
    max_fee_wei = int(args.max_fee_gwei * 1e9)
    max_priority_fee_wei = int(args.max_priority_gwei * 1e9)
    
    # Config Construction
    gas_config = GasConfig() # Use defaults or add args if needed (not requested in prompt CLI example)
    
    bundler_config = BundlerConfig(
        p_nonce_race=args.p_nonce_race,
        p_bundler_reject=args.p_bundler_reject,
        p_censor=args.p_censor,
        inclusion_timeout_blocks=args.inclusion_timeout_blocks,
        wait_dist=args.bundler_wait_dist,
        wait_mean=args.bundler_wait_mean
    )
    
    sim_config = SimConfig(
        n=args.n,
        m=args.m,
        dist=args.dist,
        offline_prob=args.offline_prob,
        timeout_seconds=args.timeout_seconds,
        block_time_seconds=args.block_time_seconds,
        base_fee_wei=base_fee_wei,
        max_fee_wei=max_fee_wei,
        max_priority_fee_wei=max_priority_fee_wei,
        gas_config=gas_config,
        bundler_config=bundler_config,
        run_count=args.runs
    )
    
    print(f"Starting simulation with N={args.n}, M={args.m}, Runs={args.runs}...")
    results = run_simulation(sim_config)
    
    # Save CSV
    csv_file = "runs.csv"
    with open(csv_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=CSV_HEADERS)
        writer.writeheader()
        for r in results:
            writer.writerow(r.to_csv_row())
            
    print(f"Saved results to {csv_file}")
    
    # Calculate Summary Stats
    successes = [r for r in results if r.success]
    failures = [r for r in results if not r.success]
    
    success_rate = len(successes) / len(results) if results else 0
    
    finality_times = [r.time_to_finality_seconds for r in successes]
    gas_spends = [r.gas_paid_per_spend_wei for r in successes] # Gas is 0 for failures mainly
    onchain_actions = [r.onchain_actions_per_spend for r in results] # count all
    
    failure_counts = {}
    for r in failures:
        failure_counts[r.failure_reason] = failure_counts.get(r.failure_reason, 0) + 1
        
    print("\n--- Summary ---")
    print(f"Success Rate: {success_rate:.2%}")
    print("Failure Breakdown:")
    for reason, count in failure_counts.items():
        print(f"  {reason}: {count}")
        
    if finality_times:
        avg_fin = np.mean(finality_times)
        p50_fin = np.percentile(finality_times, 50)
        p90_fin = np.percentile(finality_times, 90)
        p99_fin = np.percentile(finality_times, 99)
        print(f"Time to Finality (Successes): Avg={avg_fin:.2f}s, P50={p50_fin:.2f}s, P90={p90_fin:.2f}s, P99={p99_fin:.2f}s")
    else:
        print("Time to Finality: N/A")
        
    avg_gas = np.mean(gas_spends) if gas_spends else 0
    print(f"Avg Gas Paid (Successes): {avg_gas:.0f} Wei")
    
    avg_actions = np.mean(onchain_actions) if onchain_actions else 0
    print(f"Avg On-chain Actions (All Runs): {avg_actions:.2f}")

    # Plot
    plot_finality_histogram(csv_file, "finality_hist.png")

if __name__ == "__main__":
    main()
