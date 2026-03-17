
import argparse
import pandas as pd
import numpy as np
from sim import run_simulation
from plot import plot_finality_histogram
from metrics import MetricsRecord

def main():
    parser = argparse.ArgumentParser(description="Run Module 2 Multisig Simulation")
    
    # Simulation config
    parser.add_argument("--n", type=int, required=True, help="Number of signers")
    parser.add_argument("--m", type=int, required=True, help="Threshold of signers")
    parser.add_argument("--runs", type=int, required=True, help="Number of simulation runs")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    
    # Signer config
    parser.add_argument("--offline", type=float, required=True, help="Signer offline probability")
    parser.add_argument("--timeout", type=float, required=True, help="Global timeout in seconds")
    parser.add_argument("--dist", type=str, required=True, choices=['uniform', 'normal', 'lognormal'], help="Delay distribution")
    
    # Chain config
    parser.add_argument("--block-time", type=float, required=True, help="Block time in seconds")
    parser.add_argument("--base-fee-gwei", type=float, required=True, help="Base fee in Gwei")
    parser.add_argument("--max-fee-gwei", type=float, required=True, help="Max fee in Gwei")
    parser.add_argument("--max-priority-gwei", type=float, required=True, help="Max priority fee in Gwei")
    
    # Gas config
    parser.add_argument("--approval-gas", type=int, required=True, help="Gas for approval tx")
    parser.add_argument("--execute-gas", type=int, required=True, help="Gas for execute tx")
    
    # Failure/Latency config
    parser.add_argument("--p-nonce-race", type=float, required=True, help="Probability of nonce race failure")
    parser.add_argument("--p-censor", type=float, required=True, help="Probability of block censorship")
    parser.add_argument("--inclusion-timeout-blocks", type=int, required=True, help="Blocks before inclusion fails")

    args = parser.parse_args()
    
    print(f"Running simulation with {args.runs} runs...")
    
    records = run_simulation(
        n=args.n,
        m=args.m,
        dist=args.dist,
        offline_prob=args.offline,
        timeout_seconds=args.timeout,
        block_time_seconds=args.block_time,
        base_fee_gwei=args.base_fee_gwei,
        max_fee_gwei=args.max_fee_gwei,
        max_priority_fee_gwei=args.max_priority_gwei,
        approval_gas=args.approval_gas,
        execute_gas=args.execute_gas,
        p_nonce_race=args.p_nonce_race,
        p_censor=args.p_censor,
        inclusion_timeout_blocks=args.inclusion_timeout_blocks,
        num_runs=args.runs,
        seed=args.seed
    )
    
    # Convert to DataFrame
    df = pd.DataFrame([r.to_csv_dict() for r in records])
    
    # Save CSV
    csv_file = "runs.csv"
    df.to_csv(csv_file, index=False)
    print(f"Saved results to {csv_file}")
    
    # Print Summary
    total_runs = len(df)
    success_runs = df[df['success'] == True]
    success_count = len(success_runs)
    success_rate = (success_count / total_runs) * 100
    
    print("\n--- Summary ---")
    print(f"Success Rate: {success_rate:.2f}% ({success_count}/{total_runs})")
    
    print("Failure Breakdown:")
    failures = df[df['success'] == False]
    if not failures.empty:
        print(failures['failure_reason'].value_counts())
    else:
        print("None")
        
    if not success_runs.empty:
        finality_sec = success_runs['time_to_finality_seconds']
        print(f"Finality Seconds (Success): Avg={finality_sec.mean():.2f}, "
              f"P50={finality_sec.median():.2f}, "
              f"P90={np.percentile(finality_sec, 90):.2f}, "
              f"P99={np.percentile(finality_sec, 99):.2f}")
        
        avg_gas = df['gas_paid_per_spend_wei'].mean() # Calculate over all attempts or successes? usually strictly per attempt
        print(f"Avg Gas per Spend (Wei): {avg_gas:.0f}")
        
        avg_actions = df['onchain_actions_per_spend'].mean()
        print(f"Avg On-chain Actions: {avg_actions:.2f}")
    
    # Generate Plot
    plot_finality_histogram(csv_file, "finality_hist.png")

if __name__ == "__main__":
    main()
