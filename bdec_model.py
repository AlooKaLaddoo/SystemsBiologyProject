#!/usr/bin/env python3
"""
BDEC Mathematical Model - Python Implementation

Implements the ODE system from the Cell paper modeling:
- Undifferentiated cells (U) with varying numbers of chromosomal cuts (x = 0 to n)
- Differentiated cells (D) producing public goods
- Cheater cells (C) exploiting public goods without contributing
- Nutrient competition and growth dynamics

Based on model_example.nb and model_scanning.m
"""

import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import binom, hypergeom
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

# Set plotting defaults
plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


class BDECModel:
    """
    BDEC synthetic differentiation circuit model.
    
    Tracks cell populations with different numbers of chromosomal cuts (0 to n).
    Models growth, differentiation, and competition dynamics.
    """
    
    def __init__(self, params=None):
        """Initialize model with parameters."""
        # Default parameters from model_scanning.m
        self.default_params = {
            'W': 0,           # Waste product concentration
            'A': 100,         # Antibiotic concentration
            'DD': 10,         # DAPG inducer concentration
            'kD': 30,         # DAPG half-saturation constant
            'kc': 0.1,        # Waste production coefficient
            'kW0': 0.1,       # Basal growth rate (waste)
            'KW': 10,         # Waste half-saturation constant
            'kuc': 500,       # Undifferentiated cell cost
            'kA0': 0,         # Basal growth rate (antibiotic)
            'KA': 1,          # Antibiotic half-saturation constant
            'alpha': 2,       # Differentiation rate coefficient
            'nD': 2,          # Hill coefficient for DAPG induction
            'k': 0.2,         # Carrying capacity coefficient
            'c0': 0.00002,    # Initial cell density
            'mu0': 0.375,     # Maximum growth rate
            'n': 20,          # Maximum number of chromosomal cuts
            'tmax': 40        # Maximum simulation time
        }
        
        if params:
            self.default_params.update(params)
        
        self.params = self.default_params.copy()
        self.n = int(self.params['n'])
        
        # Precompute transition probability matrix P
        self._compute_transition_matrix()
        
    def _compute_transition_matrix(self):
        """
        Compute P(x cuts post-division | y cuts pre-division).
        
        Uses binomial and hypergeometric distributions to model:
        1. Binomial: segregation of cuts during division
        2. Hypergeometric: sampling of cuts into daughter cells
        """
        n = self.n
        P = np.zeros((n+1, n+1))
        
        for y in range(n+1):
            for x in range(n+1):
                # Sum over possible intermediate states z
                prob_sum = 0
                for z in range(n+1):
                    # Binomial: P(z cuts inherited from y)
                    binom_prob = binom.pmf(z, n, y/n if n > 0 else 0)
                    # Hypergeometric: P(x cuts in one daughter | y+z total)
                    hyper_prob = hypergeom.pmf(x, 2*n, y+z, n)
                    prob_sum += binom_prob * hyper_prob
                
                P[x, y] = prob_sum
        
        self.P = P
        
    def _compute_switching_matrix(self):
        """
        Compute S matrix for differentiation switching.
        
        S[x,y] represents switching from state y to state x during differentiation.
        Only adjacent states (y -> y or y -> y-1) are allowed.
        """
        n = self.n
        S = np.zeros((n+1, n+1))
        
        for y in range(n+1):
            for x in range(n+1):
                if -1 <= y - x <= 0:  # Only allow y -> y or y -> y-1
                    sign = np.sign(2 * (x - y) - 1)
                    S[x, y] = sign * (n - y)
        
        self.S = S
        
    def h1(self, x, k0, k):
        """Helper function for growth rate (increasing with x)."""
        return k0 + x / (k + x)
    
    def h2(self, x, k0, k):
        """Helper function for growth rate (decreasing with x)."""
        return k0 + k / (k + x)
    
    def mu(self, x):
        """
        Growth rate as function of cut number x.
        
        Depends on:
        - Waste product W (negative effect)
        - Antibiotic A (negative effect, worse for undifferentiated cells)
        """
        p = self.params
        
        # Effective waste (includes production by cells with x cuts)
        W_eff = p['W'] / p['KW'] + p['kc'] * x
        
        # Effective antibiotic resistance (worse for undifferentiated cells)
        kA_eff = 1 + p['kuc'] * (p['n'] - x)
        
        # Combined growth rate
        growth = p['mu0'] * self.h1(W_eff, p['kW0'], 1) * \
                 self.h2(p['A'] / p['KA'], p['kA0'], kA_eff)
        
        return growth
    
    def f_DAPG(self, DD):
        """
        DAPG induction function (Hill equation).
        
        Returns fraction of cells induced to differentiate.
        """
        p = self.params
        ratio = (DD / p['kD']) ** p['nD']
        return ratio / (1 + ratio)
    
    def ode_system(self, t, c):
        """
        ODE system: dc/dt for each state x.
        
        Args:
            t: time
            c: concentration vector [c[0], c[1], ..., c[n]]
        
        Returns:
            dcdt: derivative vector
        """
        p = self.params
        n = self.n
        
        # Compute growth rate vector
        mu_vec = np.array([self.mu(x) for x in range(n+1)])
        
        # Diagonal matrix of growth rates
        M = np.diag(mu_vec)
        
        # Total cell density
        c_total = np.sum(c)
        
        # Logistic growth factor
        if c_total > 0:
            logistic = 1 - c_total / p['k']
        else:
            logistic = 1
        
        # Differentiation induction
        f_diff = self.f_DAPG(p['DD'])
        
        # Compute derivative
        # dc/dt = logistic * (P + alpha*f*S) * M * c
        transition = self.P + p['alpha'] * f_diff * self.S
        dcdt = logistic * transition @ M @ c
        
        return dcdt
    
    def simulate(self, t_span=None, initial_condition=None):
        """
        Simulate the ODE system.
        
        Args:
            t_span: tuple (t0, tf) for simulation time
            initial_condition: array of initial concentrations
        
        Returns:
            result: scipy.integrate.solve_ivp result object
        """
        p = self.params
        n = self.n
        
        # Default time span
        if t_span is None:
            t_span = (0, p['tmax'])
        
        # Default initial condition: all cells in state x=0
        if initial_condition is None:
            c_init = np.zeros(n+1)
            c_init[0] = p['c0']
        else:
            c_init = initial_condition
        
        # Recompute matrices
        self._compute_switching_matrix()
        
        # Solve ODE system
        result = solve_ivp(
            self.ode_system,
            t_span,
            c_init,
            method='LSODA',
            dense_output=True,
            max_step=0.1
        )
        
        return result
    
    def plot_dynamics(self, result, output_file=None):
        """
        Plot cell population dynamics over time.
        
        Shows:
        - Total cell density
        - Distribution across cut states
        - Undifferentiated vs differentiated populations
        """
        t = result.t
        c = result.y
        n = self.n
        
        fig, axes = plt.subplots(2, 2, figsize=(7, 6))
        
        # Plot 1: Total cell density
        ax = axes[0, 0]
        c_total = np.sum(c, axis=0)
        ax.plot(t, c_total, 'k-', linewidth=2)
        ax.set_xlabel('Time', fontweight='bold')
        ax.set_ylabel('Total cell density', fontweight='bold')
        ax.set_title('Population Growth', fontweight='bold')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(alpha=0.3)
        
        # Plot 2: Stacked area plot of cut states
        ax = axes[0, 1]
        # Group states: 0-5 (undifferentiated), 6-15 (intermediate), 16-20 (differentiated)
        c_undiff = np.sum(c[0:6, :], axis=0)
        c_inter = np.sum(c[6:16, :], axis=0)
        c_diff = np.sum(c[16:, :], axis=0)
        
        ax.fill_between(t, 0, c_undiff, alpha=0.7, label='Undiff (0-5 cuts)', color='#E41A1C')
        ax.fill_between(t, c_undiff, c_undiff + c_inter, alpha=0.7, 
                       label='Inter (6-15 cuts)', color='#377EB8')
        ax.fill_between(t, c_undiff + c_inter, c_undiff + c_inter + c_diff, 
                       alpha=0.7, label='Diff (16-20 cuts)', color='#4DAF4A')
        
        ax.set_xlabel('Time', fontweight='bold')
        ax.set_ylabel('Cell density', fontweight='bold')
        ax.set_title('Population Composition', fontweight='bold')
        ax.legend(frameon=False, fontsize=7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(alpha=0.3)
        
        # Plot 3: Heatmap of states over time
        ax = axes[1, 0]
        # Subsample for visualization
        t_sub = np.linspace(0, t[-1], 100)
        c_sub = result.sol(t_sub)
        
        im = ax.imshow(c_sub, aspect='auto', origin='lower', 
                      extent=[0, t[-1], 0, n], cmap='viridis')
        ax.set_xlabel('Time', fontweight='bold')
        ax.set_ylabel('Number of cuts (x)', fontweight='bold')
        ax.set_title('State Distribution Heatmap', fontweight='bold')
        plt.colorbar(im, ax=ax, label='Density')
        
        # Plot 4: Fraction differentiated over time
        ax = axes[1, 1]
        frac_undiff = c_undiff / (c_total + 1e-10)
        frac_diff = c_diff / (c_total + 1e-10)
        
        ax.plot(t, frac_undiff, '-', linewidth=2, label='Undifferentiated', color='#E41A1C')
        ax.plot(t, frac_diff, '-', linewidth=2, label='Differentiated', color='#4DAF4A')
        ax.set_xlabel('Time', fontweight='bold')
        ax.set_ylabel('Fraction of population', fontweight='bold')
        ax.set_title('Differentiation Dynamics', fontweight='bold')
        ax.legend(frameon=False)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(alpha=0.3)
        ax.set_ylim([0, 1])
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=300, bbox_inches='tight')
            print(f"✓ Saved: {output_file}")
        
        return fig
    
    def parameter_scan(self, param_name, param_values, metric='final_density'):
        """
        Scan over parameter values and compute metric.
        
        Args:
            param_name: parameter to vary
            param_values: array of values to test
            metric: 'final_density', 'max_density', or 'frac_diff'
        
        Returns:
            results: dict with parameter values and metric values
        """
        results = []
        
        for val in param_values:
            # Set parameter
            self.params[param_name] = val
            
            # Simulate
            result = self.simulate()
            
            # Compute metric
            c_total = np.sum(result.y, axis=0)
            
            if metric == 'final_density':
                metric_val = c_total[-1]
            elif metric == 'max_density':
                metric_val = np.max(c_total)
            elif metric == 'frac_diff':
                c_diff = np.sum(result.y[16:, :], axis=0)
                metric_val = c_diff[-1] / (c_total[-1] + 1e-10)
            else:
                metric_val = c_total[-1]
            
            results.append({
                'parameter': param_name,
                'value': val,
                'metric': metric,
                'metric_value': metric_val
            })
        
        # Reset parameter
        self.params[param_name] = self.default_params[param_name]
        
        return pd.DataFrame(results)


def run_example_simulation():
    """Run example simulation matching model_example.nb."""
    print("\n" + "="*60)
    print("BDEC Model - Example Simulation")
    print("="*60 + "\n")
    
    # Initialize model with default parameters
    model = BDECModel()
    
    print("Parameters:")
    for key, val in model.params.items():
        print(f"  {key:8s} = {val}")
    
    print("\nRunning simulation...")
    result = model.simulate()
    
    print(f"✓ Simulation complete")
    print(f"  Time points: {len(result.t)}")
    print(f"  Final time: {result.t[-1]:.2f}")
    print(f"  Initial density: {np.sum(result.y[:, 0]):.6f}")
    print(f"  Final density: {np.sum(result.y[:, -1]):.6f}")
    
    # Compute fractions
    c_total = np.sum(result.y, axis=0)
    c_undiff = np.sum(result.y[0:6, :], axis=0)
    c_diff = np.sum(result.y[16:, :], axis=0)
    
    print(f"\nFinal composition:")
    print(f"  Undifferentiated (0-5 cuts): {100*c_undiff[-1]/c_total[-1]:.1f}%")
    print(f"  Intermediate (6-15 cuts): {100*(1 - c_undiff[-1]/c_total[-1] - c_diff[-1]/c_total[-1]):.1f}%")
    print(f"  Differentiated (16-20 cuts): {100*c_diff[-1]/c_total[-1]:.1f}%")
    
    # Create output directory
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Plot dynamics
    print("\nGenerating plots...")
    fig = model.plot_dynamics(result, output_dir / 'bdec_dynamics.pdf')
    plt.savefig(output_dir / 'bdec_dynamics.png', dpi=300, bbox_inches='tight')
    print(f"✓ Saved: {output_dir / 'bdec_dynamics.png'}")
    
    plt.close()
    
    # Save time series data
    data = pd.DataFrame({
        'time': result.t,
        'total_density': np.sum(result.y, axis=0),
        'undifferentiated': c_undiff,
        'differentiated': c_diff
    })
    data.to_csv(output_dir / 'bdec_timeseries.csv', index=False)
    print(f"✓ Saved: {output_dir / 'bdec_timeseries.csv'}")
    
    return model, result


if __name__ == '__main__':
    model, result = run_example_simulation()
    
    print("\n" + "="*60)
    print("Simulation complete!")
    print("="*60 + "\n")
