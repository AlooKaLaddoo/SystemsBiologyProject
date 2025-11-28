#!/bin/bash

reflibrary=refs/library_plasmid_genome.fa
RBSregion=pDSG589L:1069-1119
RBSregionrefs=refs/RBSregions.fa

trps=(Minustrp Plustrp)
sedfilter='s/^[^_]+_|\/alignment.sorted.bam|day|rep|run|_repeat//g'
plasmids=$(echo -e $(grep '>' $RBSregionrefs | sort | sed 's/>//') | sed 's/ /\t/g' )

for trp in ${trps[@]}; do
    fastqs=($(ls ../allfastqs/competition$trp*.fastq))
    fileout=competition/$trp\_matchesbySAM.txt
    mkdir -p competition/$trp
    echo -e "Day\tRep\tRun\t$plasmids" > $fileout
    for fastq in ${fastqs[@]}; do
        ./create_alignment.sh $fastq $reflibrary competition/$trp
        bam=${fastq%.*}
        bam=competition/$trp/${bam##*/}/alignment.sorted.bam
        out=$(./countRBSes.py $bam $RBSregionrefs $RBSregion)
        if [[ $trp == Plustrp ]]; then
            out=$(echo -e $out | sed 's/\/alignment/_run1\/alignment/')
        fi
        echo -e $out | sed -r -e $sedfilter -e 's/[ _]+/\t/g' >>$fileout
    done
    rm -R competition/$trp
done
