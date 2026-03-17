import argparse
import pandas as pd
import numpy as np
from sim import run_simulation
from metrics import CSV_COLUMNS
from plot import plot_finality_histogram

def main():
    parser = argparse.ArgumentParser(description="Module 4 PPC Odd Simulation")
    parser.add_argument("--runs", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--offline", type=float, default=0.05)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--dist", type=str, default="lognormal")
    parser.add_argument("--block-time", type=float, default=12.0)
    parser.add_argument("--base-fee-gwei", type=float, default=20.0)
    parser.add_argument("--max-fee-gwei", type=float, default=40.0)
    parser.add_argument("--max-priority-gwei", type=float, default=2.0)
    parser.add_argument("--effect-gas", type=int, default=21000)
    parser.add_argument("--p-builder-censor-pair", type=float, default=0.10)
    parser.add_argument("--inclusion-timeout-blocks", type=int, default=10)
    parser.add_argument("--p-nonce-jam", type=float, default=0.05)
    parser.add_argument("--nonce-jam-delay-blocks", type=int, default=2)

    args = parser.parse_args()

    print(f"Running simulation with {args.runs} runs...")
    
    records = run_simulation(
        runs=args.runs,
        seed=args.seed,
        dist=args.dist,
        offline_prob=args.offline,
        timeout_seconds=args.timeout,
        block_time_seconds=args.block_time,
        base_fee_gwei=args.base_fee_gwei,
        max_fee_gwei=args.max_fee_gwei,
        max_priority_gwei=args.max_priority_gwei,
        effect_gas=args.effect_gas,
        p_builder_censor_pair=args.p_builder_censor_pair,
        inclusion_timeout_blocks=args.inclusion_timeout_blocks,
        p_nonce_jam=args.p_nonce_jam,
        nonce_jam_delay_blocks=args.nonce_jam_delay_blocks
    )
    
    # Save to CSV
    df = pd.DataFrame([vars(r) for r in records])
    # Reorder columns to match spec if needed, but vars() dict is usually unordered.
    # explicit ordering
    df = df[CSV_COLUMNS] 
    
    df.to_csv("runs.csv", index=False)
    print("Saved runs.csv")

    # Plot
    plot_finality_histogram("runs.csv", "finality_hist.png")

    # Summary
    success_rate = df['success'].mean()
    print(f"\n--- Summary ---")
    print(f"Success Rate: {success_rate:.2%}")
    
    print("\nFailure Breakdown:")
    print(df[df['success']==False]['failure_reason'].value_counts(normalize=True))
    
    success_df = df[df['success']==True]
    if not success_df.empty:
        print(f"\nTime to Finality (s):")
        print(success_df['time_to_finality_seconds'].describe(percentiles=[0.5, 0.9, 0.99]))
        
        print(f"\nAvg Gas Paid per Spend (wei): {success_df['gas_paid_per_spend_wei'].mean():.0f}")
        print(f"Avg Onchain Actions per Spend: {success_df['onchain_actions_per_spend'].mean():.2f}")
    
    # Censorship % (attempts that failed due to censorship / total submitted)
    # Filter for where bundle was submitted
    submitted_df = df[df['bundle_submitted']==True]
    if not submitted_df.empty:
        censored_count = submitted_df[submitted_df['failure_reason'] == 'builder_censorship'].shape[0]
        censored_pct = censored_count / submitted_df.shape[0]
        print(f"\n% Censored Pairs (of submitted): {censored_pct:.2%}")

    # Nonce Jam % (runs with nonce_race_event=True / total runs)
    jammed_pct = df['nonce_race_event'].mean()
    print(f"% Nonce Jam Events: {jammed_pct:.2%}")

if __name__ == "__main__":
    main()
