# BDEC Synthetic Differentiation Circuit - Computational Analysis

This repository contains complete computational reproduction of the BDEC (Bistable Differentiation Extinction Circuit) paper analyzing synthetic bacterial differentiation systems.

## Project Overview

Analysis of competition experiments and evolution experiments from bacterial synthetic biology research, plus mathematical modeling of cooperator-cheater dynamics using ODE systems.

## Repository Structure

```
SystemsBiologyProject/
├── allfastqs/                          # Raw FASTQ sequencing files (30/88 downloaded)
├── code_from_paper/                    # Original analysis scripts from paper
│   ├── refs/                          # Reference genomes
│   │   ├── library_plasmid_genome.fa  # Competition reference
│   │   ├── plasmidgenome_nocut.fa     # Evolution V1 reference (BDEC)
│   │   ├── plasmidgenome_constitutive_nocut.fa  # Evolution V2 reference
│   │   └── RBSregions.fa              # Variable RBS regions
│   ├── competition_analysis.sh        # Original competition pipeline
│   ├── evolution_analysis.sh          # Original evolution pipeline (modified)
│   ├── create_alignment.sh            # Minimap2 alignment wrapper
│   ├── countRBSes.py                  # Strain frequency calculator
│   ├── getdepth.sh                    # Coverage depth calculator
│   ├── parsevcf.py                    # VCF parser
│   ├── model_example.nb               # Mathematica notebook (original)
│   └── model_scanning.m               # Mathematica parameter scan (original)
├── competition_results/               # Competition analysis outputs
│   ├── Plustrp_frequencies.csv        # Strain frequencies (with tryptophan)
│   ├── Minustrp_frequencies.csv       # Strain frequencies (without tryptophan)
│   └── alignment.sorted.bam           # Aligned reads
├── paper_figures/                     # Publication-quality competition figures
│   ├── Plustrp_stacked_area.pdf       # Strain composition over time
│   ├── Plustrp_line_plot.pdf          # Mean ± SEM temporal dynamics
│   ├── Plustrp_replicates.png         # Individual replicate comparison
│   ├── Minustrp_stacked_area.pdf      # Same for Minustrp condition
│   ├── Minustrp_line_plot.pdf
│   └── Minustrp_replicates.png
├── evolution_figures/                 # Evolution experiment outputs
│   ├── evolutionV1_resistance_evolution.pdf  # ampR/specR coverage
│   ├── evolutionV1_resistance_ratio.pdf      # Resistance marker ratios
│   ├── evolutionV1_variants.pdf              # Detected variants
│   ├── evolutionV1_resistance_summary.csv    # Coverage statistics
│   └── evolutionV1_variants.csv              # Variant calls
├── model_output/                      # Mathematical modeling results
│   ├── bdec_dynamics.pdf              # Basic ODE simulation
│   ├── figure_2_dynamics.pdf          # Reproduced paper Figure 2
│   ├── figure_4_sensitivity.pdf       # Reproduced paper Figure 4
│   ├── figure_S4_2D_scans.pdf         # 2D parameter interactions
│   ├── dapg_scan.pdf                  # DAPG fitness landscape
│   ├── parameter_sensitivity.pdf      # Multi-parameter sensitivity
│   ├── condition_comparison.pdf       # Environmental conditions
│   ├── phase_portraits.pdf            # U-D phase space
│   ├── bifurcation_*.pdf              # Bifurcation diagrams
│   └── *.csv                          # Numerical data
└── [Analysis Scripts - see below]
```

## Analysis Scripts

### Competition Experiment Analysis

**`prepare_competition_files.sh`**
- Maps SRA accession numbers to sample names (Plustrp/Minustrp, Day X, Rep Y)
- Renames FASTQ files from `allfastqs/` for analysis
- Run first before competition analysis

**`run_competition_analysis.sh`**
- Complete competition analysis pipeline
- Aligns reads to library plasmid genome
- Extracts RBS regions and counts strain frequencies
- Generates CSV output files

**`visualize_competition.py`**
- Basic visualization of competition results
- Creates bar plots and line plots for strain frequencies
- Output: `visualization_output/` directory

**`visualize_competition_paper_style.py`**
- Publication-quality figure generation
- Stacked area plots (100% frequency composition)
- Line plots with mean ± SEM error bands
- Individual replicate comparisons
- Cell journal styling (3.5" width, 300 DPI)
- Output: `paper_figures/` directory

### Evolution Experiment Analysis

**`prepare_evolution_files.sh`**
- Maps SRA accessions to evolution sample names (evolutionV1/V2_transferX_repY)
- Prepares FASTQ files for evolution pipeline

**`visualize_evolution.py`**
- Visualizes resistance marker (ampR, specR) coverage evolution
- Plots coverage depth over serial transfers
- Shows ampR/specR depth ratios
- Output: `evolution_figures/` directory

**`parse_evolution_variants.py`**
- Parses VCF files from variant callers
- Extracts SNPs and INDELs
- Creates variant distribution plots
- Output: CSV and figures in `evolution_figures/`

### Mathematical Modeling (Python - No Mathematica Required)

**`bdec_model.py`**
- Core ODE model implementation
- BDECModel class with:
  - Transition probability matrix P(x|y) using binomial/hypergeometric distributions
  - Growth rate functions μ(x) depending on cut number
  - DAPG induction function f(DD)
  - ODE system: dc/dt = (1 - c/k)(P + αfS)Mc
  - Simulation using scipy.integrate.solve_ivp
- Run standalone for basic simulation

**`parameter_scan.py`**
- Parameter sensitivity analysis
- DAPG concentration scan (fitness landscape)
- Multi-parameter scanning (α, kuc, A, n)
- Environmental condition comparisons
- Output: `model_output/` directory

**`reproduce_paper_figures.py`**
- Reproduces key figures from paper:
  - Figure 2: Population dynamics (U/D/C over time)
  - Figure 4: Parameter sensitivity (6-panel)
  - Figure S4: 2D parameter interactions (heatmaps)
- Creates publication-ready figures

**`stability_analysis.py`**
- Equilibrium point finding
- Jacobian computation and eigenvalue analysis
- Bifurcation diagrams (DD, α, A parameters)
- Phase portraits (U-D plane)
- Stability characterization

**`fit_model_to_data.py`**
- Fits ODE model parameters to experimental competition data
- Uses differential evolution optimization
- Compares fitted vs default parameters
- Generates model-data comparison plots
- Requires `competition_results/` data

## Key Results Files

### Competition Analysis
- `competition_results/Plustrp_frequencies.csv` - 20 samples, 22,310 reads, 11 strains
- `competition_results/Minustrp_frequencies.csv` - 7 samples, 3,647 reads, 11 strains
- Shows temporal succession: even → pDSG599 dominant → pDSG595 takeover

### Evolution Analysis
- `evolution_figures/evolutionV1_resistance_summary.csv`:
  - Transfer 2 Rep 3: ampR 43×, specR 256× (high coverage)
  - Transfer 5 Rep 0: ampR 24×, specR 86× (moderate)
  - Transfer 5 Rep 1: ampR 0×, specR 3× (potential ampR deletion - cheater!)
- `evolution_figures/evolutionV1_variants.csv`: 2 INDELs detected (homopolymer artifacts)

### Mathematical Modeling
- Optimal DAPG: 13.26 (maximum yield: 0.0288, 89% differentiated)
- Parameter sensitivity shows non-monotonic fitness landscapes
- Phase portraits demonstrate convergence to differentiated states

## Documentation

- `COMPUTATIONAL_ROADMAP.md` - Original analysis plan with all phases
- `EVOLUTION_ANALYSIS_RESULTS.md` - Detailed evolution experiment findings
- `README.txt` (in code_from_paper/) - Original paper's script descriptions

## Quick Start

### 1. Competition Analysis
```bash
./prepare_competition_files.sh
./run_competition_analysis.sh
python visualize_competition_paper_style.py
```

### 2. Evolution Analysis
```bash
./prepare_evolution_files.sh
cd code_from_paper && bash evolution_analysis.sh
cd .. && python visualize_evolution.py
python parse_evolution_variants.py
```

### 3. Mathematical Modeling
```bash
python bdec_model.py                    # Basic simulation
python parameter_scan.py                 # Sensitivity analysis
python reproduce_paper_figures.py        # Paper figures
python stability_analysis.py             # Bifurcation analysis
python fit_model_to_data.py             # Fit to experimental data
```

## Requirements

```bash
conda create -n bdec_analysis python=3.11
conda activate bdec_analysis
conda install -c conda-forge -c bioconda \
    numpy pandas scipy matplotlib seaborn biopython pysam \
    minimap2 samtools bcftools
```

## Analysis Pipeline Status

✅ **Completed:**
- Competition analysis with publication figures (10 figures)
- Evolution analysis with resistance marker tracking (8 figures)
- Mathematical model implementation (Python ODE system)
- Parameter sensitivity analysis (14 figures)
- Paper figure reproduction (Figures 2, 4, S4)
- Stability and bifurcation analysis (8 figures)

⚠️ **Partial:**
- Evolution variant calling (bcftools works, NanoSV failed due to PyVCF incompatibility)
- Model fitting to data (requires more competition samples)

❌ **Not Started:**
- Remaining 58/88 FASTQ files download
- V2 (constitutive control) evolution analysis
- Advanced variant calling (Clair3/Sniffles2 for Nanopore)

## Data Sources

- **Raw data**: SRA Project PRJNA1041632
- **Paper**: Cell journal publication on BDEC synthetic differentiation
- **Downloaded**: 30/88 total FASTQ files (competition: 27, evolution: 3)

## Total Output

- **Figures**: 40 publication-quality figures (PDFs + PNGs)
- **Data files**: 20+ CSV files with numerical results
- **Total size**: ~5 MB (compressed figures), ~3 GB (raw sequencing data)

## Notes

- All Python scripts are standalone and can be run independently
- Figures use colorblind-friendly palettes
- PDF outputs are vector format (scalable)
- PNG outputs are 300 DPI (publication quality)
- Original Mathematica code preserved in `code_from_paper/` but not required
