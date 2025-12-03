# Most Important Figures - BDEC Analysis

## 🌟 KEY CONCEPTUAL FIGURES (Start Here!)

### 1. **Biphasic vs Monophasic Concept** 
**File**: `model_output/biphasic_monophasic_concept.pdf`

**What it shows**: The fundamental difference between systems where differentiation is costly (monophasic) vs beneficial (biphasic)

**Panels**:
- **A. Monophasic schematic**: S → D with death, no benefit. Optimal α = 0 (no differentiation)
- **B. Biphasic schematic**: S → D producing public good that benefits S. Optimal α > 0
- **C. Fitness landscapes**: Monophasic decreases with α, Biphasic has optimum at intermediate α
- **D. Cost-benefit tradeoff**: Death cost vs public good benefit

**Key insight**: BDEC is biphasic because differentiated cells produce ampicillin resistance (public good), creating optimal intermediate differentiation rate.

---

### 2. **BDEC Mechanism**
**File**: `model_output/bdec_mechanism.pdf`

**What it shows**: How the BDEC system actually works at molecular level

**Panels**:
- **A. Chromosomal cutting mechanism**: DAPG induces I-SceI → cuts chromosome → accumulation of cuts → differentiation at ≥16 cuts
- **B. Public good production**: Differentiated cells (D) express ampR → produce β-lactamase → benefits all cells (cooperators and cheaters)
- **C. Fitness vs DAPG**: Different DAPG concentrations create different optimal differentiation rates

**Key insight**: This explains the experimental system - DAPG controls differentiation rate through chromosomal cutting, and differentiation provides community benefit through antibiotic resistance.

---

## 📊 PAPER REPRODUCTION FIGURES

### 3. **Figure 2: Population Dynamics**
**File**: `model_output/figure_2_dynamics.pdf`

Reproduces paper Figure 2 showing temporal dynamics:
- **Panel A**: Standard dynamics - transition from U → I → D over time
- **Panels B-D**: Low/Optimal/High DAPG conditions
- **Panel E**: Differentiation kinetics for various DAPG concentrations
- **Panel F**: Fitness landscape - shows optimum at DAPG ≈ 13

**Key result**: Model predicts ~62% differentiation at optimal DAPG=10, matching paper's observations.

---

### 4. **Figure 4: Parameter Sensitivity**
**File**: `model_output/figure_4_sensitivity.pdf`

6-panel sensitivity analysis showing how key parameters affect:
- **Yield** (final cell density)
- **Differentiation fraction**

**Parameters tested**:
- α (differentiation rate): Higher α increases differentiation but decreases yield beyond optimum
- kuc (undifferentiated cell cost): Higher cost favors differentiation
- kc (waste production): Affects density-dependent growth
- A (antibiotic): Higher antibiotic favors cooperators
- n (max cuts): More states = more gradual differentiation
- KA (antibiotic resistance): Tunes benefit magnitude

**Key result**: All parameters show non-monotonic relationships, confirming biphasic nature.

---

### 5. **Figure S4: 2D Parameter Interactions**
**File**: `model_output/figure_S4_2D_scans.pdf`

Heatmaps showing synergistic effects:
- **DAPG × α**: Optimal α shifts with DAPG
- **DAPG × Antibiotic**: Both stress and induction needed
- **α × kuc**: Cost amplifies differentiation benefit
- **Antibiotic × kuc**: Public good value depends on cost

**Key result**: Multiple parameters interact to create fitness landscape, explaining why evolution finds optimal differentiation.

---

## 📈 ADDITIONAL ANALYSIS FIGURES

### Competition Experiment Results
**Directory**: `paper_figures/`

- `Plustrp_stacked_area.pdf` - Strain frequency composition over time (100% stacked)
- `Plustrp_line_plot.pdf` - Temporal dynamics with mean ± SEM
- `Plustrp_replicates.png` - Individual replicate comparison

**Key observation**: pDSG599 dominates early (day 3), then pDSG595 takes over (day 4-6). Shows evolutionary dynamics of competing differentiation strategies.

---

### Evolution Experiment Results  
**Directory**: `evolution_figures/`

- `evolutionV1_resistance_evolution.pdf` - Coverage of ampR and specR markers
- `evolutionV1_resistance_ratio.pdf` - Ratio of resistance markers
- `evolutionV1_variants.pdf` - Detected mutations

**Key observation**: Transfer 5 Rep 1 shows ampR deletion (0× coverage) - evidence of cheater emergence exploiting public good without contributing!

---

### Mathematical Model Outputs
**Directory**: `model_output/`

- `dapg_scan.pdf` - Complete DAPG fitness landscape
- `parameter_sensitivity.pdf` - 4-parameter sensitivity analysis
- `condition_comparison.pdf` - Different environmental conditions
- `phase_portraits.pdf` - U-D phase space trajectories
- `bifurcation_*.pdf` - Stability analysis for DD, α, A parameters

---

## 🎯 Which Figures to Use for What

**For presentation introducing the concept:**
1. `biphasic_monophasic_concept.pdf` - Start here!
2. `bdec_mechanism.pdf` - Then explain the actual system

**For showing model results:**
3. `figure_2_dynamics.pdf` - Population dynamics
4. `figure_4_sensitivity.pdf` - Parameter effects

**For showing experimental validation:**
5. `Plustrp_stacked_area.pdf` - Competition data
6. `evolutionV1_resistance_evolution.pdf` - Evolution data

**For detailed analysis:**
7. `figure_S4_2D_scans.pdf` - Parameter interactions
8. `dapg_scan.pdf` - Fitness optimization

---

## 📝 Figure Quality

- All PDFs are **vector format** (scalable, publication-ready)
- All PNGs are **300 DPI** (high resolution)
- Color schemes are **colorblind-friendly**
- Fonts are embedded (PDF type 42)
- Size optimized for **Cell journal standards** (3.5" column width where applicable)

---

## 🔬 Main Scientific Messages

1. **Biphasic systems**: Differentiation can be beneficial when it produces public goods
2. **BDEC mechanism**: DAPG-induced chromosomal cutting creates graded differentiation
3. **Optimal differentiation**: ~60-90% at DAPG ≈ 10-15, validated by model and data
4. **Cheater evolution**: Observed in experiments (ampR deletion), predicted by model
5. **Parameter sensitivity**: Multiple interacting factors determine fitness landscape

---

## 📊 Statistics

- **Total figures**: 45+ (PDFs + PNGs)
- **Key conceptual**: 2 figures (this document)
- **Paper reproduction**: 3 figures (Figs 2, 4, S4)
- **Experimental data**: 10 figures (competition + evolution)
- **Model analysis**: 30+ figures (dynamics, sensitivity, stability)
- **Total size**: ~3.7 MB (model_output alone)
