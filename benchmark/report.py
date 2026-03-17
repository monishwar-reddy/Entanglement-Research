
import pandas as pd
import numpy as np
from benchmark.metrics import MetricsRecord
from typing import List, Dict

def generate_summary_table(df: pd.DataFrame) -> str:
    # Compute per-module stats
    module_groups = df.groupby("module_name")
    
    summary_rows = []
    
    for module, group in module_groups:
        success_df = group[group["failure_reason"] == "ok"]
        if success_df.empty:
            p50 = p90 = p99 = float("nan")
        else:
            p50 = np.percentile(success_df["time_to_finality_seconds"], 50)
            p90 = np.percentile(success_df["time_to_finality_seconds"], 90)
            p99 = np.percentile(success_df["time_to_finality_seconds"], 99)
        
        # Fail breakdown
        fail_counts = group["failure_reason"].value_counts(normalize=True).to_dict()
        fail_str = ", ".join([f"{k}: {v:.1%}" for k, v in fail_counts.items() if k != "ok"])
        if not fail_str:
            fail_str = "None"
            
        summary_rows.append({
            "Module": module,
            "Runs": len(group),
            "Success Rate": f"{len(success_df) / len(group):.1%}",
            "P50 Finality (s)": f"{p50:.2f}",
            "P90 Finality (s)": f"{p90:.2f}",
            "P99 Finality (s)": f"{p99:.2f}",
            "Avg Gas (wei)": f"{group['gas_paid_per_spend_wei'].mean():.0f}",
            "Failures": fail_str
        })
        
    summary_df = pd.DataFrame(summary_rows)
    return summary_df.to_markdown(index=False)
