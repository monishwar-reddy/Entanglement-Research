
import matplotlib.pyplot as plt
import pandas as pd
import os

def plot_finality_histogram(csv_path: str, output_path: str):
    df = pd.read_csv(csv_path)
    
    # Filter successes
    # success is bool, might be read as bool or int/str depending on pandas
    success_df = df[df['success'] == True]
    
    if success_df.empty:
        print("No successful runs to plot.")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(success_df['time_to_finality_seconds'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
    
    plt.title(f"Time to Finality (Success Only) - N={success_df['n'].iloc[0]}, M={success_df['m'].iloc[0]}")
    plt.xlabel("Time to Finality (seconds)")
    plt.ylabel("Frequency")
    plt.grid(True, alpha=0.3)
    
    plt.savefig(output_path)
    plt.close()
    print(f"Saved histogram to {output_path}")
