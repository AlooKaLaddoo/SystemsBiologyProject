#!/usr/bin/env python3
"""
Reproduce key figures from the BDEC paper using the mathematical model.

Generates:
- Figure 2: Phase portraits and population dynamics
- Figure 4: Parameter sensitivity and fitness landscapes  
- Figure S4: Time courses under different conditions
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from pathlib import Path
from bdec_model import BDECModel
import matplotlib.patches as mpatches

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


def figure_2_population_dynamics(output_dir):
    """
    Reproduce Figure 2: Population dynamics showing U/D/C populations over time.
    """
    print("\nGenerating Figure 2: Population Dynamics")
    print("-" * 60)
    
    fig = plt.figure(figsize=(10, 7))
    gs = GridSpec(3, 3, figure=fig, hspace=0.3, wspace=0.4)
    
    # Panel A: Time course with standard parameters
    print("  Panel A: Standard dynamics")
    ax1 = fig.add_subplot(gs[0, :])
    
    model = BDECModel()
    result = model.simulate()
    
    t = result.t
    c = result.y
    
    # Group into U/D/C populations
    c_undiff = np.sum(c[0:8, :], axis=0)      # 0-7 cuts = undifferentiated
    c_inter = np.sum(c[8:16, :], axis=0)      # 8-15 cuts = intermediate
    c_diff = np.sum(c[16:, :], axis=0)        # 16-20 cuts = differentiated
    
    ax1.fill_between(t, 0, c_undiff, alpha=0.7, label='Undifferentiated (U)', color='#E41A1C')
    ax1.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, 
                    label='Intermediate (I)', color='#FDB462')
    ax1.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, 
                    alpha=0.7, label='Differentiated (D)', color='#4DAF4A')
    
    ax1.set_xlabel('Time (generations)', fontweight='bold', fontsize=9)
    ax1.set_ylabel('Cell density', fontweight='bold', fontsize=9)
    ax1.set_title('A. Standard Competition Dynamics', fontweight='bold', fontsize=10, loc='left')
    ax1.legend(frameon=False, fontsize=7, loc='upper left')
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.grid(alpha=0.3)
    
    # Panel B: Low DAPG (weak differentiation)
    print("  Panel B: Low DAPG")
    ax2 = fig.add_subplot(gs[1, 0])
    
    model.params['DD'] = 1
    result = model.simulate()
    t = result.t
    c = result.y
    c_undiff = np.sum(c[0:8, :], axis=0)
    c_inter = np.sum(c[8:16, :], axis=0)
    c_diff = np.sum(c[16:, :], axis=0)
    
    ax2.fill_between(t, 0, c_undiff, alpha=0.7, color='#E41A1C')
    ax2.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, color='#FDB462')
    ax2.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, alpha=0.7, color='#4DAF4A')
    ax2.set_xlabel('Time', fontweight='bold', fontsize=8)
    ax2.set_ylabel('Density', fontweight='bold', fontsize=8)
    ax2.set_title('B. Low DAPG', fontweight='bold', fontsize=9, loc='left')
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.tick_params(labelsize=7)
    
    # Panel C: Optimal DAPG
    print("  Panel C: Optimal DAPG")
    ax3 = fig.add_subplot(gs[1, 1])
    
    model.params['DD'] = 10
    result = model.simulate()
    t = result.t
    c = result.y
    c_undiff = np.sum(c[0:8, :], axis=0)
    c_inter = np.sum(c[8:16, :], axis=0)
    c_diff = np.sum(c[16:, :], axis=0)
    
    ax3.fill_between(t, 0, c_undiff, alpha=0.7, color='#E41A1C')
    ax3.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, color='#FDB462')
    ax3.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, alpha=0.7, color='#4DAF4A')
    ax3.set_xlabel('Time', fontweight='bold', fontsize=8)
    ax3.set_title('C. Optimal DAPG', fontweight='bold', fontsize=9, loc='left')
    ax3.spines['top'].set_visible(False)
    ax3.spines['right'].set_visible(False)
    ax3.tick_params(labelsize=7)
    
    # Panel D: High DAPG (over-differentiation)
    print("  Panel D: High DAPG")
    ax4 = fig.add_subplot(gs[1, 2])
    
    model.params['DD'] = 100
    result = model.simulate()
    t = result.t
    c = result.y
    c_undiff = np.sum(c[0:8, :], axis=0)
    c_inter = np.sum(c[8:16, :], axis=0)
    c_diff = np.sum(c[16:, :], axis=0)
    
    ax4.fill_between(t, 0, c_undiff, alpha=0.7, color='#E41A1C')
    ax4.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, color='#FDB462')
    ax4.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, alpha=0.7, color='#4DAF4A')
    ax4.set_xlabel('Time', fontweight='bold', fontsize=8)
    ax4.set_title('D. High DAPG', fontweight='bold', fontsize=9, loc='left')
    ax4.spines['top'].set_visible(False)
    ax4.spines['right'].set_visible(False)
    ax4.tick_params(labelsize=7)
    
    # Panel E: Fraction differentiated over time for different DAPG
    print("  Panel E: Differentiation kinetics")
    ax5 = fig.add_subplot(gs[2, :2])
    
    DD_values = [1, 5, 10, 30, 100]
    colors = plt.cm.viridis(np.linspace(0, 0.9, len(DD_values)))
    
    for DD, color in zip(DD_values, colors):
        model.params['DD'] = DD
        result = model.simulate()
        t = result.t
        c = result.y
        
        c_total = np.sum(c, axis=0)
        c_diff = np.sum(c[16:, :], axis=0)
        frac_diff = c_diff / (c_total + 1e-10)
        
        ax5.plot(t, frac_diff, linewidth=2, label=f'DD={DD}', color=color)
    
    ax5.set_xlabel('Time (generations)', fontweight='bold', fontsize=9)
    ax5.set_ylabel('Fraction differentiated', fontweight='bold', fontsize=9)
    ax5.set_title('E. Differentiation Kinetics', fontweight='bold', fontsize=10, loc='left')
    ax5.legend(frameon=False, fontsize=7, ncol=2)
    ax5.spines['top'].set_visible(False)
    ax5.spines['right'].set_visible(False)
    ax5.grid(alpha=0.3)
    ax5.set_ylim([0, 1])
    
    # Panel F: Final yield vs DAPG
    print("  Panel F: Fitness landscape")
    ax6 = fig.add_subplot(gs[2, 2])
    
    # Use linear scale around optimal range for Gaussian-like curve
    DD_range = np.linspace(0.1, 50, 100)
    yields = []
    
    for DD in DD_range:
        model.params['DD'] = DD
        result = model.simulate()
        final_density = np.sum(result.y[:, -1])
        yields.append(final_density)
    
    ax6.plot(DD_range, yields, '-', linewidth=2.5, color='#984EA3')
    ax6.set_xlabel('DAPG concentration', fontweight='bold', fontsize=8)
    ax6.set_ylabel('Final yield', fontweight='bold', fontsize=8)
    ax6.set_title('F. Fitness Landscape', fontweight='bold', fontsize=9, loc='left')
    ax6.spines['top'].set_visible(False)
    ax6.spines['right'].set_visible(False)
    ax6.grid(alpha=0.3)
    ax6.tick_params(labelsize=7)
    
    # Highlight optimum
    opt_idx = np.argmax(yields)
    ax6.axvline(DD_range[opt_idx], color='gray', linestyle='--', alpha=0.5, linewidth=1.5)
    ax6.plot(DD_range[opt_idx], yields[opt_idx], '*', markersize=15, color='#E41A1C', 
            markeredgecolor='black', markeredgewidth=1)
    ax6.text(DD_range[opt_idx], yields[opt_idx]*0.95, f'Opt.\n{DD_range[opt_idx]:.1f}',
            ha='center', va='top', fontsize=7, fontweight='bold')
    
    # Save
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'figure_2_dynamics.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def figure_4_parameter_sensitivity(output_dir):
    """
    Reproduce Figure 4: Parameter sensitivity analysis.
    """
    print("\nGenerating Figure 4: Parameter Sensitivity")
    print("-" * 60)
    
    fig, axes = plt.subplots(2, 3, figsize=(10, 6))
    axes = axes.flatten()
    
    params_to_scan = [
        ('alpha', np.logspace(-1, 1.5, 40), 'Differentiation rate (α)'),
        ('kuc', np.logspace(0, 3, 40), 'Undiff. cost (kuc)'),
        ('kc', np.logspace(-2, 0, 40), 'Waste production (kc)'),
        ('A', np.logspace(0, 2.5, 40), 'Antibiotic (A)'),
        ('n', np.array([5, 10, 15, 20, 25, 30, 40, 50]), 'Max cuts (n)'),
        ('KA', np.logspace(-1, 1, 40), 'Antibiotic K (KA)')
    ]
    
    for idx, (param_name, param_values, label) in enumerate(params_to_scan):
        print(f"  Scanning {param_name}...")
        ax = axes[idx]
        
        model = BDECModel()
        yields = []
        frac_diffs = []
        
        for val in param_values:
            try:
                model.params[param_name] = val
                if param_name == 'n':
                    model.n = int(val)
                    model._compute_transition_matrix()
                
                result = model.simulate()
                c_final = result.y[:, -1]
                
                yield_val = np.sum(c_final)
                c_diff = np.sum(c_final[16:min(model.n+1, 21)])
                frac_diff = c_diff / (yield_val + 1e-10)
                
                yields.append(yield_val)
                frac_diffs.append(frac_diff)
            except:
                yields.append(np.nan)
                frac_diffs.append(np.nan)
        
        # Plot
        ax2 = ax.twinx()
        
        if param_name in ['alpha', 'kuc', 'kc', 'A', 'KA']:
            l1 = ax.semilogx(param_values, yields, 'o-', linewidth=2, 
                           markersize=3, color='#E41A1C', label='Yield')
            l2 = ax2.semilogx(param_values, frac_diffs, 's-', linewidth=2,
                            markersize=3, color='#377EB8', label='Frac. diff.')
        else:
            l1 = ax.plot(param_values, yields, 'o-', linewidth=2,
                       markersize=4, color='#E41A1C', label='Yield')
            l2 = ax2.plot(param_values, frac_diffs, 's-', linewidth=2,
                        markersize=4, color='#377EB8', label='Frac. diff.')
        
        ax.set_xlabel(label, fontweight='bold', fontsize=8)
        if idx % 3 == 0:
            ax.set_ylabel('Final yield', fontweight='bold', fontsize=7, color='#E41A1C')
        if idx % 3 == 2:
            ax2.set_ylabel('Frac. diff.', fontweight='bold', fontsize=7, color='#377EB8')
        
        ax.tick_params(axis='y', labelcolor='#E41A1C', labelsize=7)
        ax2.tick_params(axis='y', labelcolor='#377EB8', labelsize=7)
        ax.tick_params(axis='x', labelsize=7)
        ax.spines['top'].set_visible(False)
        ax.grid(alpha=0.3)
        ax2.set_ylim([0, 1])
        
        # Add title
        title_letter = chr(65 + idx)  # A, B, C, ...
        ax.set_title(f'{title_letter}. {label.split("(")[0].strip()}', 
                    fontweight='bold', fontsize=9, loc='left')
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'figure_4_sensitivity.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def figure_S4_2D_parameter_scan(output_dir):
    """
    Create 2D heatmaps showing interaction effects between parameters.
    """
    print("\nGenerating Figure S4: 2D Parameter Interactions")
    print("-" * 60)
    
    fig, axes = plt.subplots(2, 2, figsize=(8, 7))
    axes = axes.flatten()
    
    param_pairs = [
        (('DD', np.logspace(0, 2, 20)), ('alpha', np.logspace(-0.5, 1, 20)), 'DAPG vs α'),
        (('DD', np.logspace(0, 2, 20)), ('A', np.logspace(1, 2.5, 20)), 'DAPG vs Antibiotic'),
        (('alpha', np.logspace(-0.5, 1, 20)), ('kuc', np.logspace(1, 3, 20)), 'α vs kuc'),
        (('A', np.logspace(1, 2.5, 20)), ('kuc', np.logspace(1, 3, 20)), 'Antibiotic vs kuc')
    ]
    
    for idx, ((param1_name, param1_vals), (param2_name, param2_vals), title) in enumerate(param_pairs):
        print(f"  {title}...")
        ax = axes[idx]
        
        model = BDECModel()
        yield_matrix = np.zeros((len(param2_vals), len(param1_vals)))
        
        for i, val2 in enumerate(param2_vals):
            for j, val1 in enumerate(param1_vals):
                try:
                    model.params[param1_name] = val1
                    model.params[param2_name] = val2
                    
                    result = model.simulate()
                    yield_val = np.sum(result.y[:, -1])
                    yield_matrix[i, j] = yield_val
                except:
                    yield_matrix[i, j] = np.nan
        
        # Plot heatmap
        im = ax.imshow(yield_matrix, aspect='auto', origin='lower', 
                      extent=[param1_vals[0], param1_vals[-1], 
                             param2_vals[0], param2_vals[-1]],
                      cmap='viridis')
        
        ax.set_xlabel(f'{param1_name}', fontweight='bold', fontsize=9)
        ax.set_ylabel(f'{param2_name}', fontweight='bold', fontsize=9)
        ax.set_title(f'{chr(65+idx)}. {title}', fontweight='bold', fontsize=10, loc='left')
        
        # Add colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Final yield', fontsize=7)
        cbar.ax.tick_params(labelsize=7)
        
        # Log scale
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.tick_params(labelsize=7)
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'figure_S4_2D_scans.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def main():
    print("\n" + "="*70)
    print("Reproducing Paper Figures - BDEC Model Analysis")
    print("="*70)
    
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Generate figures
    figure_2_population_dynamics(output_dir)
    figure_4_parameter_sensitivity(output_dir)
    figure_S4_2D_parameter_scan(output_dir)
    
    print("\n" + "="*70)
    print("All figures generated successfully!")
    print(f"Output directory: {output_dir}")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
