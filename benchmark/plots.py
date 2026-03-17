
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os

def plot_finality_histograms(df: pd.DataFrame, output_dir: str):
    """Generate finality histograms per module."""
    modules = df['module_name'].unique()
    
    for module in modules:
        subset = df[(df['module_name'] == module) & (df['failure_reason'] == 'ok')]
        if subset.empty:
            continue
            
        plt.figure(figsize=(10, 6))
        sns.histplot(subset['time_to_finality_seconds'], kde=True)
        plt.title(f'Finality Time Distribution: {module}')
        plt.xlabel('Time to Finality (s)')
        plt.ylabel('Epochs')
        plt.savefig(os.path.join(output_dir, f'finality_hist_{module}.png'))
        plt.close()

def plot_comparison_finality(df: pd.DataFrame, output_dir: str):
    """Distribution comparison for finality."""
    success_df = df[df['failure_reason'] == 'ok']
    if success_df.empty:
        return
        
    plt.figure(figsize=(12, 8))
    sns.boxplot(x='module_name', y='time_to_finality_seconds', data=success_df)
    plt.title('Finality Time Comparison')
    plt.xlabel('Module')
    plt.ylabel('Time to Finality (s)')
    plt.savefig(os.path.join(output_dir, 'comparison_finality.png'))
    plt.close()

def plot_comparison_gas(df: pd.DataFrame, output_dir: str):
    """Comparison of gas costs."""
    success_df = df[df['failure_reason'] == 'ok']
    if success_df.empty:
        return
        
    plt.figure(figsize=(12, 8))
    sns.boxplot(x='module_name', y='gas_paid_per_spend_wei', data=success_df)
    plt.title('Gas Cost Comparison')
    plt.xlabel('Module')
    plt.ylabel('Gas Paid (Wei)')
    plt.yscale('log')
    plt.savefig(os.path.join(output_dir, 'comparison_gas.png'))
    plt.close()

def plot_comparison_failures(df: pd.DataFrame, output_dir: str):
    """Failure breakdown comparison."""
    # Count failures by type and module
    failure_counts = df[df['failure_reason'] != 'ok'].groupby(['module_name', 'failure_reason']).size().reset_index(name='count')
    
    if failure_counts.empty:
        return

    plt.figure(figsize=(12, 8))
    sns.barplot(x='module_name', y='count', hue='failure_reason', data=failure_counts)
    plt.title('Failure Reason Breakdown')
    plt.xlabel('Module')
    plt.ylabel('Count')
    plt.legend(title='Failure Reason')
    plt.savefig(os.path.join(output_dir, 'comparison_failures.png'))
    plt.close()
