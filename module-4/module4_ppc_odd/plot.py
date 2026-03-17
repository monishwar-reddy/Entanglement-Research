import matplotlib.pyplot as plt
import pandas as pd

def plot_finality_histogram(csv_path: str, output_path: str):
    df = pd.read_csv(csv_path)
    success_df = df[df['success'] == True]
    
    if len(success_df) == 0:
        print("No successful runs to plot.")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(success_df['time_to_finality_seconds'], bins=30, alpha=0.7, color='blue', edgecolor='black')
    plt.title('Time to Finality Distribution (Successes)')
    plt.xlabel('Time to Finality (seconds)')
    plt.ylabel('Frequency')
    plt.grid(True, alpha=0.3)
    plt.savefig(output_path)
    plt.close()
    print(f"Histogram saved to {output_path}")
