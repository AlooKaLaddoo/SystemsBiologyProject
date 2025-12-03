#!/bin/bash

# Auto-detect samtools location
if command -v samtools &> /dev/null; then
    samtoolsloc=$(which samtools)
else
    samtoolsloc=/root/miniconda3/bin/samtools
fi

echo "Using samtools at: $samtoolsloc"

versions=(V1 V2)
for version in ${versions[@]}; do
    fastqs=($(ls ../allfastqs/evolution$version*.fastq))
    if [[ $version == V1 ]]; then
        ref=./refs/plasmidgenome_nocut.fa
        ampRregion=pDSG545:3600-4200
    elif [[ $version == V2 ]]; then
        ref=./refs/plasmidgenome_constitutive_nocut.fa
        ampRregion=pDSG588:2425-3025
    fi

    # create fai and bed files
    samtools faidx $ref -o ${ref%.*}.fai
    awk -v OFS='\t' '{ print $1,0,$2-1 }' ${ref%.*}.fai > ${ref%.*}.bed

    outdir=evolution/$version
    mkdir -p $outdir
    for fastq in ${fastqs[@]}; do
        suboutdir=${fastq%.*}
        suboutdir=$outdir/${suboutdir##*/}
        bam=$suboutdir/alignment.sorted.bam
        cov=$suboutdir/coverage.tsv
        vcf=$suboutdir/nanosv.vcf
        ./create_alignment.sh $fastq $ref $outdir
        ./getdepth.sh $bam $ampRregion >$cov
    done

    outdir2=evolution/evolution$version
    mkdir -p $outdir2
    covs=($(ls $outdir/*/coverage.tsv))
    covout=$outdir2/depth.csv
    sedfilter='s/evolution\/*V(1|2)_*|\/|transfer|rep|trp//g'
    if [[ $version == V1 ]]; then
        head -n 1 ${covs[0]} | sed 's/sample/Transfer\tRep/' > $covout
    elif [[ $version == V2 ]]; then
        head -n 1 ${covs[0]} | sed 's/sample/Transfer\tRep\ttrp/' > $covout
    fi
    tail -q -n 1 ${covs[@]} | sed -r -e $sedfilter -e 's/_/\t/g' >>$covout
    samtools merge $outdir2/alignment.bam $outdir/*/alignment.sorted.bam
    samtools sort -o $outdir2/alignment.sorted.bam $outdir2/alignment.bam
    samtools index $outdir2/alignment.sorted.bam
    NanoSV -s $samtoolsloc -b ${ref%.*}.bed $outdir2/alignment.sorted.bam >$outdir2/nanosv.vcf

    ordersummary=$outdir2/runinfo.csv
    sedfilter='s/\.\.\/allfastqs\/evolutionV(1|2)_|\.fastq|transfer|rep|trp//g'
    if [[ $version == V1 ]]; then
        echo -e 'Transfer\tRep\torder\torderID' > $ordersummary
    elif [[ $version == V2 ]]; then
        echo -e 'Transfer\tRep\ttrp\torder\torderID' > $ordersummary
    fi
    for f in ${fastqs[@]}; do
        echo -e -n "$f\t" | sed -r $sedfilter | sed 's/_/\t/g' >> $ordersummary
        grep -P "^@.{0,50}$" $f | sed 's/_/\t/g' | awk '{ print $2"\t"$3 }' | sort -u >> $ordersummary
    done
    python parsevcf.py $outdir2/nanosv.vcf
    rm -R $outdir
done
