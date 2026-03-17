
import csv
import pandas as pd
from typing import List
from benchmark.metrics import MetricsRecord

def save_records(records: List[MetricsRecord], filepath: str) -> None:
    if not records:
        print(f"No records to save to {filepath}")
        return
    
    # Extract headers
    fieldnames = MetricsRecord.get_field_names(records)
    
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(record.to_csv_dict())

def load_records(filepath: str) -> pd.DataFrame:
    return pd.read_csv(filepath)
