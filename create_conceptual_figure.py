#!/usr/bin/env python3
"""
Create key conceptual figure: Biphasic vs Monophasic Differentiation

Shows:
(A) Schematic diagrams of differentiation circuits
(B) Fitness landscapes comparing monophasic vs biphasic systems
(C) Optimal differentiation rates
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
from matplotlib.patches import ConnectionPatch
import matplotlib.lines as mlines

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['font.family'] = 'sans-serif'


def draw_cell_schematic(ax, x, y, label, color, size=0.08):
    """Draw a circular cell with label."""
    circle = Circle((x, y), size, color=color, ec='black', lw=1.5, zorder=3)
    ax.add_patch(circle)
    ax.text(x, y, label, ha='center', va='center', fontsize=12, 
            fontweight='bold', color='white' if color != 'white' else 'black', zorder=4)
    return circle


def draw_arrow(ax, x1, y1, x2, y2, label='', style='simple', color='black', lw=2):
    """Draw arrow between points with optional label."""
    arrow = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle='->' if style == 'simple' else '-|>',
        mutation_scale=20,
        lw=lw,
        color=color,
        zorder=2
    )
    ax.add_patch(arrow)
    
    # Add label in middle of arrow
    if label:
        mid_x, mid_y = (x1 + x2) / 2, (y1 + y2) / 2
        # Offset label perpendicular to arrow
        dx, dy = x2 - x1, y2 - y1
        length = np.sqrt(dx**2 + dy**2)
        offset_x, offset_y = -dy / length * 0.05, dx / length * 0.05
        
        ax.text(mid_x + offset_x, mid_y + offset_y, label, 
               ha='center', va='center', fontsize=9, 
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                        edgecolor='none', alpha=0.8))


def panel_A_monophasic(ax):
    """Draw monophasic differentiation schematic."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    
    # Title
    ax.text(0.5, 0.95, 'Monophasic\n(No Public Good)', 
           ha='center', va='top', fontsize=11, fontweight='bold')
    
    # Stem cell
    draw_cell_schematic(ax, 0.25, 0.5, 'S', '#E41A1C', size=0.1)
    
    # Differentiated cell
    draw_cell_schematic(ax, 0.75, 0.5, 'D', '#4DAF4A', size=0.1)
    
    # Self-renewal (circular arrow)
    from matplotlib.patches import Arc
    arc = Arc((0.25, 0.5), 0.25, 0.25, angle=0, theta1=45, theta2=315, 
             color='black', lw=2)
    ax.add_patch(arc)
    ax.annotate('', xy=(0.35, 0.62), xytext=(0.37, 0.60),
               arrowprops=dict(arrowstyle='->', lw=2, color='black'))
    ax.text(0.25, 0.72, r'$1-\alpha$', ha='center', va='bottom', fontsize=10)
    
    # Differentiation arrow
    draw_arrow(ax, 0.35, 0.5, 0.65, 0.5, label=r'$\alpha$', lw=2.5)
    
    # Death arrow for D
    draw_arrow(ax, 0.85, 0.5, 0.95, 0.5, label=r'$\beta$', 
              color='red', lw=2, style='simple')
    ax.text(0.95, 0.5, '×', ha='left', va='center', fontsize=20, color='red')
    
    # Annotations
    ax.text(0.25, 0.3, 'No death\n(β = 0)', ha='center', va='top', 
           fontsize=8, style='italic', color='#666')
    ax.text(0.75, 0.3, 'Dies\n(β > 0)', ha='center', va='top', 
           fontsize=8, style='italic', color='#666')
    
    # Box around system
    rect = Rectangle((0.05, 0.15), 0.9, 0.7, fill=False, 
                     edgecolor='gray', lw=1, linestyle='--', alpha=0.5)
    ax.add_patch(rect)


def panel_B_biphasic(ax):
    """Draw biphasic differentiation schematic."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    
    # Title
    ax.text(0.5, 0.95, 'Biphasic\n(With Public Good)', 
           ha='center', va='top', fontsize=11, fontweight='bold')
    
    # Stem cell
    draw_cell_schematic(ax, 0.25, 0.6, 'S', '#E41A1C', size=0.1)
    
    # Differentiated cell
    draw_cell_schematic(ax, 0.75, 0.6, 'D', '#4DAF4A', size=0.1)
    
    # Self-renewal (circular arrow)
    from matplotlib.patches import Arc
    arc = Arc((0.25, 0.6), 0.25, 0.25, angle=0, theta1=45, theta2=315, 
             color='black', lw=2)
    ax.add_patch(arc)
    ax.annotate('', xy=(0.35, 0.72), xytext=(0.37, 0.70),
               arrowprops=dict(arrowstyle='->', lw=2, color='black'))
    ax.text(0.25, 0.82, r'$1-\alpha$', ha='center', va='bottom', fontsize=10)
    
    # Differentiation arrow
    draw_arrow(ax, 0.35, 0.6, 0.65, 0.6, label=r'$\alpha$', lw=2.5)
    
    # Death arrow for D
    draw_arrow(ax, 0.85, 0.6, 0.95, 0.6, label=r'$\beta$', 
              color='red', lw=2, style='simple')
    ax.text(0.95, 0.6, '×', ha='left', va='center', fontsize=20, color='red')
    
    # PUBLIC GOOD - The key difference!
    # D produces public good
    draw_arrow(ax, 0.75, 0.48, 0.75, 0.28, label='', color='#4DAF4A', lw=2)
    
    # Public good cloud
    from matplotlib.patches import Ellipse
    cloud = Ellipse((0.5, 0.2), 0.6, 0.15, color='#B3E5B3', 
                   alpha=0.3, ec='#4DAF4A', lw=1.5)
    ax.add_patch(cloud)
    ax.text(0.5, 0.2, 'Public Good', ha='center', va='center', 
           fontsize=9, fontweight='bold', color='#2E7D32')
    
    # Benefit arrows back to S
    draw_arrow(ax, 0.4, 0.25, 0.25, 0.48, label='', 
              color='#4DAF4A', lw=2, style='simple')
    
    # Annotations
    ax.text(0.25, 0.4, 'Benefits from\npublic good', ha='center', va='top', 
           fontsize=8, style='italic', color='#2E7D32', fontweight='bold')
    ax.text(0.75, 0.4, 'Produces\npublic good', ha='center', va='top', 
           fontsize=8, style='italic', color='#2E7D32', fontweight='bold')
    
    # Box around system
    rect = Rectangle((0.05, 0.05), 0.9, 0.85, fill=False, 
                     edgecolor='gray', lw=1, linestyle='--', alpha=0.5)
    ax.add_patch(rect)


def panel_C_fitness_landscapes(ax):
    """Plot fitness landscapes for monophasic vs biphasic."""
    
    # Differentiation rate range
    alpha = np.linspace(0, 1, 100)
    
    # Monophasic: fitness decreases with differentiation
    # Simple model: W = (1-α) - β*α (differentiation is costly)
    beta = 0.5
    fitness_mono = 1 - alpha * (1 + beta)
    
    # Biphasic: fitness has optimum at intermediate α
    # Model: W = (1-α) - β*α + benefit(α) where benefit is saturating
    benefit_strength = 1.5
    benefit = benefit_strength * alpha / (0.3 + alpha)
    fitness_bi = 1 - alpha * (1 + beta) + benefit
    
    # Plot
    ax.plot(alpha, fitness_mono, '-', linewidth=3, color='#377EB8', 
           label='Monophasic', zorder=3)
    ax.plot(alpha, fitness_bi, '-', linewidth=3, color='#E41A1C', 
           label='Biphasic', zorder=3)
    
    # Mark optimal points
    opt_mono = 0
    opt_bi = alpha[np.argmax(fitness_bi)]
    
    ax.plot(opt_mono, fitness_mono[0], 'o', markersize=12, 
           color='#377EB8', markeredgecolor='black', 
           markeredgewidth=2, zorder=4, label=f'Optimum (α={opt_mono:.2f})')
    ax.plot(opt_bi, np.max(fitness_bi), 'o', markersize=12, 
           color='#E41A1C', markeredgecolor='black', 
           markeredgewidth=2, zorder=4, label=f'Optimum (α={opt_bi:.2f})')
    
    # Vertical lines to optimum
    ax.axvline(opt_mono, color='#377EB8', linestyle='--', 
              linewidth=1, alpha=0.5, zorder=1)
    ax.axvline(opt_bi, color='#E41A1C', linestyle='--', 
              linewidth=1, alpha=0.5, zorder=1)
    
    # Labels and styling
    ax.set_xlabel('Differentiation rate (α)', fontsize=10, fontweight='bold')
    ax.set_ylabel('Fitness (population growth)', fontsize=10, fontweight='bold')
    ax.set_title('Fitness Landscapes', fontsize=11, fontweight='bold', pad=10)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3, linestyle='--', linewidth=0.5)
    ax.legend(frameon=False, fontsize=8, loc='best')
    
    # Annotations
    ax.annotate('No differentiation\nis optimal', 
               xy=(opt_mono, fitness_mono[0]), xytext=(0.15, 0.3),
               arrowprops=dict(arrowstyle='->', lw=1.5, color='#377EB8'),
               fontsize=8, color='#377EB8', fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                        edgecolor='#377EB8', alpha=0.8))
    
    ax.annotate('Intermediate α\nis optimal', 
               xy=(opt_bi, np.max(fitness_bi)), xytext=(0.65, 1.4),
               arrowprops=dict(arrowstyle='->', lw=1.5, color='#E41A1C'),
               fontsize=8, color='#E41A1C', fontweight='bold',
               bbox=dict(boxstyle='round,pad=0.3', facecolor='white', 
                        edgecolor='#E41A1C', alpha=0.8))
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 2)


def panel_D_cost_benefit(ax):
    """Show cost vs benefit tradeoff."""
    
    alpha = np.linspace(0, 1, 100)
    
    # Cost: linear increase with α
    cost = 1.5 * alpha
    
    # Benefit: saturating function
    benefit = 1.2 * alpha / (0.3 + alpha)
    
    # Net fitness
    net = benefit - cost
    
    # Plot
    ax.plot(alpha, cost, '--', linewidth=2.5, color='red', 
           label='Cost (death)', alpha=0.8)
    ax.plot(alpha, benefit, '--', linewidth=2.5, color='green', 
           label='Benefit (public good)', alpha=0.8)
    ax.plot(alpha, net, '-', linewidth=3, color='#E41A1C', 
           label='Net fitness', zorder=3)
    
    # Mark optimum
    opt_idx = np.argmax(net)
    ax.plot(alpha[opt_idx], net[opt_idx], '*', markersize=18, 
           color='gold', markeredgecolor='black', 
           markeredgewidth=2, zorder=4, label='Optimum')
    
    ax.axhline(0, color='gray', linestyle='-', linewidth=1, alpha=0.3)
    ax.axvline(alpha[opt_idx], color='#E41A1C', linestyle=':', 
              linewidth=2, alpha=0.5)
    
    # Labels
    ax.set_xlabel('Differentiation rate (α)', fontsize=10, fontweight='bold')
    ax.set_ylabel('Effect on fitness', fontsize=10, fontweight='bold')
    ax.set_title('Cost-Benefit Tradeoff', fontsize=11, fontweight='bold', pad=10)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3, linestyle='--', linewidth=0.5)
    ax.legend(frameon=False, fontsize=8, loc='best')
    
    ax.set_xlim(0, 1)
    ax.set_ylim(-1, 1.5)
    
    # Shade regions
    ax.fill_between(alpha, 0, net, where=(net > 0), 
                   alpha=0.2, color='green', label='_nolegend_')
    ax.fill_between(alpha, 0, net, where=(net < 0), 
                   alpha=0.2, color='red', label='_nolegend_')


def create_main_figure():
    """Create complete figure with all panels."""
    
    fig = plt.figure(figsize=(12, 8))
    
    # Create grid
    gs = fig.add_gridspec(2, 2, hspace=0.35, wspace=0.3,
                         left=0.08, right=0.95, top=0.93, bottom=0.08)
    
    # Panel A: Monophasic schematic
    ax_a = fig.add_subplot(gs[0, 0])
    panel_A_monophasic(ax_a)
    ax_a.text(-0.1, 1.05, 'A', transform=ax_a.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Panel B: Biphasic schematic
    ax_b = fig.add_subplot(gs[0, 1])
    panel_B_biphasic(ax_b)
    ax_b.text(-0.1, 1.05, 'B', transform=ax_b.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Panel C: Fitness landscapes
    ax_c = fig.add_subplot(gs[1, 0])
    panel_C_fitness_landscapes(ax_c)
    ax_c.text(-0.15, 1.05, 'C', transform=ax_c.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Panel D: Cost-benefit
    ax_d = fig.add_subplot(gs[1, 1])
    panel_D_cost_benefit(ax_d)
    ax_d.text(-0.15, 1.05, 'D', transform=ax_d.transAxes, 
             fontsize=16, fontweight='bold', va='top')
    
    # Main title
    fig.suptitle('Biphasic vs Monophasic Differentiation Circuits', 
                fontsize=14, fontweight='bold', y=0.98)
    
    return fig


def main():
    print("\n" + "="*70)
    print("Creating Key Conceptual Figure")
    print("="*70 + "\n")
    
    from pathlib import Path
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Create figure
    print("Generating schematic...")
    fig = create_main_figure()
    
    # Save
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'biphasic_monophasic_concept.{ext}'
        fig.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()
    
    print("\n" + "="*70)
    print("Figure complete!")
    print("="*70 + "\n")
    
    print("Key concepts illustrated:")
    print("  • Monophasic: Differentiation (α) is always costly → α=0 optimal")
    print("  • Biphasic: Public good creates benefit → intermediate α optimal")
    print("  • Cost-benefit tradeoff determines optimal differentiation rate")
    print("  • BDEC system is biphasic: cheater suppression as public good")


if __name__ == '__main__':
    main()
