#!/usr/bin/env python3
"""
Create BDEC mechanism figure showing:
- Chromosomal cutting mechanism
- DAPG induction
- Differentiation threshold
- Ampicillin resistance as public good
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle, Wedge
from matplotlib.patches import Polygon
import matplotlib.lines as mlines

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


def draw_chromosome(ax, x, y, width, height, cuts=0, color='#2196F3'):
    """Draw chromosome with cut marks."""
    # Main chromosome body
    rect = Rectangle((x - width/2, y - height/2), width, height, 
                     facecolor=color, edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    
    # Draw cut marks
    if cuts > 0:
        for i in range(min(cuts, 5)):  # Show max 5 cuts visually
            cut_y = y - height/2 + (i + 1) * height / 6
            ax.plot([x - width/2 - 0.01, x + width/2 + 0.01], 
                   [cut_y, cut_y], 'r-', linewidth=3, zorder=10)
            ax.plot([x - width/2 - 0.01, x + width/2 + 0.01], 
                   [cut_y, cut_y], 'w-', linewidth=1, zorder=11)


def draw_cell_with_chromosome(ax, x, y, cuts, label, size=0.12):
    """Draw cell with internal chromosome showing cuts."""
    # Cell membrane
    circle = Circle((x, y), size, facecolor='white', edgecolor='black', 
                   linewidth=2, zorder=2)
    ax.add_patch(circle)
    
    # Chromosome inside
    chrom_width = size * 0.4
    chrom_height = size * 1.2
    
    if cuts == 0:
        color = '#E41A1C'  # Red for undifferentiated
    elif cuts < 15:
        color = '#FDB462'  # Orange for intermediate
    else:
        color = '#4DAF4A'  # Green for differentiated
    
    draw_chromosome(ax, x, y, chrom_width, chrom_height, cuts, color)
    
    # Label below
    ax.text(x, y - size - 0.05, label, ha='center', va='top', 
           fontsize=9, fontweight='bold')
    
    # Cut count above
    ax.text(x, y + size + 0.03, f'{cuts} cuts', ha='center', va='bottom', 
           fontsize=7, style='italic')


def panel_A_mechanism(ax):
    """Show BDEC cutting mechanism."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    
    ax.text(0.5, 0.95, 'BDEC Mechanism: DAPG-Induced Chromosomal Cutting', 
           ha='center', va='top', fontsize=11, fontweight='bold')
    
    # DAPG molecule
    dapg_box = FancyBboxPatch((0.05, 0.7), 0.15, 0.12, 
                              boxstyle="round,pad=0.01", 
                              facecolor='#FFE082', edgecolor='#FF6F00', 
                              linewidth=2)
    ax.add_patch(dapg_box)
    ax.text(0.125, 0.76, 'DAPG\nInducer', ha='center', va='center', 
           fontsize=8, fontweight='bold')
    
    # Arrow to cell
    arrow1 = FancyArrowPatch((0.2, 0.76), (0.35, 0.76), 
                            arrowstyle='->', mutation_scale=20, 
                            lw=2.5, color='#FF6F00')
    ax.add_patch(arrow1)
    ax.text(0.275, 0.8, 'induces', ha='center', fontsize=7, style='italic')
    
    # Cell with I-SceI expression
    draw_cell_with_chromosome(ax, 0.5, 0.76, 0, 'I-SceI\nexpression', size=0.1)
    
    # Arrow showing cutting
    arrow2 = FancyArrowPatch((0.62, 0.76), (0.73, 0.76), 
                            arrowstyle='->', mutation_scale=20, 
                            lw=2.5, color='red')
    ax.add_patch(arrow2)
    ax.text(0.675, 0.8, 'cuts DNA', ha='center', fontsize=7, 
           style='italic', color='red', fontweight='bold')
    
    # Cell with cuts
    draw_cell_with_chromosome(ax, 0.85, 0.76, 5, 'Cut\nchromosome', size=0.1)
    
    # Lower part: show progression
    y_pos = 0.4
    x_positions = [0.15, 0.35, 0.55, 0.75]
    cut_numbers = [0, 5, 15, 20]
    labels = ['Undifferentiated\n(0 cuts)', 'Early\n(~5 cuts)', 
             'Intermediate\n(~15 cuts)', 'Differentiated\n(≥16 cuts)']
    
    for x, cuts, label in zip(x_positions, cut_numbers, labels):
        draw_cell_with_chromosome(ax, x, y_pos, cuts, '', size=0.08)
        ax.text(x, y_pos - 0.13, label, ha='center', va='top', 
               fontsize=7, style='italic')
    
    # Arrows between cells
    for i in range(len(x_positions) - 1):
        arrow = FancyArrowPatch((x_positions[i] + 0.09, y_pos), 
                               (x_positions[i+1] - 0.09, y_pos),
                               arrowstyle='->', mutation_scale=15, 
                               lw=2, color='gray', alpha=0.6)
        ax.add_patch(arrow)
    
    ax.text(0.5, 0.25, 'Increasing differentiation →', 
           ha='center', fontsize=9, fontweight='bold', color='#666')
    
    # Box around progression
    rect = Rectangle((0.05, 0.22), 0.9, 0.35, fill=False, 
                    edgecolor='gray', lw=1, linestyle='--', alpha=0.5)
    ax.add_patch(rect)


def panel_B_public_good(ax):
    """Show ampicillin resistance as public good."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    
    ax.text(0.5, 0.95, 'Ampicillin Resistance: Public Good Production', 
           ha='center', va='top', fontsize=11, fontweight='bold')
    
    # Differentiated cell producing resistance
    draw_cell_with_chromosome(ax, 0.25, 0.65, 20, '', size=0.1)
    ax.text(0.25, 0.52, 'Differentiated\nCell', ha='center', va='top', 
           fontsize=9, fontweight='bold', color='#4DAF4A')
    
    # AmpR gene activated
    amp_box = FancyBboxPatch((0.18, 0.75), 0.14, 0.08, 
                            boxstyle="round,pad=0.01", 
                            facecolor='#4CAF50', edgecolor='black', 
                            linewidth=1.5)
    ax.add_patch(amp_box)
    ax.text(0.25, 0.79, 'ampR ON', ha='center', va='center', 
           fontsize=7, fontweight='bold', color='white')
    
    # Produces resistance enzyme
    arrow1 = FancyArrowPatch((0.25, 0.53), (0.25, 0.35), 
                            arrowstyle='->', mutation_scale=20, 
                            lw=2.5, color='#4CAF50')
    ax.add_patch(arrow1)
    
    # Enzyme cloud
    from matplotlib.patches import Ellipse
    enzyme = Ellipse((0.5, 0.3), 0.5, 0.2, facecolor='#C8E6C9', 
                    alpha=0.5, edgecolor='#4CAF50', linewidth=2)
    ax.add_patch(enzyme)
    ax.text(0.5, 0.3, 'β-lactamase\n(Public Good)', ha='center', va='center', 
           fontsize=9, fontweight='bold', color='#2E7D32')
    
    # Benefits all cells
    cooperator = Circle((0.75, 0.5), 0.08, facecolor='#4DAF4A', 
                       edgecolor='black', linewidth=1.5)
    cheater = Circle((0.75, 0.25), 0.08, facecolor='#E41A1C', 
                    edgecolor='black', linewidth=1.5)
    ax.add_patch(cooperator)
    ax.add_patch(cheater)
    
    ax.text(0.75, 0.5, 'D', ha='center', va='center', 
           fontsize=10, fontweight='bold', color='white')
    ax.text(0.75, 0.25, 'U', ha='center', va='center', 
           fontsize=10, fontweight='bold', color='white')
    
    # Benefit arrows
    arrow2 = FancyArrowPatch((0.6, 0.35), (0.67, 0.47), 
                            arrowstyle='->', mutation_scale=15, 
                            lw=2, color='#4CAF50')
    arrow3 = FancyArrowPatch((0.6, 0.28), (0.67, 0.26), 
                            arrowstyle='->', mutation_scale=15, 
                            lw=2, color='#4CAF50')
    ax.add_patch(arrow2)
    ax.add_patch(arrow3)
    
    ax.text(0.85, 0.5, 'Cooperator\n(produces)', ha='left', va='center', 
           fontsize=8, color='#4DAF4A', fontweight='bold')
    ax.text(0.85, 0.25, 'Cheater\n(exploits)', ha='left', va='center', 
           fontsize=8, color='#E41A1C', fontweight='bold')
    
    # Antibiotic threats
    for i, y in enumerate([0.1, 0.65]):
        amp_symbol = ax.text(0.15 + i*0.6, y, '💊', fontsize=20)
        ax.text(0.2 + i*0.6, y, 'Ampicillin', ha='left', va='center', 
               fontsize=7, style='italic')


def panel_C_fitness_curve(ax):
    """Show fitness vs DAPG concentration with bell-shaped curve."""
    
    # DAPG concentration range
    DD_range = np.linspace(0, 60, 200)
    
    # Gaussian-like fitness function
    # Optimal DAPG around 10-15 (from paper)
    DD_optimal = 13
    sigma = 8  # Width of the peak
    
    # Bell-shaped fitness: peaks at intermediate DAPG
    # Too low: insufficient differentiation (cheaters win)
    # Too high: over-differentiation (population crash)
    base_fitness = 0.3
    peak_fitness = 1.0
    
    fitness = base_fitness + peak_fitness * np.exp(-((DD_range - DD_optimal)**2) / (2 * sigma**2))
    
    # Plot main fitness curve
    ax.fill_between(DD_range, base_fitness, fitness, alpha=0.3, color='#984EA3', 
                   label='Fitness range')
    ax.plot(DD_range, fitness, '-', linewidth=3, color='#984EA3', label='Population fitness')
    
    # Mark optimum
    opt_idx = np.argmax(fitness)
    ax.plot(DD_range[opt_idx], fitness[opt_idx], '*', markersize=20, color='#E41A1C',
           markeredgecolor='black', markeredgewidth=1.5, zorder=10, label='Optimal DAPG')
    ax.axvline(DD_range[opt_idx], color='gray', linestyle='--', linewidth=1.5, alpha=0.6)
    
    # Annotations for regions
    ax.annotate('Too little\ndifferentiation\n(cheaters dominate)', 
               xy=(2, 0.5), fontsize=8, ha='left', va='center',
               bbox=dict(boxstyle='round,pad=0.4', facecolor='#FFCCCC', alpha=0.7))
    
    ax.annotate('Optimal\nbalance', 
               xy=(DD_optimal, fitness[opt_idx] + 0.15), fontsize=9, 
               ha='center', fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.4', facecolor='#90EE90', alpha=0.8))
    
    ax.annotate('Excessive\ndifferentiation\n(pop. crash)', 
               xy=(45, 0.55), fontsize=8, ha='center', va='center',
               bbox=dict(boxstyle='round,pad=0.4', facecolor='#FFE6CC', alpha=0.7))
    
    ax.set_xlabel('DAPG concentration (μM)', fontsize=10, fontweight='bold')
    ax.set_ylabel('Population fitness (relative)', fontsize=10, fontweight='bold')
    ax.set_title('Fitness Landscape: Bell-Shaped Response to DAPG', 
                fontsize=11, fontweight='bold', pad=10)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3, linestyle='--', linewidth=0.5)
    ax.legend(frameon=True, fontsize=8, loc='lower right', fancybox=True, shadow=True)
    
    ax.set_xlim(0, 60)
    ax.set_ylim(0.2, 1.4)


def panel_D_cut_distribution(ax):
    """Show distribution of chromosomal cuts over time."""
    
    # Simulate cut number distribution
    time_points = [0, 10, 20, 30, 40]
    n_cuts = np.arange(0, 21)
    
    # Colors for different times
    colors = plt.cm.Reds(np.linspace(0.3, 1, len(time_points)))
    
    for idx, (t, color) in enumerate(zip(time_points, colors)):
        # Distribution shifts to higher cuts over time
        mean_cuts = 2 + t * 0.4
        std_cuts = 5
        
        # Truncated normal-ish distribution
        dist = np.exp(-((n_cuts - mean_cuts)**2) / (2 * std_cuts**2))
        dist[n_cuts < 0] = 0
        dist[n_cuts > 20] = 0
        dist = dist / np.sum(dist)
        
        # Offset for visibility
        offset = idx * 0.15
        ax.bar(n_cuts, dist + offset, width=0.8, alpha=0.7, 
              color=color, edgecolor='black', linewidth=0.5,
              label=f't={t}')
    
    # Threshold line
    ax.axvline(16, color='red', linestyle='--', linewidth=2, 
              label='Differentiation\nthreshold', zorder=0)
    ax.text(16.5, 0.5, 'Threshold\n(16 cuts)', fontsize=8, 
           color='red', fontweight='bold', va='center')
    
    # Regions
    ax.axvspan(0, 8, alpha=0.1, color='red', label='_nolegend_')
    ax.axvspan(16, 20, alpha=0.1, color='green', label='_nolegend_')
    
    ax.text(4, -0.05, 'Undifferentiated', ha='center', fontsize=8, 
           style='italic', color='#E41A1C')
    ax.text(18, -0.05, 'Differentiated', ha='center', fontsize=8, 
           style='italic', color='#4DAF4A')
    
    ax.set_xlabel('Number of chromosomal cuts', fontsize=10, fontweight='bold')
    ax.set_ylabel('Frequency (offset for clarity)', fontsize=10, fontweight='bold')
    ax.set_title('Temporal Evolution of Cut Distribution', 
                fontsize=11, fontweight='bold', pad=10)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.legend(frameon=False, fontsize=7, loc='upper right')
    ax.set_xlim(-1, 21)
    ax.set_ylim(-0.1, 1.2)


def create_mechanism_figure():
    """Create complete mechanism figure."""
    
    fig = plt.figure(figsize=(14, 10))
    
    gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.25,
                         left=0.06, right=0.97, top=0.94, bottom=0.06)
    
    # Panel A: Mechanism
    ax_a = fig.add_subplot(gs[0, :])
    panel_A_mechanism(ax_a)
    ax_a.text(-0.02, 1.0, 'A', transform=ax_a.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Panel B: Public good
    ax_b = fig.add_subplot(gs[1, 0])
    panel_B_public_good(ax_b)
    ax_b.text(-0.08, 1.0, 'B', transform=ax_b.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Panel C: Fitness curve
    ax_c = fig.add_subplot(gs[1, 1])
    panel_C_fitness_curve(ax_c)
    ax_c.text(-0.12, 1.05, 'C', transform=ax_c.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Main title
    fig.suptitle('BDEC System: Mechanism and Dynamics', 
                fontsize=14, fontweight='bold', y=0.98)
    
    return fig


def main():
    print("\n" + "="*70)
    print("Creating BDEC Mechanism Figure")
    print("="*70 + "\n")
    
    from pathlib import Path
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    print("Generating mechanism schematic...")
    fig = create_mechanism_figure()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'bdec_mechanism.{ext}'
        fig.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()
    
    print("\n" + "="*70)
    print("Mechanism figure complete!")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
