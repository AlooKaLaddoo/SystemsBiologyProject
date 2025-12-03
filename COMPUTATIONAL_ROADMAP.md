# Computational Roadmap: Reproducing Results from "A synthetic differentiation circuit in Escherichia coli for suppressing mutant takeover"

## Overview
This roadmap outlines the steps to reproduce the computational analyses from the paper, which includes:
1. **Competition experiments analysis** - quantifying strain frequencies based on RBS sequences
2. **Evolution experiments analysis** - identifying mutations in evolved populations
3. **Mathematical modeling** - simulating the BDEC system (requires Mathematica alternative)

---

## Prerequisites

### System Requirements
- Linux/Unix environment (bash shell)
- At least 50GB free disk space for raw sequencing data
- 8GB+ RAM recommended

### Software Installation Required

#### 1. Bioinformatics Tools
```bash
# Install Miniconda/Anaconda (if not already installed)
# Then create a new environment:
conda create -n bdec_analysis python=3.8
conda activate bdec_analysis

# Install bioinformatics tools
conda install -c bioconda minimap2 samtools seqkit biopython pysam nanosv

# Install additional Python packages
pip install pandas numpy seaborn
```

#### 2. For Mathematical Modeling (Mathematica Alternatives)
Since you don't have Mathematica, you have these options:
- **Option A**: Use **Wolfram Engine (Free)** with Python wrapper
- **Option B**: Reimplement the model in **Python** using scipy/numpy
- **Option C**: Use **SageMath** to parse and run Mathematica notebooks

**Recommended: Option B - Python reimplementation** (most flexible)

---

## Phase 1: Data Acquisition

### Step 1.1: Download Raw Sequencing Data
```bash
# Navigate to project directory
cd /home/alookaladdoo/SystemsBiologyProject

# Create directory for fastq files (if not exists)
mkdir -p allfastqs

# Download data from NCBI SRA (Accession: PRJNA1041632)
# Install SRA toolkit if needed:
conda install -c bioconda sra-tools

# Download all runs from the project
# You'll need to identify the specific SRR numbers from PRJNA1041632
# Example command structure:
# prefetch SRRXXXXXXX
# fastq-dump --outdir allfastqs SRRXXXXXXX
```

### Step 1.2: Verify Data Structure
After downloading, verify you have:
- Competition experiment fastqs: `competitionMinustrp*.fastq` and `competitionPlustrp*.fastq`
- Evolution V1 fastqs: `evolutionV1*.fastq`
- Evolution V2 fastqs: `evolutionV2*.fastq`

---

## Phase 2: Competition Experiments Analysis

### Step 2.1: Understand the Analysis Pipeline
The competition analysis:
1. Aligns reads to reference plasmid genomes
2. Extracts the variable RBS region from each read
3. Matches RBS sequences to known strain variants
4. Calculates frequency of each strain over time

### Step 2.2: Prepare Reference Files
The reference files are already in `code_from_paper/refs/`:
- `library_plasmid_genome.fa` - reference plasmids for competition
- `RBSregions.fa` - variable RBS sequences for strain identification

### Step 2.3: Run Competition Analysis
```bash
cd code_from_paper

# Make scripts executable
chmod +x competition_analysis.sh create_alignment.sh countRBSes.py

# Run analysis for both conditions (with/without tryptophan)
./competition_analysis.sh
```

**Expected outputs**:
- `competition/Minustrp_matchesbySAM.txt` - strain frequencies without tryptophan
- `competition/Plustrp_matchesbySAM.txt` - strain frequencies with tryptophan

### Step 2.4: Visualize Results
Create plots showing strain frequency dynamics over time (requires custom Python script).

---

## Phase 3: Evolution Experiments Analysis

### Step 3.1: Understand the Analysis Pipeline
The evolution analysis:
1. Aligns reads to reference plasmid genomes
2. Calculates sequencing depth at resistance markers
3. Calls structural variants and mutations using NanoSV
4. Parses variants and associates them with experimental conditions

### Step 3.2: Prepare Reference Files
References are in `code_from_paper/refs/`:
- `plasmidgenome_nocut.fa` - for V1 evolution experiments
- `plasmidgenome_constitutive_nocut.fa` - for V2 evolution experiments

### Step 3.3: Update NanoSV Path
Edit `evolution_analysis.sh` to update the samtools path:
```bash
# Change this line based on your installation:
samtoolsloc=/root/miniconda3/bin/samtools
# To (check with: which samtools):
samtoolsloc=$(which samtools)
```

### Step 3.4: Run Evolution Analysis
```bash
cd code_from_paper

# Make scripts executable
chmod +x evolution_analysis.sh getdepth.sh parsevcf.py

# Run analysis
./evolution_analysis.sh
```

**Expected outputs** (in `evolution/evolutionV1/` and `evolution/evolutionV2/`):
- `depth.csv` - sequencing depth at resistance markers
- `nanosv.vcf` - called variants
- `vardata.csv` - variant annotations
- `readdata.csv` - reads supporting each variant
- `runinfo.csv` - experimental metadata

### Step 3.5: Analyze Mutation Patterns
- Filter variants by frequency and quality
- Identify recurrent mutations across replicates
- Correlate mutations with phenotypic changes

---

## Phase 4: Mathematical Modeling (WITHOUT Mathematica)

### Step 4.1: Understand the Model
The paper uses a mathematical model to simulate:
- Cell growth dynamics
- Differentiation between cell types
- Competition between cooperators and cheaters
- Parameter sensitivity analysis

### Step 4.2: Option A - Inspect Mathematica Files
```bash
# The model files are:
# - model_example.nb (example simulation)
# - model_scanning.m (parameter scanning)

# You can view these as text to understand the equations:
cat code_from_paper/model_example.nb
cat code_from_paper/model_scanning.m
```

### Step 4.3: Option B - Reimplement in Python
Create a Python script to reimplement the ODE model:

**Key components to implement**:
1. **Differential equations** for:
   - Undifferentiated cell density (U)
   - Differentiated cell density (D)
   - Cheater cell density (C)
   - Nutrient concentration (N)

2. **Parameters** to extract from the Mathematica files:
   - Growth rates
   - Differentiation rates
   - Death rates
   - Nutrient consumption rates
   - Carrying capacities

3. **Python tools to use**:
   - `scipy.integrate.solve_ivp` for ODE solving
   - `matplotlib` for plotting
   - `numpy` for numerical operations

**Example structure**:
```python
import numpy as np
from scipy.integrate import solve_ivp
import matplotlib.pyplot as plt

def bdec_model(t, y, params):
    U, D, C, N = y
    # Define ODEs based on paper equations
    dU_dt = ...
    dD_dt = ...
    dC_dt = ...
    dN_dt = ...
    return [dU_dt, dD_dt, dC_dt, dN_dt]

# Solve and plot
```

### Step 4.4: Option C - Use Wolfram Engine (Free)
```bash
# Download Wolfram Engine (free for development)
# Visit: https://www.wolfram.com/engine/

# Install wolframclient Python package
pip install wolframclient

# Run Mathematica code from Python
```

---

## Phase 5: Data Analysis and Visualization

### Step 5.1: Create Analysis Scripts
Develop Python scripts for:

1. **Competition data analysis**:
   - Plot strain frequency dynamics
   - Calculate diversity indices
   - Statistical comparisons between conditions

2. **Evolution data analysis**:
   - Mutation frequency plots
   - Mutation spectrum analysis
   - Correlation with resistance phenotypes

3. **Model analysis**:
   - Phase portraits
   - Parameter sensitivity plots
   - Comparison with experimental data

### Step 5.2: Reproduce Paper Figures
Identify which figures in the paper correspond to:
- Competition experiments (likely showing strain dynamics)
- Evolution experiments (showing mutation accumulation)
- Model predictions (parameter scans, phase diagrams)

---

## Phase 6: Validation and Comparison

### Step 6.1: Compare Your Results
- Check if strain frequencies match paper figures
- Verify mutation calls match reported variants
- Ensure model predictions align with paper

### Step 6.2: Troubleshooting Common Issues

**Sequencing data processing**:
- Ensure correct reference genome versions
- Check read quality filtering parameters
- Verify alignment parameters match paper methods

**Variant calling**:
- NanoSV parameters may need tuning
- Coverage thresholds affect variant detection
- Manual inspection of key variants recommended

**Modeling**:
- Parameter values must match paper exactly
- Initial conditions affect steady-state behavior
- Numerical solver settings can impact results

---

## Timeline Estimate

| Phase | Estimated Time | Notes |
|-------|---------------|-------|
| Software installation | 2-4 hours | Depends on system |
| Data download | 4-8 hours | Depends on connection |
| Competition analysis | 1-2 hours | Per condition |
| Evolution analysis | 2-4 hours | Per version |
| Model reimplementation | 8-16 hours | If using Python |
| Analysis & visualization | 4-8 hours | Custom scripts |
| **Total** | **2-4 days** | Continuous work |

---

## Key Files to Generate

### Competition Analysis Outputs
- `competition/Minustrp_matchesbySAM.txt`
- `competition/Plustrp_matchesbySAM.txt`

### Evolution Analysis Outputs
- `evolution/evolutionV1/depth.csv`
- `evolution/evolutionV1/vardata.csv`
- `evolution/evolutionV1/readdata.csv`
- `evolution/evolutionV2/depth.csv`
- `evolution/evolutionV2/vardata.csv`
- `evolution/evolutionV2/readdata.csv`

### Model Outputs
- Parameter scan results
- Phase diagrams
- Time series plots
- Comparison with experimental data

---

## Additional Resources

### Understanding the Biology
- BDEC: Binary Differentiation Enabling Cooperation
- Uses arabinose-inducible differentiation
- Differentiated cells produce public good (β-lactamase)
- Cheaters benefit without differentiating

### Key Paper Sections
- **Competition experiments**: Figure 2-3
- **Evolution experiments**: Figure 4-5
- **Mathematical model**: Supplementary Information

### Recommended Reading Order
1. Main text for biological context
2. Methods for experimental details
3. Supplementary methods for analysis details
4. Supplementary figures for additional data

---

## Next Steps

1. **Start with data download** (longest step)
2. **Run competition analysis first** (simpler, faster)
3. **Then run evolution analysis** (more complex)
4. **Model reimplementation last** (requires understanding results)

Good luck with the reproduction! Feel free to create issues or checkpoints as you work through each phase.
