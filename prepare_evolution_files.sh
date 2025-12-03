#!/bin/bash

# Prepare evolution experiment files for analysis
# Maps SRR accessions to evolutionV1/V2 format expected by evolution_analysis.sh

cd "$(dirname "$0")/allfastqs"

echo "Preparing evolution experiment files..."
echo "========================================"

# Map of SRR to evolution experiment names (V1 = BDEC, V2 = Constitutive control)
# Format: evolutionV{1|2}_transfer{N}_rep{N}[_trp{Plus|Minus}]

declare -A EVOLUTION_MAP=(
    # V1 (BDEC) - transfer 2
    ["SRR26857772"]="evolutionV1_transfer2_rep0"
    ["SRR26857761"]="evolutionV1_transfer2_rep1"
    ["SRR26857750"]="evolutionV1_transfer2_rep2"
    ["SRR26857739"]="evolutionV1_transfer2_rep3"
    
    # V1 (BDEC) - transfer 5
    ["SRR26857728"]="evolutionV1_transfer5_rep0"
    ["SRR26857719"]="evolutionV1_transfer5_rep1"
    
    # V2 (Constitutive) - some examples
    ["SRR26857806"]="evolutionV2_transfer2_rep0_trpPlus"
    ["SRR26857805"]="evolutionV2_transfer2_rep1_trpPlus"
    ["SRR26857794"]="evolutionV2_transfer2_rep2_trpPlus"
    ["SRR26857783"]="evolutionV2_transfer2_rep3_trpPlus"
)

count=0
for srr in "${!EVOLUTION_MAP[@]}"; do
    target="${EVOLUTION_MAP[$srr]}.fastq"
    
    # Check for source file (try different patterns)
    if [ -f "${srr}.fastq" ]; then
        source="${srr}.fastq"
    elif [ -f "${srr}_1.fastq" ]; then
        source="${srr}_1.fastq"
    elif [ -f "${srr}_1.fastq.gz" ]; then
        source="${srr}_1.fastq.gz"
    else
        echo "⚠ Skipping $srr: source file not found"
        continue
    fi
    
    # Copy and rename
    if [ ! -f "$target" ]; then
        cp "$source" "$target"
        echo "✓ Prepared: $target"
        ((count++))
    else
        echo "  Already exists: $target"
    fi
done

echo ""
echo "Prepared $count evolution files for analysis"
echo ""

# List what we have
echo "Available evolution files:"
ls -1 evolution*.fastq 2>/dev/null | sort
