#!/usr/bin/env python3
"""
Visualize evolution experiment results.
Shows ampicillin resistance (ampR) and spectinomycin resistance (specR) coverage over transfers.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Set publication-quality defaults
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['xtick.major.width'] = 0.5
plt.rcParams['ytick.major.width'] = 0.5
plt.rcParams['pdf.fonttype'] = 42

def load_evolution_data(filepath):
    """Load evolution depth data."""
    df = pd.read_csv(filepath, sep='\t')
    print(f"Loaded {filepath}")
    print(f"  Transfers: {sorted(df['Transfer'].unique())}")
    print(f"  Replicates: {sorted(df['Rep'].unique())}")
    print(f"  Samples: {len(df)}")
    return df

def plot_resistance_evolution(df, version, output_dir):
    """
    Plot ampR and specR coverage over transfers.
    """
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.5))
    
    # Calculate mean and SEM by transfer
    summary = df.groupby('Transfer').agg({
        'ampR depth': ['mean', 'sem'],
        'specR depth': ['mean', 'sem']
    }).reset_index()
    
    transfers = summary['Transfer'].values
    
    # Plot ampR
    ax = axes[0]
    ampR_mean = summary[('ampR depth', 'mean')].values
    ampR_sem = summary[('ampR depth', 'sem')].values
    
    ax.plot(transfers, ampR_mean, 'o-', color='#E41A1C', linewidth=2, 
            markersize=6, label='ampR')
    ax.fill_between(transfers, 
                     ampR_mean - ampR_sem, 
                     ampR_mean + ampR_sem,
                     color='#E41A1C', alpha=0.2, linewidth=0)
    
    # Plot individual replicates as smaller points
    for _, row in df.iterrows():
        ax.plot(row['Transfer'], row['ampR depth'], 'o', 
               color='#E41A1C', markersize=3, alpha=0.4)
    
    ax.set_xlabel('Transfer', fontsize=9, fontweight='bold')
    ax.set_ylabel('Coverage depth (ampR region)', fontsize=9, fontweight='bold')
    ax.set_title(f'{version} - Ampicillin Resistance Evolution', 
                fontsize=10, fontweight='bold', pad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim(bottom=0)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    # Plot specR
    ax = axes[1]
    specR_mean = summary[('specR depth', 'mean')].values
    specR_sem = summary[('specR depth', 'sem')].values
    
    ax.plot(transfers, specR_mean, 'o-', color='#377EB8', linewidth=2, 
            markersize=6, label='specR')
    ax.fill_between(transfers, 
                     specR_mean - specR_sem, 
                     specR_mean + specR_sem,
                     color='#377EB8', alpha=0.2, linewidth=0)
    
    # Plot individual replicates
    for _, row in df.iterrows():
        ax.plot(row['Transfer'], row['specR depth'], 'o', 
               color='#377EB8', markersize=3, alpha=0.4)
    
    ax.set_xlabel('Transfer', fontsize=9, fontweight='bold')
    ax.set_ylabel('Coverage depth (specR region)', fontsize=9, fontweight='bold')
    ax.set_title(f'{version} - Spectinomycin Resistance Evolution', 
                fontsize=10, fontweight='bold', pad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim(bottom=0)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    
    # Save
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'{version}_resistance_evolution.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()

def plot_resistance_ratio(df, version, output_dir):
    """
    Plot the ratio of ampR to specR depth over transfers.
    This shows relative amplification of resistance markers.
    """
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    
    # Calculate ratio
    df_copy = df.copy()
    df_copy['ratio'] = df_copy['ampR depth'] / (df_copy['specR depth'] + 0.1)  # Add small constant to avoid division by zero
    
    # Calculate mean and SEM
    summary = df_copy.groupby('Transfer').agg({
        'ratio': ['mean', 'sem']
    }).reset_index()
    
    transfers = summary['Transfer'].values
    ratio_mean = summary[('ratio', 'mean')].values
    ratio_sem = summary[('ratio', 'sem')].values
    
    # Plot
    ax.plot(transfers, ratio_mean, 'o-', color='#984EA3', linewidth=2, 
            markersize=6)
    ax.fill_between(transfers, 
                     ratio_mean - ratio_sem, 
                     ratio_mean + ratio_sem,
                     color='#984EA3', alpha=0.2, linewidth=0)
    
    # Plot individual replicates
    for _, row in df_copy.iterrows():
        ax.plot(row['Transfer'], row['ratio'], 'o', 
               color='#984EA3', markersize=3, alpha=0.4)
    
    # Add reference line at y=1
    ax.axhline(y=1, color='gray', linestyle='--', linewidth=1, alpha=0.5, 
              label='Equal coverage')
    
    ax.set_xlabel('Transfer', fontsize=9, fontweight='bold')
    ax.set_ylabel('ampR / specR depth ratio', fontsize=9, fontweight='bold')
    ax.set_title(f'{version} - Resistance Marker Ratio', 
                fontsize=10, fontweight='bold', pad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=7)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    
    # Save
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'{version}_resistance_ratio.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()

def create_summary_table(df, version, output_dir):
    """Create a summary table of resistance evolution."""
    summary = df.groupby('Transfer').agg({
        'ampR depth': ['mean', 'std', 'count'],
        'specR depth': ['mean', 'std']
    }).round(2)
    
    # Save as CSV
    outfile = output_dir / f'{version}_resistance_summary.csv'
    summary.to_csv(outfile)
    print(f"✓ Saved: {outfile}")
    
    # Print to console
    print(f"\n{version} Resistance Summary:")
    print("=" * 60)
    print(summary)
    print()

def main():
    # Setup paths
    base_dir = Path(__file__).parent
    data_dir = base_dir / 'code_from_paper' / 'evolution'
    output_dir = base_dir / 'evolution_figures'
    output_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("Generating Evolution Analysis Figures")
    print("="*60 + "\n")
    
    # Process each version
    for version in ['evolutionV1', 'evolutionV2']:
        data_file = data_dir / version / 'depth.csv'
        
        if not data_file.exists():
            print(f"⚠ Skipping {version}: data file not found")
            continue
        
        print(f"\n{version}:")
        print("-" * 40)
        
        # Load data
        df = load_evolution_data(data_file)
        
        if len(df) == 0:
            print(f"  No data available")
            continue
        
        # Generate figures
        plot_resistance_evolution(df, version, output_dir)
        plot_resistance_ratio(df, version, output_dir)
        create_summary_table(df, version, output_dir)
    
    print("\n" + "="*60)
    print("All figures generated successfully!")
    print(f"Output directory: {output_dir}")
    print("="*60 + "\n")
    
    # List output files
    print("Generated files:")
    for f in sorted(output_dir.glob('*')):
        print(f"  • {f.name} ({f.stat().st_size / 1024:.1f} KB)")

if __name__ == '__main__':
    main()
