#!/bin/bash

bam=$1

specRregion=pDSG578:3200-3400
ampRregion=$2

calc() { awk "BEGIN{print $*}"; }
average() { awk '{s+=$3}END{print s/NR}'; }

ampRdepth=$(samtools depth -a $bam -r $ampRregion | average)
specRdepth=$(samtools depth -a $bam -r $specRregion | average)

echo -e "sample\tampR depth\tspecR depth"
echo -e "$(dirname $1)\t$ampRdepth\t$specRdepth"
