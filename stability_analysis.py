#!/usr/bin/env python3
"""
Stability analysis and bifurcation diagrams for BDEC model.

Analyzes:
- Equilibrium points
- Stability of steady states
- Bifurcation behavior as parameters change
- Phase portraits
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve
from scipy.linalg import eig
from pathlib import Path
from bdec_model import BDECModel

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


def find_equilibrium(model):
    """
    Find equilibrium point where dc/dt = 0.
    """
    n = model.n
    
    # Initial guess: steady state with some differentiation
    c0_guess = np.zeros(n + 1)
    c0_guess[0] = model.params['k'] * 0.3
    c0_guess[10] = model.params['k'] * 0.5
    c0_guess[20] = model.params['k'] * 0.2
    
    # Solve for equilibrium
    def equilibrium_condition(c):
        dcdt = model.ode_system(0, c)
        return dcdt
    
    try:
        c_eq = fsolve(equilibrium_condition, c0_guess, xtol=1e-6)
        
        # Check if solution is valid
        if np.any(c_eq < -1e-6) or np.sum(c_eq) < 1e-10:
            return None
        
        # Verify it's actually an equilibrium
        dcdt = model.ode_system(0, c_eq)
        residual = np.max(np.abs(dcdt))
        
        if residual > 1e-4:
            return None
        
        return c_eq
    except:
        return None


def compute_jacobian(model, c_eq):
    """
    Compute Jacobian matrix at equilibrium point.
    """
    n = model.n
    epsilon = 1e-6
    
    J = np.zeros((n+1, n+1))
    
    # Numerical differentiation
    f0 = model.ode_system(0, c_eq)
    
    for i in range(n+1):
        c_perturb = c_eq.copy()
        c_perturb[i] += epsilon
        f_perturb = model.ode_system(0, c_perturb)
        J[:, i] = (f_perturb - f0) / epsilon
    
    return J


def analyze_stability(model, c_eq):
    """
    Analyze stability of equilibrium using eigenvalues of Jacobian.
    """
    J = compute_jacobian(model, c_eq)
    eigenvalues = eig(J)[0]
    
    # Real parts determine stability
    max_real = np.max(np.real(eigenvalues))
    
    is_stable = max_real < 0
    
    return {
        'eigenvalues': eigenvalues,
        'max_real_eigenvalue': max_real,
        'is_stable': is_stable,
        'jacobian': J
    }


def bifurcation_diagram(param_name, param_range, output_dir):
    """
    Create bifurcation diagram showing equilibria as parameter varies.
    """
    print(f"\nBifurcation analysis: {param_name}")
    print("-" * 60)
    
    model = BDECModel()
    
    stable_points = []
    unstable_points = []
    
    for val in param_range:
        model.params[param_name] = val
        
        if param_name == 'n':
            model.n = int(val)
            model._compute_transition_matrix()
        
        # Find equilibrium
        c_eq = find_equilibrium(model)
        
        if c_eq is not None:
            # Analyze stability
            stability = analyze_stability(model, c_eq)
            
            # Compute relevant quantities
            total = np.sum(c_eq)
            frac_undiff = np.sum(c_eq[0:8]) / (total + 1e-10)
            frac_diff = np.sum(c_eq[16:min(model.n+1, 21)]) / (total + 1e-10)
            
            point_data = {
                'param_value': val,
                'total_density': total,
                'frac_undiff': frac_undiff,
                'frac_diff': frac_diff,
                'max_eigenvalue': stability['max_real_eigenvalue']
            }
            
            if stability['is_stable']:
                stable_points.append(point_data)
            else:
                unstable_points.append(point_data)
    
    print(f"  Found {len(stable_points)} stable equilibria")
    print(f"  Found {len(unstable_points)} unstable equilibria")
    
    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(8, 6))
    
    # Total density
    ax = axes[0, 0]
    if stable_points:
        vals = [p['param_value'] for p in stable_points]
        dens = [p['total_density'] for p in stable_points]
        ax.plot(vals, dens, 'o-', color='#4DAF4A', label='Stable', markersize=4)
    if unstable_points:
        vals = [p['param_value'] for p in unstable_points]
        dens = [p['total_density'] for p in unstable_points]
        ax.plot(vals, dens, 'x--', color='#E41A1C', label='Unstable', markersize=4)
    
    ax.set_xlabel(param_name, fontweight='bold')
    ax.set_ylabel('Total density', fontweight='bold')
    ax.set_title('A. Equilibrium Density', fontweight='bold', loc='left')
    ax.legend(frameon=False, fontsize=7)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    
    # Fraction differentiated
    ax = axes[0, 1]
    if stable_points:
        vals = [p['param_value'] for p in stable_points]
        fracs = [p['frac_diff'] for p in stable_points]
        ax.plot(vals, fracs, 'o-', color='#4DAF4A', markersize=4)
    if unstable_points:
        vals = [p['param_value'] for p in unstable_points]
        fracs = [p['frac_diff'] for p in unstable_points]
        ax.plot(vals, fracs, 'x--', color='#E41A1C', markersize=4)
    
    ax.set_xlabel(param_name, fontweight='bold')
    ax.set_ylabel('Fraction differentiated', fontweight='bold')
    ax.set_title('B. Differentiation Level', fontweight='bold', loc='left')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    ax.set_ylim([0, 1])
    
    # Composition
    ax = axes[1, 0]
    if stable_points:
        vals = [p['param_value'] for p in stable_points]
        undiff = [p['frac_undiff'] for p in stable_points]
        diff = [p['frac_diff'] for p in stable_points]
        inter = [1 - u - d for u, d in zip(undiff, diff)]
        
        ax.fill_between(vals, 0, undiff, alpha=0.7, label='Undiff', color='#E41A1C')
        ax.fill_between(vals, undiff, [u+i for u,i in zip(undiff, inter)], 
                       alpha=0.7, label='Inter', color='#FDB462')
        ax.fill_between(vals, [u+i for u,i in zip(undiff, inter)], 1,
                       alpha=0.7, label='Diff', color='#4DAF4A')
    
    ax.set_xlabel(param_name, fontweight='bold')
    ax.set_ylabel('Population fraction', fontweight='bold')
    ax.set_title('C. Population Composition', fontweight='bold', loc='left')
    ax.legend(frameon=False, fontsize=7, loc='best')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_ylim([0, 1])
    
    # Max eigenvalue (stability indicator)
    ax = axes[1, 1]
    if stable_points:
        vals = [p['param_value'] for p in stable_points]
        eigs = [p['max_eigenvalue'] for p in stable_points]
        ax.plot(vals, eigs, 'o-', color='#4DAF4A', markersize=4)
    if unstable_points:
        vals = [p['param_value'] for p in unstable_points]
        eigs = [p['max_eigenvalue'] for p in unstable_points]
        ax.plot(vals, eigs, 'x--', color='#E41A1C', markersize=4)
    
    ax.axhline(0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.set_xlabel(param_name, fontweight='bold')
    ax.set_ylabel('Max Re(λ)', fontweight='bold')
    ax.set_title('D. Leading Eigenvalue', fontweight='bold', loc='left')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'bifurcation_{param_name}.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()
    
    return stable_points, unstable_points


def phase_portrait_2D(output_dir):
    """
    Create 2D phase portraits for simplified system.
    Projects full system onto U-D plane.
    """
    print("\nGenerating phase portraits")
    print("-" * 60)
    
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
    
    conditions = [
        {'DD': 1, 'title': 'Low DAPG'},
        {'DD': 10, 'title': 'Optimal DAPG'},
        {'DD': 100, 'title': 'High DAPG'}
    ]
    
    for ax, condition in zip(axes, conditions):
        print(f"  {condition['title']}...")
        
        model = BDECModel()
        model.params.update(condition)
        
        # Create grid of initial conditions
        u_range = np.linspace(0, model.params['k'], 15)
        d_range = np.linspace(0, model.params['k'], 15)
        
        # Store trajectories
        trajectories = []
        
        for u0 in u_range[::2]:
            for d0 in d_range[::2]:
                if u0 + d0 > model.params['k']:
                    continue
                
                # Initial condition: distribute density
                c_init = np.zeros(model.n + 1)
                c_init[0] = u0  # Undifferentiated
                c_init[20] = d0  # Differentiated
                
                if np.sum(c_init) < 1e-8:
                    continue
                
                # Simulate short trajectory
                try:
                    result = model.simulate(t_span=(0, 10), initial_condition=c_init)
                    
                    # Extract U and D over time
                    u_traj = np.sum(result.y[0:8, :], axis=0)
                    d_traj = np.sum(result.y[16:, :], axis=0)
                    
                    trajectories.append((u_traj, d_traj))
                    
                    # Plot trajectory
                    ax.plot(u_traj, d_traj, '-', linewidth=0.5, color='gray', alpha=0.3)
                    ax.plot(u_traj[0], d_traj[0], 'o', markersize=3, color='#377EB8')
                    ax.plot(u_traj[-1], d_traj[-1], 's', markersize=3, color='#E41A1C')
                except:
                    continue
        
        ax.set_xlabel('Undifferentiated (U)', fontweight='bold', fontsize=9)
        ax.set_ylabel('Differentiated (D)', fontweight='bold', fontsize=9)
        ax.set_title(condition['title'], fontweight='bold', fontsize=10)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(alpha=0.3)
        ax.set_xlim([0, model.params['k']])
        ax.set_ylim([0, model.params['k']])
        ax.set_aspect('equal')
        
        # Add legend
        if ax == axes[0]:
            from matplotlib.lines import Line2D
            legend_elements = [
                Line2D([0], [0], marker='o', color='w', markerfacecolor='#377EB8',
                      markersize=5, label='Initial'),
                Line2D([0], [0], marker='s', color='w', markerfacecolor='#E41A1C',
                      markersize=5, label='Final'),
                Line2D([0], [0], color='gray', linewidth=1, alpha=0.5, label='Trajectory')
            ]
            ax.legend(handles=legend_elements, frameon=False, fontsize=7, loc='upper right')
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'phase_portraits.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def analyze_single_equilibrium(output_dir):
    """
    Detailed analysis of equilibrium for default parameters.
    """
    print("\nAnalyzing equilibrium at default parameters")
    print("-" * 60)
    
    model = BDECModel()
    
    # Find equilibrium
    c_eq = find_equilibrium(model)
    
    if c_eq is None:
        print("  ⚠ No equilibrium found")
        return
    
    # Analyze stability
    stability = analyze_stability(model, c_eq)
    
    print(f"  Total density: {np.sum(c_eq):.6f}")
    print(f"  Undifferentiated: {np.sum(c_eq[0:8]):.6f}")
    print(f"  Intermediate: {np.sum(c_eq[8:16]):.6f}")
    print(f"  Differentiated: {np.sum(c_eq[16:]):.6f}")
    print(f"  Max eigenvalue: {stability['max_real_eigenvalue']:.6f}")
    print(f"  Stable: {stability['is_stable']}")
    
    # Plot eigenvalue spectrum
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.5))
    
    # Eigenvalues in complex plane
    ax = axes[0]
    eigenvals = stability['eigenvalues']
    ax.plot(np.real(eigenvals), np.imag(eigenvals), 'o', markersize=6, color='#377EB8')
    ax.axvline(0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.axhline(0, color='gray', linestyle='--', linewidth=1, alpha=0.5)
    ax.set_xlabel('Re(λ)', fontweight='bold')
    ax.set_ylabel('Im(λ)', fontweight='bold')
    ax.set_title('A. Eigenvalue Spectrum', fontweight='bold', loc='left')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    
    # Equilibrium distribution
    ax = axes[1]
    ax.bar(range(len(c_eq)), c_eq, color='#4DAF4A', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax.set_xlabel('Number of cuts (x)', fontweight='bold')
    ax.set_ylabel('Cell density', fontweight='bold')
    ax.set_title('B. Equilibrium Distribution', fontweight='bold', loc='left')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    # Highlight regions
    ax.axvspan(0, 7.5, alpha=0.1, color='red', label='Undiff')
    ax.axvspan(7.5, 15.5, alpha=0.1, color='orange', label='Inter')
    ax.axvspan(15.5, 20, alpha=0.1, color='green', label='Diff')
    ax.legend(frameon=False, fontsize=7)
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'equilibrium_analysis.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def main():
    print("\n" + "="*70)
    print("BDEC Model - Stability Analysis")
    print("="*70)
    
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Analyze default equilibrium
    analyze_single_equilibrium(output_dir)
    
    # Create bifurcation diagrams
    print("\nGenerating bifurcation diagrams...")
    bifurcation_diagram('DD', np.logspace(-1, 2.5, 30), output_dir)
    bifurcation_diagram('alpha', np.logspace(-1, 1.5, 30), output_dir)
    bifurcation_diagram('A', np.logspace(0, 2.5, 30), output_dir)
    
    # Phase portraits
    phase_portrait_2D(output_dir)
    
    print("\n" + "="*70)
    print("Stability analysis complete!")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
