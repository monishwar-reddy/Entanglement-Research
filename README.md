# Entanglement-2 Research & Benchmark Suite

This repository contains research and benchmarking tools for evaluating different multisignature module implementations:

1. **Threshold EOA** (Module 1)
2. **On-chain Contract Multisig** (Module 2)
3. **ERC-4337 AA Multisig** (Module 3)
4. **PPC Odd Pair** (Module 4)

## What We Did

We implemented a unified benchmark suite to evaluate these four distinct approaches to multisignature wallets and compare them across several key metrics:
- **Success Rate**: The percentage of successful transactions.
- **Latency (Finality)**: Time taken to reach finality, measured at 50th, 90th, and 99th percentiles.
- **Gas Costs (wei)**: The average cost of executing the transactions.
- **Failures**: Any errors encountered during the runs.

The project is structured into individual modules (`module-1` through `module-4`), along with a shared `benchmark` directory containing the benchmarking logic (`cli.py`, `runner.py`, `report.py`, etc.). The outputs are stored in the `results/` directory, which includes execution traces, CSV runs, and visual plots.

## Setup & Running the Benchmark

Requirements:
```bash
pip install -r benchmark/requirements.txt
```

Run all modules with default settings:
```bash
python -m benchmark.cli run --all
```

For customized runs (e.g., 100 runs, 5 signers, threshold 3):
```bash
python -m benchmark.cli run --all --runs 100 --n 5 --m 3
```

## Results
A summary of the latest benchmark run can be found in `results/summary.md`.

*Automated repository initialization and code pushing was orchestrated by Antigravity AI.*
