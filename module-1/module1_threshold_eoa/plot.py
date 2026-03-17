import matplotlib.pyplot as plt
import csv

def plot_results(csv_file: str, output_png: str):
    ready_times = []
    try:
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Support both old 'ready_time' and new 'time_to_ready'
                t_val = row.get('time_to_ready') or row.get('ready_time')
                
                # Support boolean string variations
                s_val = row.get('success', 'False').lower()
                is_success = s_val == 'true'

                if is_success and t_val:
                    ready_times.append(float(t_val))
    except FileNotFoundError:
        print("CSV file not found, skipping plot.")
        return

    if not ready_times:
        print("No successful runs to plot.")
        return

    plt.figure(figsize=(10, 6))
    plt.hist(ready_times, bins=30, color='skyblue', edgecolor='black', alpha=0.7)
    plt.title("Time to Ready Distribution (Successful Runs)")
    plt.xlabel("Time to Ready (seconds)")
    plt.ylabel("Frequency")
    plt.grid(axis='y', alpha=0.3)
    
    # Add summary text
    avg = sum(ready_times)/len(ready_times)
    plt.axvline(avg, color='red', linestyle='dashed', linewidth=1)
    plt.text(avg, plt.ylim()[1]*0.9, f' Avg: {avg:.3f}s', color='red')
    
    plt.savefig(output_png)
    plt.close()
