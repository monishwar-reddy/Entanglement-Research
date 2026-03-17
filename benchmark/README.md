
# Entanglement-2 Benchmark Suite

Unified benchmark for 4 multisig modules:
1. Threshold EOA
2. On-chain Contract Multisig
3. ERC-4337 AA Multisig
4. PPC Odd Pair

## Setup

```bash
pip install -r requirements.txt
pip install tabulate
```

## Running the Benchmark

Run all modules with default settings:

```bash
python -m benchmark.cli run --all
```

Run with custom parameters (e.g., 100 runs, 5 signers, threshold 3):

```bash
python -m benchmark.cli run --all --runs 100 --n 5 --m 3
```

Run a specific module (e.g., Module 3):

```bash
python -m benchmark.cli run --module 3
```

## Results

Results are saved to `../results/`:
- `runs_all.csv`: Combined metrics
- `summary.md`: Summary table
- `*.png`: Visualizations
