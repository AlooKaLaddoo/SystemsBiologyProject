# Computational-Only Roadmap (2-4 Hours)

Since you already have the code and just need to reproduce the computational analyses, here's a focused roadmap:

## 🚀 Quick Start Without Mathematica

**Good news!** I've created a Python version of the Mathematica model for you (`model_example.py`). Here's the fastest path:

```bash
# 1. Install Python dependencies (5 minutes)
pip install numpy scipy matplotlib pandas openpyxl

# 2. Run the Python model (5 minutes)
python model_example.py

# 3. You're done with mathematical modeling!
# This generates Figure 2 equivalents and data files
```

**What if you want the MATLAB models too?**
- Install Octave (free MATLAB alternative): `sudo apt-get install octave`
- Run: `octave model_scanning.m`

## Quick Start Setup (15 minutes)

### 1. Environment Setup
```bash
cd /home/alookaladdoo/SystemsBiologyProject

# Check what you have
ls -la "Code used in sequence analysis and modeling, related to Figures 2, 3, 4, 5, S2, and S4 and STAR Methods"

# Install required dependencies
# Python requirements:
pip install numpy scipy matplotlib pandas biopython pysam

# Check if you have:
# - MATLAB or Octave (for model_scanning.m)
# - Mathematica or Wolfram Engine (for model_example.nb)
# - samtools, bcftools (for sequence analysis)
```

### 2. Read the README
```bash
cat "Code used in sequence analysis and modeling, related to Figures 2, 3, 4, 5, S2, and S4 and STAR Methods/README.txt"
```

## Phase 1: Mathematical Modeling (45-60 minutes)

### A. Run the Basic Model (Multiple Options)

**Option 1: Wolfram Engine (Free)** ⭐ Recommended if you want exact reproduction
```bash
# Install Wolfram Engine (free for non-production use)
# Visit: https://www.wolfram.com/engine/

# Run the notebook
wolframscript -file "Code used in sequence analysis and modeling, related to Figures 2, 3, 4, 5, S2, and S4 and STAR Methods/model_example.nb"
```

**Option 2: Python Implementation** ⭐⭐ Best if no Mathematica/Wolfram
```bash
# I've created a Python version of the model for you!
# Install dependencies
pip install numpy scipy matplotlib pandas openpyxl

# Run the Python model (already in your project)
python model_example.py

# This generates:
# - model_output.pdf (Figure 2 equivalent)
# - model_output.png
# - ExampleDistribution.xlsx (data tables)
```

**Option 3: Original Mathematica**
```bash
# If you have Mathematica subscription
# Open model_example.nb in Mathematica Desktop
```

**Key outputs to reproduce:**
- Fitness vs differentiation rate curves
- Optimal differentiation rate predictions
- Parameter sensitivity analysis
- Population distribution plots
- Growth rate profiles

### B. Parameter Scanning (MATLAB)
```bash
# If you don't have MATLAB, use Octave (free):
sudo apt-get install octave  # on Linux
brew install octave          # on macOS

octave model_scanning.m

# Or convert to Python if needed (similar to model_example.py)
```

**Expected outputs:**
- Parameter space exploration
- Identification of viable circuit parameter ranges
- Supplementary Figure S2 data

**Time: 45-60 min**

## Phase 2: Competition Analysis (30-45 minutes)

### Understanding the Pipeline
```bash
cd "Code used in sequence analysis and modeling, related to Figures 2, 3, 4, 5, S2, and S4 and STAR Methods"

# Read the competition analysis script
cat competition_analysis.sh
```

### Required Input Data
You'll need:
- Sequencing data from competition experiments (FASTQ/BAM files)
- Reference genomes in `refs/` folder

### Run Competition Analysis
```bash
# The script expects:
# 1. Aligned sequencing reads
# 2. Time series samples from competitions

# If you have raw sequencing data:
bash competition_analysis.sh [input_directory] [output_directory]

# This will:
# - Align reads to reference
# - Count RBS variants
# - Calculate population frequencies over time
```

### Analyze RBS Frequencies
```bash
# Count specific RBS sequences
python countRBSes.py [aligned_bam_file] refs/RBSregions.fa

# This generates:
# - RBS variant frequencies
# - Data for Figure 3 plots
```

**Time: 30-45 min**

## Phase 3: Evolution Analysis (45-60 minutes)

### Run Evolution Pipeline
```bash
# Analyze long-term evolution sequencing data
bash evolution_analysis.sh [sample_directory] [output_directory]

# This pipeline:
# 1. Creates alignments (calls create_alignment.sh)
# 2. Calculates coverage depth (calls getdepth.sh)
# 3. Calls variants
# 4. Parses VCF files (calls parsevcf.py)
```

### Individual Script Functions

#### A. Create Alignments
```bash
bash create_alignment.sh [fastq_file] [reference] [output_bam]
# Maps reads to reference genome
```

#### B. Get Coverage Depth
```bash
bash getdepth.sh [bam_file] [output_depth_file]
# Calculates sequencing depth across genome
# Important for detecting deletions/amplifications
```

#### C. Parse Variants
```bash
python parsevcf.py [vcf_file] [output_csv]

# Extracts:
# - SNPs in circuit components
# - Indels
# - Mutation frequencies over time
# - Data for Figures 4 & 5
```

**Time: 45-60 min**

## Phase 4: Generate Figures (30 minutes)

### Create Analysis Scripts

```python
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Load competition data
def plot_competition_dynamics(rbs_counts_file):
    """Generate Figure 3 style plots"""
    df = pd.read_csv(rbs_counts_file)
    
    # Plot frequency over time
    plt.figure(figsize=(10, 6))
    for strain in df['strain'].unique():
        strain_data = df[df['strain'] == strain]
        plt.plot(strain_data['generation'], 
                strain_data['frequency'], 
                label=strain, marker='o')
    
    plt.xlabel('Generation')
    plt.ylabel('Population Frequency')
    plt.legend()
    plt.title('Competition Dynamics')
    plt.savefig('figure3_competition.pdf')
    plt.show()

def plot_mutation_landscape(vcf_parsed_file):
    """Generate Figure 5 style mutation plots"""
    df = pd.read_csv(vcf_parsed_file)
    
    # Group by genomic position
    plt.figure(figsize=(12, 6))
    plt.scatter(df['position'], df['frequency'], 
                alpha=0.6, s=50)
    plt.xlabel('Genomic Position')
    plt.ylabel('Mutation Frequency')
    plt.title('Mutation Landscape')
    plt.savefig('figure5_mutations.pdf')
    plt.show()

if __name__ == "__main__":
    # Run analyses
    plot_competition_dynamics('competition_results.csv')
    plot_mutation_landscape('evolution_variants.csv')
```

```python
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def analyze_mutant_takeover(evolution_data):
    """Analyze mutant frequency over time (Figure 4)"""
    df = pd.read_csv(evolution_data)
    
    # Plot mutant frequency trajectories
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Panel A: Wild-type frequency
    axes[0,0].plot(df['day'], df['wt_frequency'], 'b-', marker='o')
    axes[0,0].set_xlabel('Day')
    axes[0,0].set_ylabel('WT Frequency')
    axes[0,0].set_title('Wild-type Dynamics')
    
    # Panel B: Mutant types
    mutant_types = ['deletion', 'point_mutation', 'other']
    for mut_type in mutant_types:
        if mut_type in df.columns:
            axes[0,1].plot(df['day'], df[mut_type], label=mut_type, marker='s')
    axes[0,1].set_xlabel('Day')
    axes[0,1].set_ylabel('Mutant Frequency')
    axes[0,1].legend()
    axes[0,1].set_title('Mutant Type Dynamics')
    
    # Panel C: Differentiation rate over time
    axes[1,0].plot(df['day'], df['diff_rate'], 'g-', marker='^')
    axes[1,0].set_xlabel('Day')
    axes[1,0].set_ylabel('Differentiation Rate (%)')
    axes[1,0].set_title('Differentiation Rate Evolution')
    
    # Panel D: Fitness landscape
    axes[1,1].scatter(df['diff_rate'], df['fitness'], alpha=0.6)
    axes[1,1].set_xlabel('Differentiation Rate (%)')
    axes[1,1].set_ylabel('Relative Fitness')
    axes[1,1].set_title('Fitness Landscape')
    
    plt.tight_layout()
    plt.savefig('figure4_evolution.pdf')
    plt.show()

if __name__ == "__main__":
    analyze_mutant_takeover('evolution_timeseries.csv')
```

**Time: 30 min**

## Quick Execution Plan (If You Have Data)

### Scenario 1: You Have Sequencing Data
```bash
# 1. Create project structure
mkdir -p results/{competition,evolution,models,figures}

# 2. Run competition analysis
cd "Code used in sequence analysis and modeling, related to Figures 2, 3, 4, 5, S2, and S4 and STAR Methods"
bash competition_analysis.sh ../allfastqs/competition results/competition/

# 3. Run evolution analysis  
bash evolution_analysis.sh ../allfastqs/evolution results/evolution/

# 4. Generate plots
python ../analyze_competition.py
python ../analyze_evolution.py

# 5. Run models
# Open model_example.nb in Mathematica
# OR run model_scanning.m in MATLAB/Octave
```

### Scenario 2: You Need to Simulate Data
```bash
# Use the mathematical models to generate synthetic data
# Then analyze with the provided scripts
```

## Detailed Script Breakdown

### 1. `countRBSes.py`
**Purpose:** Count RBS variant frequencies from sequencing data
**Input:** BAM file, RBS reference sequences
**Output:** CSV with variant counts
**Usage:**
```bash
python countRBSes.py aligned_reads.bam refs/RBSregions.fa > rbs_counts.csv
```

### 2. `parsevcf.py`
**Purpose:** Extract and analyze variants from VCF files
**Input:** VCF file from variant calling
**Output:** Parsed mutation data
**Usage:**
```bash
python parsevcf.py variants.vcf > parsed_mutations.csv
```

### 3. `getdepth.sh`
**Purpose:** Calculate coverage depth across genome
**Input:** BAM file
**Output:** Depth statistics
**Critical for:** Detecting large deletions in circuit

### 4. `create_alignment.sh`
**Purpose:** Align reads to reference genome
**Likely uses:** BWA or similar aligner

### 5. Model Files
- `model_example.nb`: Interactive fitness calculations
- `model_scanning.m`: Automated parameter exploration

## Priority Order (if time-limited)

### Hour 1: Models
- Run mathematical models first
- These don't require experimental data
- Generate fitness landscapes

### Hour 2: Understand Scripts
- Read through each bash/python script
- Understand input/output formats
- Modify for your data structure if needed

### Hour 3: Run Analyses
- If you have data: run the pipelines
- If no data: simulate data from models

### Hour 4: Generate Figures
- Create publication-quality plots
- Compare with paper figures
- Document any differences

## Key Files to Focus On

**Most Important:**
1. `model_example.nb` - Core theoretical results
2. `parsevcf.py` - Mutation analysis (Figure 5)
3. `countRBSes.py` - Competition results (Figure 3)

**Supporting:**
4. `evolution_analysis.sh` - Main pipeline (Figure 4)
5. `model_scanning.m` - Parameter exploration (Figure S2)

## Expected Outputs

By the end, you should have:
- ✓ Fitness landscape plots (Figure 2)
- ✓ Competition dynamics data (Figure 3)
- ✓ Evolution trajectories (Figure 4)
- ✓ Mutation frequency maps (Figure 5)
- ✓ Parameter sensitivity analysis (Figure S2)

## If You Get Stuck

**Common issues:**
1. **Missing sequencing data**: Focus on mathematical modeling only
2. **Software dependencies**: Use Docker/conda for environment
3. **File format issues**: Check reference genome format compatibility
4. **Script errors**: Most scripts need input path modifications

**Quick fixes:**
```bash
# Check script dependencies
head -20 competition_analysis.sh  # See what tools it calls
head -20 countRBSes.py  # Check Python imports

# Test with small dataset first
# Use reference sequences in refs/ folder for testing
```

## Timeline Summary

| Phase | Task | Time | Output |
|-------|------|------|--------|
| 1 | Mathematical modeling | 45-60 min | Fitness landscapes, optimal parameters |
| 2 | Competition analysis | 30-45 min | RBS frequencies, population dynamics |
| 3 | Evolution analysis | 45-60 min | Mutation maps, variant frequencies |
| 4 | Figure generation | 30 min | Publication-quality plots |
| **Total** | **Complete computational reproduction** | **2.5-3.5 hours** | **All computational figures** |

This computational roadmap should be achievable in 2-4 hours depending on whether you have actual sequencing data or are working with simulated/example data.
