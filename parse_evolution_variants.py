#!/usr/bin/env python3
"""
Parse and visualize variants from bcftools VCF files.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import re

def parse_vcf(vcf_file):
    """Parse VCF file and extract variant information."""
    variants = []
    
    with open(vcf_file, 'r') as f:
        for line in f:
            if line.startswith('#'):
                continue
            
            fields = line.strip().split('\t')
            chrom = fields[0]
            pos = int(fields[1])
            ref = fields[3]
            alt = fields[4]
            qual = float(fields[5]) if fields[5] != '.' else 0
            info = fields[7]
            
            # Parse INFO field for depth
            dp_match = re.search(r'DP=(\d+)', info)
            depth = int(dp_match.group(1)) if dp_match else 0
            
            # Determine variant type
            if len(ref) != len(alt):
                var_type = 'INDEL'
            elif len(ref) == 1:
                var_type = 'SNP'
            else:
                var_type = 'MNP'
            
            variants.append({
                'chrom': chrom,
                'pos': pos,
                'ref': ref,
                'alt': alt,
                'qual': qual,
                'depth': depth,
                'type': var_type
            })
    
    return pd.DataFrame(variants)

def plot_variant_distribution(df, output_dir):
    """Plot variant positions along chromosome."""
    fig, axes = plt.subplots(2, 1, figsize=(7, 4))
    
    # Plot 1: Variant positions
    ax = axes[0]
    for var_type, color in [('SNP', '#E41A1C'), ('INDEL', '#377EB8'), ('MNP', '#4DAF4A')]:
        subset = df[df['type'] == var_type]
        if len(subset) > 0:
            ax.scatter(subset['pos'], [1]*len(subset), 
                      alpha=0.6, s=50, label=var_type, color=color)
    
    ax.set_ylabel('Variants', fontsize=9, fontweight='bold')
    ax.set_ylim(0.5, 1.5)
    ax.set_yticks([])
    ax.legend(loc='upper right', frameon=False, fontsize=8)
    ax.set_title('Variant Positions on Plasmid Genome', 
                fontsize=10, fontweight='bold', pad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.set_xlabel('Position (bp)', fontsize=9, fontweight='bold')
    
    # Plot 2: Variant quality scores
    ax = axes[1]
    ax.bar(range(len(df)), df['qual'], color='#984EA3', alpha=0.7)
    ax.set_xlabel('Variant index', fontsize=9, fontweight='bold')
    ax.set_ylabel('Quality score', fontsize=9, fontweight='bold')
    ax.set_title('Variant Quality Scores', fontsize=10, fontweight='bold', pad=10)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    
    # Save
    for ext in ['pdf', 'png']:
        outfile = output_dir / f'evolutionV1_variants.{ext}'
        plt.savefig(outfile, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {outfile}")
    
    plt.close()

def main():
    # Setup paths
    base_dir = Path(__file__).parent
    vcf_file = base_dir / 'code_from_paper' / 'evolution' / 'evolutionV1' / 'variants_bcftools.vcf'
    output_dir = base_dir / 'evolution_figures'
    output_dir.mkdir(exist_ok=True)
    
    print("\n" + "="*60)
    print("Parsing Evolution Variants")
    print("="*60 + "\n")
    
    if not vcf_file.exists():
        print(f"⚠ VCF file not found: {vcf_file}")
        return
    
    # Parse VCF
    df = parse_vcf(vcf_file)
    print(f"Found {len(df)} variants")
    
    if len(df) == 0:
        print("No variants detected")
        return
    
    # Summary statistics
    print("\nVariant Type Distribution:")
    print(df['type'].value_counts())
    
    print("\nVariant Statistics:")
    print(f"  Mean quality: {df['qual'].mean():.2f}")
    print(f"  Mean depth: {df['depth'].mean():.2f}")
    
    print("\nTop 10 variants by quality:")
    print(df.nlargest(10, 'qual')[['chrom', 'pos', 'ref', 'alt', 'type', 'qual', 'depth']].to_string(index=False))
    
    # Save full table
    outfile = output_dir / 'evolutionV1_variants.csv'
    df.to_csv(outfile, index=False)
    print(f"\n✓ Saved: {outfile}")
    
    # Generate plots
    plot_variant_distribution(df, output_dir)
    
    print("\n" + "="*60)
    print("Variant analysis complete!")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
