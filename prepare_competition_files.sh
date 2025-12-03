#!/bin/bash
# filepath: /home/alookaladdoo/SystemsBiologyProject/prepare_competition_files.sh

cd /home/alookaladdoo/SystemsBiologyProject/allfastqs

echo "========================================"
echo "Preparing Competition Analysis Files"
echo "========================================"

# Competition WITHOUT tryptophan (Minustrp)
declare -A MINUSTRP_MAP=(
    # Day 0
    ["SRR26857785"]="competitionMinustrp_day0_rep0_run1"
    ["SRR26857784"]="competitionMinustrp_day0_rep0_run2"
    ["SRR26857782"]="competitionMinustrp_day0_rep1_run1"
    ["SRR26857781"]="competitionMinustrp_day0_rep1_run2"
    ["SRR26857780"]="competitionMinustrp_day0_rep2_run1"
    ["SRR26857779"]="competitionMinustrp_day0_rep2_run2"
    ["SRR26857778"]="competitionMinustrp_day0_rep2_run2_repeat"
    ["SRR26857777"]="competitionMinustrp_day0_rep3_run1"
    ["SRR26857776"]="competitionMinustrp_day0_rep3_run2"
    ["SRR26857775"]="competitionMinustrp_day0_rep3_run2_repeat"
    
    # Day 1
    ["SRR26857774"]="competitionMinustrp_day1_rep0_run1"
    ["SRR26857773"]="competitionMinustrp_day1_rep0_run2"
    ["SRR26857771"]="competitionMinustrp_day1_rep1_run1"
    ["SRR26857770"]="competitionMinustrp_day1_rep1_run2"
    ["SRR26857769"]="competitionMinustrp_day1_rep2_run1"
    ["SRR26857768"]="competitionMinustrp_day1_rep2_run2"
    ["SRR26857767"]="competitionMinustrp_day1_rep3_run1"
    ["SRR26857766"]="competitionMinustrp_day1_rep3_run2"
    
    # Day 2
    ["SRR26857765"]="competitionMinustrp_day2_rep0_run1"
    ["SRR26857764"]="competitionMinustrp_day2_rep0_run2"
    ["SRR26857763"]="competitionMinustrp_day2_rep1_run1"
    ["SRR26857762"]="competitionMinustrp_day2_rep1_run2"
    ["SRR26857760"]="competitionMinustrp_day2_rep2_run1"
    ["SRR26857759"]="competitionMinustrp_day2_rep2_run2"
    ["SRR26857758"]="competitionMinustrp_day2_rep2_run2_repeat"
    ["SRR26857757"]="competitionMinustrp_day2_rep3_run1"
    ["SRR26857756"]="competitionMinustrp_day2_rep3_run2"
    
    # Day 3
    ["SRR26857755"]="competitionMinustrp_day3_rep0_run1"
    ["SRR26857754"]="competitionMinustrp_day3_rep0_run2"
    ["SRR26857753"]="competitionMinustrp_day3_rep1_run1"
    ["SRR26857752"]="competitionMinustrp_day3_rep1_run2"
    ["SRR26857751"]="competitionMinustrp_day3_rep1_run2_repeat"
    ["SRR26857749"]="competitionMinustrp_day3_rep2_run1"
    ["SRR26857748"]="competitionMinustrp_day3_rep2_run2"
    ["SRR26857747"]="competitionMinustrp_day3_rep3_run1"
    ["SRR26857746"]="competitionMinustrp_day3_rep3_run2"
    
    # Day 4
    ["SRR26857745"]="competitionMinustrp_day4_rep0_run1"
    ["SRR26857744"]="competitionMinustrp_day4_rep1_run1"
    ["SRR26857743"]="competitionMinustrp_day4_rep2_run1"
    ["SRR26857742"]="competitionMinustrp_day4_rep3_run1"
)

# Competition WITH tryptophan (Plustrp)
declare -A PLUSTRP_MAP=(
    # Day 0
    ["SRR26857741"]="competitionPlustrp_day0_rep0"
    ["SRR26857740"]="competitionPlustrp_day0_rep1"
    ["SRR26857738"]="competitionPlustrp_day0_rep2"
    ["SRR26857737"]="competitionPlustrp_day0_rep3"
    
    # Day 1
    ["SRR26857736"]="competitionPlustrp_day1_rep0"
    ["SRR26857735"]="competitionPlustrp_day1_rep1"
    ["SRR26857734"]="competitionPlustrp_day1_rep2"
    ["SRR26857733"]="competitionPlustrp_day1_rep3"
    
    # Day 2
    ["SRR26857732"]="competitionPlustrp_day2_rep0"
    ["SRR26857731"]="competitionPlustrp_day2_rep1"
    ["SRR26857730"]="competitionPlustrp_day2_rep2"
    ["SRR26857729"]="competitionPlustrp_day2_rep3"
    
    # Day 3
    ["SRR26857727"]="competitionPlustrp_day3_rep0"
    ["SRR26857726"]="competitionPlustrp_day3_rep1"
    ["SRR26857725"]="competitionPlustrp_day3_rep2"
    ["SRR26857724"]="competitionPlustrp_day3_rep3"
    
    # Day 4
    ["SRR26857723"]="competitionPlustrp_day4_rep0"
    ["SRR26857722"]="competitionPlustrp_day4_rep1"
    ["SRR26857721"]="competitionPlustrp_day4_rep2"
    ["SRR26857720"]="competitionPlustrp_day4_rep3"
)

# Function to process files
process_files() {
    local -n map=$1
    local condition=$2
    
    echo ""
    echo "Processing $condition files..."
    
    for srr in "${!map[@]}"; do
        newname="${map[$srr]}"
        
        if [ -f "${srr}.fastq" ]; then
            echo "  ✓ Found ${srr}.fastq"
            echo "    → Creating ${newname}.fastq"
            
            # Copy/rename
            cp ${srr}.fastq ${newname}.fastq
            
            # Check if successful
            if [ -f "${newname}.fastq" ]; then
                echo "    ✓ Created successfully"
            else
                echo "    ✗ Failed to create"
            fi
        elif [ -f "${srr}_1.fastq" ]; then
            echo "  ✓ Found ${srr}_1.fastq"
            echo "    → Creating ${newname}.fastq"
            cp ${srr}_1.fastq ${newname}.fastq
            if [ -f "${newname}.fastq" ]; then
                echo "    ✓ Created successfully"
            fi
        elif [ -f "${srr}_1.fastq.gz" ]; then
            echo "  ✓ Found ${srr}_1.fastq.gz"
            echo "    → Creating ${newname}.fastq"
            gunzip -c ${srr}_1.fastq.gz > ${newname}.fastq
            if [ -f "${newname}.fastq" ]; then
                echo "    ✓ Created successfully"
            fi
        else
            echo "  ✗ Missing: ${srr}.fastq or ${srr}_1.fastq or ${srr}_1.fastq.gz"
        fi
    done
}

# Process Minustrp files
process_files MINUSTRP_MAP "Minustrp (without tryptophan)"

# Process Plustrp files
process_files PLUSTRP_MAP "Plustrp (with tryptophan)"

echo ""
echo "========================================"
echo "Summary"
echo "========================================"
echo "Competition files created:"
ls -1 competition*.fastq 2>/dev/null | wc -l

echo ""
echo "Files ready for analysis:"
ls -lh competition*.fastq 2>/dev/null | head -20

echo ""
echo "Total disk space used:"
du -sh competition*.fastq 2>/dev/null

echo ""
echo "========================================"
echo "Ready to run competition_analysis.sh!"
echo "========================================"