#!/bin/bash
# Call mutation frequencies

readseqs=$1
refseq=$2
outdir=${readseqs%.*}
outdir=${outdir##*/}
outdir=$3/$outdir
mkdir $outdir

# get expected plasmid length
refseq_len=$(seqkit stats $refseq | awk 'END{ print $5 }' | sed 's/,//')

# filter out short reads and reads much longer than expected plasmid
min_length=100
readseqs_filtered=$outdir/filtered.reads.fastq
seqkit seq -g -m $min_length $readseqs > $readseqs_filtered
seqkit stats $refseq $readseqs $readseqs_filtered

alignbase=$outdir/alignment
# align
minimap2 -ax map-ont --cs $refseq $readseqs_filtered > $alignbase.sam
samtools sort -o $alignbase.sorted.bam $alignbase.sam
samtools index $alignbase.sorted.bam
