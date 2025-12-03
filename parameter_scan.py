#!/usr/bin/env python3
"""
Parameter sensitivity analysis for BDEC model.

Scans key parameters to understand how they affect:
- Final cell density
- Differentiation fraction
- Growth dynamics
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from bdec_model import BDECModel

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


def scan_DAPG_response(output_dir):
    """
    Scan DAPG concentration (DD) to find optimal differentiation.
    This reproduces the fitness curve analysis from model_scanning.m.
    """
    print("\n" + "="*60)
    print("DAPG Concentration Scan")
    print("="*60 + "\n")
    
    model = BDECModel()
    
    # Test DAPG concentrations from 0.1 to 1000
    DD_values = np.logspace(-1, 3, 50)
    
    results = []
    for DD in DD_values:
        model.params['DD'] = DD
        result = model.simulate()
        
        c_total = np.sum(result.y, axis=0)
        c_diff = np.sum(result.y[16:, :], axis=0)
        
        results.append({
            'DD': DD,
            'final_density': c_total[-1],
            'max_density': np.max(c_total),
            'frac_diff': c_diff[-1] / (c_total[-1] + 1e-10),
            'final_diff': c_diff[-1]
        })
    
    import pandas as pd
    df = pd.DataFrame(results)
    
    # Find optimal DAPG
    opt_idx = df['final_density'].idxmax()
    print(f"Optimal DAPG: {df.loc[opt_idx, 'DD']:.2f}")
    print(f"Maximum yield: {df.loc[opt_idx, 'final_density']:.6f}")
    print(f"Differentiation fraction: {df.loc[opt_idx, 'frac_diff']:.2%}")
    
    # Plot
    fig, axes = plt.subplots(1, 3, figsize=(10, 2.5))
    
    # Final density
    ax = axes[0]
    ax.semilogx(df['DD'], df['final_density'], 'o-', linewidth=2, color='#E41A1C')
    ax.axvline(df.loc[opt_idx, 'DD'], linestyle='--', color='gray', alpha=0.5)
    ax.set_xlabel('DAPG concentration (DD)', fontweight='bold')
    ax.set_ylabel('Final cell density', fontweight='bold')
    ax.set_title('Growth vs DAPG', fontweight='bold')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    
    # Differentiation fraction
    ax = axes[1]
    ax.semilogx(df['DD'], df['frac_diff'], 'o-', linewidth=2, color='#377EB8')
    ax.axvline(df.loc[opt_idx, 'DD'], linestyle='--', color='gray', alpha=0.5)
    ax.set_xlabel('DAPG concentration (DD)', fontweight='bold')
    ax.set_ylabel('Fraction differentiated', fontweight='bold')
    ax.set_title('Differentiation vs DAPG', fontweight='bold')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    ax.set_ylim([0, 1])
    
    # Both on same plot
    ax = axes[2]
    ax2 = ax.twinx()
    
    l1 = ax.semilogx(df['DD'], df['final_density'], 'o-', linewidth=2, 
                     color='#E41A1C', label='Density')
    l2 = ax2.semilogx(df['DD'], df['frac_diff'], 's-', linewidth=2, 
                      color='#377EB8', label='Frac. diff.')
    
    ax.set_xlabel('DAPG concentration (DD)', fontweight='bold')
    ax.set_ylabel('Final cell density', fontweight='bold', color='#E41A1C')
    ax2.set_ylabel('Fraction differentiated', fontweight='bold', color='#377EB8')
    ax.set_title('Combined Response', fontweight='bold')
    ax.tick_params(axis='y', labelcolor='#E41A1C')
    ax2.tick_params(axis='y', labelcolor='#377EB8')
    ax.spines['top'].set_visible(False)
    ax.grid(alpha=0.3)
    
    lns = l1 + l2
    labs = [l.get_label() for l in lns]
    ax.legend(lns, labs, loc='center left', frameon=False, fontsize=7)
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'dapg_scan.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()
    
    df.to_csv(output_dir / 'dapg_scan.csv', index=False)
    print(f"✓ Saved: {output_dir / 'dapg_scan.csv'}")
    
    return df


def scan_key_parameters(output_dir):
    """
    Scan multiple key parameters to understand sensitivity.
    """
    print("\n" + "="*60)
    print("Parameter Sensitivity Analysis")
    print("="*60 + "\n")
    
    # Define parameters to scan
    param_scans = {
        'alpha': {
            'values': np.logspace(-1, 2, 30),
            'label': 'Differentiation rate (α)',
            'scale': 'log'
        },
        'kuc': {
            'values': np.logspace(-2, 3, 30),
            'label': 'Undiff. cell cost (kuc)',
            'scale': 'log'
        },
        'A': {
            'values': np.logspace(-1, 2, 30),
            'label': 'Antibiotic conc. (A)',
            'scale': 'log'
        },
        'n': {
            'values': np.array([5, 10, 15, 20, 30, 40, 50]),
            'label': 'Max cuts (n)',
            'scale': 'linear'
        }
    }
    
    fig, axes = plt.subplots(2, 2, figsize=(7, 6))
    axes = axes.flatten()
    
    all_results = {}
    
    for idx, (param_name, config) in enumerate(param_scans.items()):
        print(f"\nScanning {param_name}...")
        
        model = BDECModel()
        results = []
        
        for val in config['values']:
            try:
                model.params[param_name] = val
                
                # Need to recompute matrix if n changes
                if param_name == 'n':
                    model.n = int(val)
                    model._compute_transition_matrix()
                
                result = model.simulate()
                
                c_total = np.sum(result.y, axis=0)
                c_diff = np.sum(result.y[16:min(model.n+1, 21), :], axis=0)
                
                results.append({
                    'parameter': param_name,
                    'value': val,
                    'final_density': c_total[-1],
                    'frac_diff': c_diff[-1] / (c_total[-1] + 1e-10)
                })
            except Exception as e:
                print(f"  Warning: Failed for {param_name}={val}: {e}")
                continue
        
        import pandas as pd
        df = pd.DataFrame(results)
        all_results[param_name] = df
        
        # Plot
        ax = axes[idx]
        ax2 = ax.twinx()
        
        if config['scale'] == 'log':
            l1 = ax.semilogx(df['value'], df['final_density'], 'o-', 
                            linewidth=2, color='#E41A1C', markersize=4)
            l2 = ax2.semilogx(df['value'], df['frac_diff'], 's-', 
                             linewidth=2, color='#377EB8', markersize=4)
        else:
            l1 = ax.plot(df['value'], df['final_density'], 'o-', 
                        linewidth=2, color='#E41A1C', markersize=4)
            l2 = ax2.plot(df['value'], df['frac_diff'], 's-', 
                         linewidth=2, color='#377EB8', markersize=4)
        
        ax.set_xlabel(config['label'], fontweight='bold', fontsize=8)
        if idx % 2 == 0:
            ax.set_ylabel('Final density', fontweight='bold', fontsize=7, color='#E41A1C')
        if idx % 2 == 1:
            ax2.set_ylabel('Frac. diff.', fontweight='bold', fontsize=7, color='#377EB8')
        
        ax.tick_params(axis='y', labelcolor='#E41A1C', labelsize=7)
        ax2.tick_params(axis='y', labelcolor='#377EB8', labelsize=7)
        ax.tick_params(axis='x', labelsize=7)
        ax.spines['top'].set_visible(False)
        ax.grid(alpha=0.3)
        ax2.set_ylim([0, 1])
        
        print(f"  Range: {df['final_density'].min():.6f} - {df['final_density'].max():.6f}")
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'parameter_sensitivity.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"\n✓ Saved: {outfile}")
    
    plt.close()
    
    # Save all results
    for param_name, df in all_results.items():
        df.to_csv(output_dir / f'scan_{param_name}.csv', index=False)
    
    return all_results


def compare_conditions(output_dir):
    """
    Compare different environmental conditions.
    """
    print("\n" + "="*60)
    print("Environmental Condition Comparison")
    print("="*60 + "\n")
    
    conditions = {
        'Low DAPG': {'DD': 1, 'A': 100},
        'Optimal DAPG': {'DD': 10, 'A': 100},
        'High DAPG': {'DD': 100, 'A': 100},
        'No Antibiotic': {'DD': 10, 'A': 0},
        'High Antibiotic': {'DD': 10, 'A': 500}
    }
    
    fig, axes = plt.subplots(2, 3, figsize=(10, 6))
    axes = axes.flatten()
    
    for idx, (name, params) in enumerate(conditions.items()):
        if idx >= len(axes):
            break
            
        print(f"\nSimulating: {name}")
        print(f"  DD = {params['DD']}, A = {params['A']}")
        
        model = BDECModel()
        model.params.update(params)
        result = model.simulate()
        
        # Plot stacked area
        ax = axes[idx]
        
        t = result.t
        c = result.y
        c_undiff = np.sum(c[0:6, :], axis=0)
        c_inter = np.sum(c[6:16, :], axis=0)
        c_diff = np.sum(c[16:, :], axis=0)
        
        ax.fill_between(t, 0, c_undiff, alpha=0.7, label='Undiff', color='#E41A1C')
        ax.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, 
                       label='Inter', color='#377EB8')
        ax.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, 
                       alpha=0.7, label='Diff', color='#4DAF4A')
        
        ax.set_xlabel('Time', fontweight='bold', fontsize=8)
        ax.set_ylabel('Density', fontweight='bold', fontsize=8)
        ax.set_title(name, fontweight='bold', fontsize=9)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.tick_params(labelsize=7)
        
        if idx == 0:
            ax.legend(frameon=False, fontsize=7, loc='upper left')
        
        final_total = c_undiff[-1] + c_inter[-1] + c_diff[-1]
        print(f"  Final density: {final_total:.6f}")
        print(f"  Differentiated: {100*c_diff[-1]/final_total:.1f}%")
    
    # Remove extra subplot
    if len(conditions) < len(axes):
        fig.delaxes(axes[-1])
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'condition_comparison.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"\n✓ Saved: {outfile}")
    
    plt.close()


def main():
    print("\n" + "="*70)
    print("BDEC Model - Parameter Sensitivity Analysis")
    print("="*70)
    
    # Create output directory
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Run analyses
    dapg_results = scan_DAPG_response(output_dir)
    param_results = scan_key_parameters(output_dir)
    compare_conditions(output_dir)
    
    print("\n" + "="*70)
    print("All analyses complete!")
    print(f"Output directory: {output_dir}")
    print("="*70 + "\n")
    
    # List output files
    print("Generated files:")
    for f in sorted(output_dir.glob('*')):
        size = f.stat().st_size / 1024
        print(f"  • {f.name} ({size:.1f} KB)")


if __name__ == '__main__':
    main()
