#!/usr/bin/env python3
"""
Fit BDEC model parameters to experimental competition data.

Uses scipy.optimize to find parameters that best match observed strain frequencies.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize, differential_evolution
from pathlib import Path
from bdec_model import BDECModel

plt.rcParams['font.size'] = 8
plt.rcParams['axes.linewidth'] = 0.5
plt.rcParams['pdf.fonttype'] = 42


def load_competition_data():
    """Load experimental competition frequency data."""
    data_dir = Path('competition_results')
    
    datasets = {}
    for condition in ['Plustrp', 'Minustrp']:
        file = data_dir / f'{condition}_frequencies.csv'
        if file.exists():
            df = pd.read_csv(file)
            datasets[condition] = df
            print(f"✓ Loaded {condition}: {len(df)} samples")
    
    return datasets


def map_strains_to_states(strain_data):
    """
    Map experimental strain IDs to model cut states.
    
    Strains pDSG590-601 have different RBS strengths affecting differentiation propensity.
    We approximate this by mapping to different initial cut numbers.
    """
    # Simplified mapping: assume strains map to different average cut numbers
    # In reality, would need more detailed information about strain characteristics
    
    strain_to_cuts = {
        'pDSG590': 0,   # Weakest differentiation
        'pDSG591': 2,
        'pDSG592': 4,
        'pDSG593': 6,
        'pDSG594': 8,
        'pDSG595': 10,  # Medium
        'pDSG596': 12,
        'pDSG597': 14,
        'pDSG598': 16,
        'pDSG599': 18,
        'pDSG600': 19,
        'pDSG601': 20   # Strongest differentiation
    }
    
    return strain_to_cuts


def simulate_competition(model, initial_frequencies, time_days):
    """
    Simulate competition with given initial frequencies.
    
    Args:
        model: BDECModel instance
        initial_frequencies: dict mapping strain -> frequency
        time_days: list of time points in days
    
    Returns:
        predicted_frequencies: dict mapping time -> strain frequencies
    """
    strain_map = map_strains_to_states(None)
    n = model.n
    
    # Initialize population based on strain frequencies
    c_init = np.zeros(n + 1)
    for strain, freq in initial_frequencies.items():
        if strain in strain_map:
            cut_state = strain_map[strain]
            c_init[cut_state] += freq * model.params['c0']
    
    # Ensure total is c0
    if np.sum(c_init) > 0:
        c_init = c_init / np.sum(c_init) * model.params['c0']
    else:
        c_init[0] = model.params['c0']
    
    # Simulate
    predictions = {}
    for t in time_days:
        if t == 0:
            predictions[t] = initial_frequencies
            continue
        
        result = model.simulate(t_span=(0, t), initial_condition=c_init)
        
        # Extract final state
        c_final = result.y[:, -1]
        
        # Map back to strain frequencies
        strain_freqs = {}
        total = np.sum(c_final)
        
        if total > 0:
            for strain, cut_state in strain_map.items():
                strain_freqs[strain] = c_final[cut_state] / total
        else:
            # Uniform if population died
            for strain in strain_map.keys():
                strain_freqs[strain] = 1.0 / len(strain_map)
        
        predictions[t] = strain_freqs
    
    return predictions


def compute_fit_error(params_to_fit, param_names, model, exp_data):
    """
    Compute squared error between model predictions and experimental data.
    """
    # Update model parameters
    for name, val in zip(param_names, params_to_fit):
        model.params[name] = val
    
    total_error = 0
    n_points = 0
    
    # Get time points and initial frequencies from data
    time_points = sorted(exp_data['Day'].unique())
    
    # Simplified: assume uniform initial distribution
    strains = [c for c in exp_data.columns if c.startswith('pDSG')]
    initial_freqs = {s: 1.0/len(strains) for s in strains}
    
    try:
        # Simulate
        predictions = simulate_competition(model, initial_freqs, time_points)
        
        # Compare to data
        for _, row in exp_data.iterrows():
            day = row['Day']
            if day not in predictions:
                continue
            
            for strain in strains:
                if strain in row and not pd.isna(row[strain]):
                    exp_freq = row[strain]
                    pred_freq = predictions[day].get(strain, 0)
                    
                    error = (exp_freq - pred_freq) ** 2
                    total_error += error
                    n_points += 1
        
        # Regularization to keep parameters reasonable
        reg_penalty = 0
        for val, name in zip(params_to_fit, param_names):
            if name == 'alpha' and (val < 0.1 or val > 10):
                reg_penalty += (val - 2) ** 2
            elif name == 'DD' and (val < 1 or val > 100):
                reg_penalty += (val - 10) ** 2
        
        total_error += 0.1 * reg_penalty
        
    except Exception as e:
        print(f"  Simulation failed: {e}")
        return 1e6  # Large penalty for failed simulations
    
    rmse = np.sqrt(total_error / max(n_points, 1))
    return rmse


def fit_model_to_data(exp_data, param_names=['alpha', 'DD', 'kuc']):
    """
    Fit model parameters to experimental data using optimization.
    """
    print(f"\nFitting parameters: {param_names}")
    
    model = BDECModel()
    
    # Define bounds for each parameter
    bounds_dict = {
        'alpha': (0.1, 10),
        'DD': (1, 100),
        'kuc': (10, 1000),
        'kc': (0.01, 1),
        'A': (1, 500)
    }
    
    bounds = [bounds_dict[name] for name in param_names]
    initial_guess = [model.params[name] for name in param_names]
    
    print(f"Initial guess: {dict(zip(param_names, initial_guess))}")
    print(f"Initial error: {compute_fit_error(initial_guess, param_names, model, exp_data):.4f}")
    
    # Use differential evolution for global optimization
    print("\nRunning optimization...")
    result = differential_evolution(
        compute_fit_error,
        bounds,
        args=(param_names, model, exp_data),
        maxiter=50,
        popsize=10,
        seed=42,
        workers=1,
        disp=True,
        atol=0.001,
        tol=0.01
    )
    
    print(f"\nOptimization complete!")
    print(f"Final error: {result.fun:.4f}")
    print(f"Fitted parameters:")
    
    fitted_params = {}
    for name, val in zip(param_names, result.x):
        fitted_params[name] = val
        print(f"  {name:8s} = {val:.4f}")
    
    return fitted_params, result


def plot_fit_results(model, fitted_params, exp_data, output_dir):
    """Plot comparison between fitted model and experimental data."""
    
    # Update model with fitted parameters
    model.params.update(fitted_params)
    
    # Get strains and time points
    strains = [c for c in exp_data.columns if c.startswith('pDSG')]
    time_points = sorted(exp_data['Day'].unique())
    
    # Initial frequencies (simplified)
    initial_freqs = {s: 1.0/len(strains) for s in strains}
    
    # Simulate
    predictions = simulate_competition(model, initial_freqs, time_points)
    
    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(8, 6))
    axes = axes.flatten()
    
    # Select 4 representative strains to plot
    plot_strains = ['pDSG590', 'pDSG595', 'pDSG599', 'pDSG601']
    
    for idx, strain in enumerate(plot_strains):
        ax = axes[idx]
        
        # Experimental data
        exp_times = []
        exp_freqs = []
        for _, row in exp_data.iterrows():
            if strain in row and not pd.isna(row[strain]):
                exp_times.append(row['Day'])
                exp_freqs.append(row[strain])
        
        if exp_times:
            ax.plot(exp_times, exp_freqs, 'o', markersize=6, 
                   color='#E41A1C', label='Experimental', alpha=0.7)
        
        # Model predictions
        pred_times = []
        pred_freqs = []
        for t in sorted(predictions.keys()):
            pred_times.append(t)
            pred_freqs.append(predictions[t].get(strain, 0))
        
        ax.plot(pred_times, pred_freqs, '-', linewidth=2, 
               color='#377EB8', label='Model', alpha=0.8)
        
        ax.set_xlabel('Time (days)', fontweight='bold')
        ax.set_ylabel('Frequency', fontweight='bold')
        ax.set_title(strain, fontweight='bold')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(alpha=0.3)
        ax.set_ylim([0, 1])
        
        if idx == 0:
            ax.legend(frameon=False, fontsize=7)
    
    plt.tight_layout()
    
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'model_fit_comparison.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()


def main():
    print("\n" + "="*70)
    print("Fitting BDEC Model to Experimental Data")
    print("="*70)
    
    # Create output directory
    output_dir = Path('model_output')
    output_dir.mkdir(exist_ok=True)
    
    # Load experimental data
    print("\nLoading experimental data...")
    datasets = load_competition_data()
    
    if not datasets:
        print("\n⚠ No competition data found!")
        print("Expected files:")
        print("  - competition_results/Plustrp_frequencies.csv")
        print("  - competition_results/Minustrp_frequencies.csv")
        print("\nSkipping fitting, but you can still run reproduce_paper_figures.py")
        return
    
    # Use Plustrp data (with tryptophan, more complete dataset)
    if 'Plustrp' in datasets:
        exp_data = datasets['Plustrp']
        condition = 'Plustrp'
    else:
        exp_data = list(datasets.values())[0]
        condition = list(datasets.keys())[0]
    
    print(f"\nUsing {condition} data for fitting")
    print(f"Time points: {sorted(exp_data['Day'].unique())}")
    print(f"Samples: {len(exp_data)}")
    
    # Fit model
    model = BDECModel()
    
    # Fit key parameters that affect competition dynamics
    params_to_fit = ['alpha', 'DD', 'kuc']
    
    fitted_params, result = fit_model_to_data(exp_data, params_to_fit)
    
    # Save fitted parameters
    import json
    with open(output_dir / 'fitted_parameters.json', 'w') as f:
        json.dump(fitted_params, f, indent=2)
    print(f"\n✓ Saved: {output_dir / 'fitted_parameters.json'}")
    
    # Plot comparison
    print("\nGenerating fit comparison plots...")
    plot_fit_results(model, fitted_params, exp_data, output_dir)
    
    # Compare with default parameters
    print("\n" + "-"*70)
    print("Parameter Comparison:")
    print("-"*70)
    print(f"{'Parameter':<12} {'Default':<12} {'Fitted':<12} {'Change':<12}")
    print("-"*70)
    for name in params_to_fit:
        default = model.default_params[name]
        fitted = fitted_params[name]
        change = ((fitted - default) / default) * 100
        print(f"{name:<12} {default:<12.4f} {fitted:<12.4f} {change:+.1f}%")
    print("-"*70)
    
    print("\n" + "="*70)
    print("Fitting complete!")
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
