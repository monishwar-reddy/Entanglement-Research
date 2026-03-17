
import argparse
import sys
import os

# Add root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from benchmark.runner import run_benchmark
from benchmark.config import BenchmarkConfig

def main():
    parser = argparse.ArgumentParser(description="Multi-Sig Benchmark Implementation")
    
    # Mode selection
    parser.add_argument("command", choices=["run"], help="Command to execute")
    
    # Run arguments
    parser.add_argument("--all", action="store_true", help="Run all modules")
    parser.add_argument("--module", "-m", type=str, action="append", help="Run specific module ID (1, 2, 3, 4)")
    
    # Config arguments
    parser.add_argument("--n", type=int, default=5, help="Total signers (n)")
    parser.add_argument("--t", "--m", dest="m", type=int, default=3, help="Threshold (m)")
    parser.add_argument("--runs", type=int, default=100, help="Number of runs")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--dist", type=str, default="uniform", choices=["uniform", "normal", "lognormal"], help="Latency distribution")
    parser.add_argument("--offline", dest="offline_prob", type=float, default=0.05, help="Probability of signer offline")
    parser.add_argument("--timeout", dest="timeout_seconds", type=float, default=60.0, help="Coordination timeout seconds")
    
    # Blockchain params
    parser.add_argument("--block-time", dest="block_time_seconds", type=float, default=12.0, help="Block time in seconds")
    parser.add_argument("--base-fee", dest="base_fee_gwei", type=float, default=10.0, help="Base fee in Gwei")
    parser.add_argument("--max-fee", dest="max_fee_gwei", type=float, default=20.0, help="Max fee in Gwei")
    parser.add_argument("--max-priority", dest="max_priority_gwei", type=float, default=2.0, help="Max priority fee in Gwei")
    
    # Failure rates
    parser.add_argument("--p-nonce-race", type=float, default=0.01, help="Probability of nonce race")
    parser.add_argument("--p-censor", type=float, default=0.01, help="Probability of builder censorship")
    parser.add_argument("--p-bundler-reject", type=float, default=0.01, help="Probability of bundler rejection (AA)")
    parser.add_argument("--inclusion-timeout-blocks", type=int, default=50, help="Blocks to wait for inclusion before failing")
    
    # PPC Specific
    parser.add_argument("--ppc-pair-censor", dest="ppc_pair_censor_prob", type=float, default=0.05, help="PPC Pair censorship prob")
    parser.add_argument("--ppc-nonce-jam", dest="ppc_nonce_jam_prob", type=float, default=0.01, help="PPC Nonce jamming prob")
    parser.add_argument("--ppc-nonce-jam-delay-blocks", type=int, default=5, help="Blocks delay if nonce jammed")

    args = parser.parse_args()
    
    if args.command == "run":
        # Build config
        config = BenchmarkConfig(
            n=args.n,
            m=args.m,
            runs=args.runs,
            seed=args.seed,
            dist=args.dist,
            offline_prob=args.offline_prob,
            timeout_seconds=args.timeout_seconds,
            block_time_seconds=args.block_time_seconds,
            base_fee_gwei=args.base_fee_gwei,
            max_fee_gwei=args.max_fee_gwei,
            max_priority_gwei=args.max_priority_gwei,
            p_nonce_race=args.p_nonce_race,
            p_censor=args.p_censor,
            p_bundler_reject=args.p_bundler_reject,
            inclusion_timeout_blocks=args.inclusion_timeout_blocks,
            ppc_pair_censor_prob=args.ppc_pair_censor_prob,
            ppc_nonce_jam_prob=args.ppc_nonce_jam_prob,
            ppc_nonce_jam_delay_blocks=args.ppc_nonce_jam_delay_blocks
        )
        
        modules = []
        if args.all:
            modules = ["1", "2", "3", "4"]
        elif args.module:
            modules = args.module
        else:
            # Default to all if nothing specified? Or fail?
            # Prompt: "python -m benchmark.cli run --all"
            # Let's default to all if no module specified? Or just print help.
            # I'll default to help if no module specified
            if not modules:
                print("Please specify --all or --module ID")
                return

        # Run
        # Need to fix import in runner.py used above?
        # I imported RunBenchmark but file is run_benchmark?
        # Check runner.py content
        from benchmark.runner import run_benchmark
        run_benchmark(config, modules)

if __name__ == "__main__":
    main()
