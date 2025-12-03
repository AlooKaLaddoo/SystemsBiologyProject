#!/usr/bin/env python3
"""
Generate publication-quality competition experiment figures matching Cell journal style.
Creates stacked area plots showing strain frequency dynamics over time.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from pathlib import Path

# Set publication-quality defaults
plt.rcParams['font.family'] = 'Arial'
plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['xtick.major.width'] = 0.5
plt.rcParams['ytick.major.width'] = 0.5
plt.rcParams['pdf.fonttype'] = 42  # TrueType fonts for editability
plt.rcParams['ps.fonttype'] = 42

# Define color palette for strains (distinct, colorblind-friendly colors)
STRAIN_COLORS = {
    'pDSG590': '#E41A1C',  # Red
    'pDSG591': '#377EB8',  # Blue
    'pDSG593': '#4DAF4A',  # Green
    'pDSG594': '#984EA3',  # Purple
    'pDSG595': '#FF7F00',  # Orange
    'pDSG596': '#FFFF33',  # Yellow
    'pDSG597': '#A65628',  # Brown
    'pDSG598': '#F781BF',  # Pink
    'pDSG599': '#999999',  # Gray
    'pDSG600': '#66C2A5',  # Teal
    'pDSG601': '#8DD3C7',  # Light teal
}

def load_competition_data(filepath):
    """Load and process competition data."""
    df = pd.read_csv(filepath, sep='\t')
    print(f"Loaded {filepath}: {len(df)} samples")
    return df

def calculate_relative_frequencies(df, strain_columns):
    """Calculate relative frequencies for each sample."""
    freq_df = df.copy()
    total_reads = df[strain_columns].sum(axis=1)
    
    for col in strain_columns:
        freq_df[f'{col}_freq'] = df[col] / total_reads * 100  # Convert to percentage
    
    return freq_df

def aggregate_by_day(df, strain_columns):
    """Aggregate all replicates and runs by day, calculating mean frequencies."""
    freq_cols = [f'{s}_freq' for s in strain_columns]
    
    # Group by Day and calculate mean
    agg_df = df.groupby('Day')[freq_cols].mean().reset_index()
    
    # Also calculate SEM for error bars if needed
    sem_df = df.groupby('Day')[freq_cols].sem().reset_index()
    
    return agg_df, sem_df

def create_stacked_area_plot(df, strain_columns, title, output_file, show_legend=True):
    """
    Create stacked area plot showing strain frequency dynamics.
    This is the standard format for competition experiments in Cell papers.
    """
    fig, ax = plt.subplots(figsize=(3.5, 2.5))  # Cell column width ~3.5 inches
    
    # Prepare data for stacking
    days = df['Day'].values
    freq_cols = [f'{s}_freq' for s in strain_columns]
    
    # Create matrix of frequencies
    freq_matrix = df[freq_cols].values.T
    
    # Create stacked area plot
    ax.stackplot(days, freq_matrix, 
                 labels=strain_columns,
                 colors=[STRAIN_COLORS.get(s, '#CCCCCC') for s in strain_columns],
                 alpha=0.8,
                 edgecolor='none')
    
    # Formatting
    ax.set_xlabel('Time (days)', fontsize=9, fontweight='bold')
    ax.set_ylabel('Frequency (%)', fontsize=9, fontweight='bold')
    ax.set_title(title, fontsize=10, fontweight='bold', pad=10)
    
    # Set axis limits
    ax.set_xlim(days.min(), days.max())
    ax.set_ylim(0, 100)
    
    # Clean up ticks
    ax.set_xticks(days)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.tick_params(labelsize=8)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add legend if requested
    if show_legend:
        # Create legend with only strains that have >5% max frequency
        max_freqs = df[freq_cols].max()
        significant_strains = [strain_columns[i] for i, freq in enumerate(max_freqs) 
                              if freq > 5]
        
        if significant_strains:
            handles = [mpatches.Patch(color=STRAIN_COLORS.get(s, '#CCCCCC'), 
                                     label=s, alpha=0.8) 
                      for s in significant_strains]
            ax.legend(handles=handles, loc='center left', bbox_to_anchor=(1, 0.5),
                     frameon=False, fontsize=7, ncol=1)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

def create_individual_replicate_plots(df, strain_columns, condition, output_file):
    """
    Create small multiples showing individual replicates.
    """
    # Get unique day/replicate combinations
    grouped = df.groupby(['Day', 'Rep'])
    n_samples = len(grouped)
    
    # Calculate layout
    n_cols = 5
    n_rows = int(np.ceil(n_samples / n_cols))
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(10, 2*n_rows))
    axes = axes.flatten() if n_samples > 1 else [axes]
    
    freq_cols = [f'{s}_freq' for s in strain_columns]
    
    for idx, ((day, rep), group) in enumerate(grouped):
        if idx >= len(axes):
            break
            
        ax = axes[idx]
        
        # Get frequencies for this sample
        freqs = group[freq_cols].values[0]
        
        # Create horizontal stacked bar
        left = 0
        for s_idx, strain in enumerate(strain_columns):
            width = freqs[s_idx]
            ax.barh(0, width, left=left, 
                   color=STRAIN_COLORS.get(strain, '#CCCCCC'),
                   edgecolor='none', height=0.5)
            left += width
        
        ax.set_xlim(0, 100)
        ax.set_ylim(-0.5, 0.5)
        ax.set_title(f'Day {day}, Rep {rep}', fontsize=7)
        ax.axis('off')
    
    # Hide unused axes
    for idx in range(n_samples, len(axes)):
        axes[idx].axis('off')
    
    plt.suptitle(f'{condition} - Individual Replicates', fontsize=10, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

def create_line_plot_with_replicates(df, strain_columns, title, output_file):
    """
    Create line plot showing mean ± SEM for key strains.
    """
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    
    freq_cols = [f'{s}_freq' for s in strain_columns]
    
    # Calculate mean and SEM by day
    mean_df = df.groupby('Day')[freq_cols].mean().reset_index()
    sem_df = df.groupby('Day')[freq_cols].sem().reset_index()
    
    days = mean_df['Day'].values
    
    # Plot only strains with max frequency > 10%
    max_freqs = mean_df[freq_cols].max()
    
    for idx, strain in enumerate(strain_columns):
        if max_freqs.iloc[idx] > 10:
            freq_col = f'{strain}_freq'
            mean_vals = mean_df[freq_col].values
            sem_vals = sem_df[freq_col].values
            
            color = STRAIN_COLORS.get(strain, '#CCCCCC')
            
            # Plot line
            ax.plot(days, mean_vals, color=color, linewidth=1.5, 
                   marker='o', markersize=4, label=strain, alpha=0.9)
            
            # Add error band
            ax.fill_between(days, 
                           mean_vals - sem_vals, 
                           mean_vals + sem_vals,
                           color=color, alpha=0.2, linewidth=0)
    
    # Formatting
    ax.set_xlabel('Time (days)', fontsize=9, fontweight='bold')
    ax.set_ylabel('Frequency (%)', fontsize=9, fontweight='bold')
    ax.set_title(title, fontsize=10, fontweight='bold', pad=10)
    
    ax.set_xlim(days.min(), days.max())
    ax.set_ylim(0, 100)
    
    ax.set_xticks(days)
    ax.tick_params(labelsize=8)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add legend
    ax.legend(loc='best', frameon=False, fontsize=7)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_file}")
    plt.close()

def main():
    # Setup paths
    base_dir = Path(__file__).parent
    data_dir = base_dir / 'code_from_paper' / 'competition'
    output_dir = base_dir / 'paper_figures'
    output_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("Generating Publication-Quality Competition Figures")
    print("="*60 + "\n")
    
    # Process each condition
    for condition in ['Plustrp', 'Minustrp']:
        data_file = data_dir / f'{condition}_matchesbySAM.txt'
        
        if not data_file.exists():
            print(f"⚠ Skipping {condition}: data file not found")
            continue
        
        print(f"\n{condition} condition:")
        print("-" * 40)
        
        # Load data
        df = load_competition_data(data_file)
        
        # Get strain columns
        strain_columns = [col for col in df.columns if col.startswith('pDSG')]
        print(f"Found {len(strain_columns)} strains: {', '.join(strain_columns)}")
        
        # Calculate relative frequencies
        df = calculate_relative_frequencies(df, strain_columns)
        
        # Aggregate by day for main plot
        agg_df, sem_df = aggregate_by_day(df, strain_columns)
        
        # Generate figures
        
        # 1. Stacked area plot (main figure style)
        create_stacked_area_plot(
            agg_df, strain_columns,
            f'{condition} Competition',
            output_dir / f'{condition}_stacked_area.pdf',
            show_legend=True
        )
        
        # Also save as PNG for quick viewing
        create_stacked_area_plot(
            agg_df, strain_columns,
            f'{condition} Competition',
            output_dir / f'{condition}_stacked_area.png',
            show_legend=True
        )
        
        # 2. Line plot with error bars
        create_line_plot_with_replicates(
            df, strain_columns,
            f'{condition} Competition (Mean ± SEM)',
            output_dir / f'{condition}_line_plot.pdf'
        )
        
        create_line_plot_with_replicates(
            df, strain_columns,
            f'{condition} Competition (Mean ± SEM)',
            output_dir / f'{condition}_line_plot.png'
        )
        
        # 3. Individual replicates
        create_individual_replicate_plots(
            df, strain_columns, condition,
            output_dir / f'{condition}_replicates.png'
        )
    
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
