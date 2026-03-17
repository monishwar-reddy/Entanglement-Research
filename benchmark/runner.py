
import os
import importlib.util
import sys
from typing import List, Dict, Any
import pandas as pd
from benchmark.config import BenchmarkConfig
from benchmark.metrics import MetricsRecord
from benchmark.io import save_records, load_records
from benchmark.report import generate_summary_table
from benchmark.plots import (
    plot_finality_histograms, 
    plot_comparison_finality, 
    plot_comparison_gas, 
    plot_comparison_failures
)

MODULE_MAP = {
    "1": ("d:/entanglement-2/module-1/adapter.py", "Threshold EOA"),
    "2": ("d:/entanglement-2/module-2/adapter.py", "Contract Multisig"),
    "3": ("d:/entanglement-2/module-3/adapter.py", "ERC-4337 AA"),
    "4": ("d:/entanglement-2/module-4/adapter.py", "PPC Odd Pair"),
}

def load_adapter(module_id: str):
    path, name = MODULE_MAP.get(module_id, (None, None))
    if not path:
        raise ValueError(f"Unknown module ID: {module_id}")
    
    spec = importlib.util.spec_from_file_location(f"module_{module_id}_adapter", path)
    if not spec or not spec.loader:
        raise ImportError(f"Could not load adapter for module {module_id} from {path}")
    
    module = importlib.util.module_from_spec(spec)
    sys.modules[f"module_{module_id}_adapter"] = module
    spec.loader.exec_module(module)
    return module

def run_benchmark(config: BenchmarkConfig, modules_to_run: List[str] = None):
    if not modules_to_run:
        modules_to_run = list(MODULE_MAP.keys())
        
    all_records: List[MetricsRecord] = []
    
    # Ensure results dir exists
    results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "results")
    os.makedirs(results_dir, exist_ok=True)
    
    print(f"Starting Benchmark: {len(modules_to_run)} modules, {config.runs} runs each.")
    print(f"Config: n={config.n}, m={config.m}, seed={config.seed}")
    
    for mid in modules_to_run:
        print(f"Running Module {mid}...")
        try:
            adapter = load_adapter(mid)
            records = adapter.run_module(config)
            
            # Module name override or ensure set
            # Adapter sets it, but we can verify
            
            # Save module specific CSV
            csv_path = os.path.join(results_dir, f"runs_module{mid}.csv")
            save_records(records, csv_path)
            print(f"Saved {len(records)} records to {csv_path}")
            
            all_records.extend(records)
            
        except Exception as e:
            print(f"Error running module {mid}: {e}")
            import traceback
            traceback.print_exc()
            
    # Save combined CSV
    all_csv_path = os.path.join(results_dir, "runs_all.csv")
    save_records(all_records, all_csv_path)
    print(f"Saved combined records to {all_csv_path}")
    
    # Generate Report
    if all_records:
        df = pd.DataFrame([r.to_csv_dict() for r in all_records])
        
        # Summary Table
        summary_md = generate_summary_table(df)
        summary_path = os.path.join(results_dir, "summary.md")
        with open(summary_path, "w") as f:
            f.write(summary_md)
        
        print("\nSummary Report:")
        print(summary_md)
        
        # Plots
        print("Generating plots...")
        plot_finality_histograms(df, results_dir)
        plot_comparison_finality(df, results_dir)
        plot_comparison_gas(df, results_dir)
        plot_comparison_failures(df, results_dir)
        print(f"Plots saved to {results_dir}")
    else:
        print("No records generated.")

if __name__ == "__main__":
    # Test run
    conf = BenchmarkConfig(runs=10)
    run_benchmark(conf, ["1"]) 
