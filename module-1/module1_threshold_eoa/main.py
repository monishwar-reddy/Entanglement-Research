import argparse
import sys
import os
import secrets

# Ensure the module can be imported when running from within the folder
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from module1_threshold_eoa.sim import run_simulation
from module1_threshold_eoa.plot import plot_results
from module1_threshold_eoa.eth_tx import create_and_sign_tx

def main():
    parser = argparse.ArgumentParser(description="Module 1: Threshold EOA Simulation (Pro Features)")
    
    # Simulation Parameters
    parser.add_argument("--n", type=int, default=5, help="Total number of signers (N)")
    parser.add_argument("--t", type=int, default=3, help="Threshold required (t)")
    parser.add_argument("--runs", type=int, default=200, help="Number of simulation runs")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducibility")
    parser.add_argument("--offline", type=float, default=0.1, help="Probability of a signer being offline [0.0, 1.0]")
    parser.add_argument("--timeout", type=float, default=2.5, help="Coordinator timeout in seconds")
    parser.add_argument("--dist", type=str, default="lognormal", choices=["uniform", "normal", "lognormal"], 
                        help="Latency distribution type")
    
    # New Features
    parser.add_argument("--ppc-odd", action="store_true", help="Enable PPC Odd Mode (Witness on failure)")

    args = parser.parse_args()

    # 1. Run Simulation
    mode_str = "PPC Odd Mode" if args.ppc_odd else "Standard EOA Mode"
    print(f"\n[Simulation] Starting {mode_str} with N={args.n}, t={args.t}, Runs={args.runs}, Dist={args.dist}")
    csv_file = os.path.join(current_dir, "runs.csv")
    
    stats = run_simulation(
        n=args.n, 
        t=args.t, 
        runs=args.runs, 
        seed=args.seed, 
        offline_prob=args.offline, 
        timeout=args.timeout, 
        dist=args.dist,
        ppc_mode=args.ppc_odd,
        output_file=csv_file
    )
    
    # 2. Results Output
    print("-" * 50)
    print(f"RESULTS ({mode_str})")
    print("-" * 50)
    print(f"Success Rate            : {stats['success_rate']*100:.2f}%")
    print(f"Avg Time to Finality    : {stats['avg_finality_time']:.4f} s")
    print(f"Avg Blocks to Inclusion : {stats['avg_blocks_inclusion']:.2f} blocks")
    print(f"Avg Gas per Spend       : {stats['avg_gas']:.0f} gas")
    print(f"Avg Actions per Spend   : {stats['avg_actions']:.2f}")
    print(f"Audit Clarity (Artifacts): {stats['avg_audit_artifacts']:.2f}")
    print("-" * 50)

    # 3. Plotting
    png_file = os.path.join(current_dir, "time_to_ready_hist.png")
    # Note: plot_results might need update if CSV headers changed significantly, 
    # but currently assumes 'time_to_ready' is key
    plot_results(csv_file, png_file)
    print(f"\n[Plot] Histogram saved to: {os.path.basename(png_file)}")

    # 4. Transaction Demo
    print("\n[On-Chain Demo] Producing Threshold EOA Transaction...")
    group_private_key = "0x" + secrets.token_hex(32)
    signed_hex, tx_hash = create_and_sign_tx(group_private_key)
    
    print(f"Group Public Address (derived): [Standard Ethereum EOA Address]")
    print(f"Resulting Single Signature Tx Hash: {tx_hash}")
    print(f"Signed Raw Tx (Hex):")
    print(signed_hex[:60] + "...")
    print("-" * 50)

if __name__ == "__main__":
    main()
