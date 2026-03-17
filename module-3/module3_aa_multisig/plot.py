import matplotlib.pyplot as plt
import csv
import sys

def plot_finality_histogram(csv_file: str, output_png: str):
    success_times = []
    
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row['success'] == 'True':
                    success_times.append(float(row['time_to_finality_seconds']))
    except FileNotFoundError:
        print(f"File {csv_file} not found.")
        return

    if not success_times:
        print("No successful runs to plot.")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(success_times, bins=30, color='skyblue', edgecolor='black')
    plt.title('Time to Finality Distribution (Successes)')
    plt.xlabel('Time to Finality (seconds)')
    plt.ylabel('Frequency')
    plt.grid(True, alpha=0.3)
    plt.savefig(output_png)
    print(f"Plot saved to {output_png}")
