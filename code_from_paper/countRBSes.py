#!/bin/env python

import pysam
from Bio import SeqIO, pairwise2
import sys
import numpy as np

bam = sys.argv[1]
samfile = pysam.AlignmentFile(bam, 'rb')
RBSregionrefs = [ref for ref in SeqIO.parse(sys.argv[2], 'fasta')]
RBSregion = sys.argv[3].replace('-', ':').split(':')
RBSregion[1] = int(RBSregion[1])
RBSregion[2] = int(RBSregion[2])

RBSreads = dict()
for read in samfile.fetch(*RBSregion):
    if read.seq is None:
        # this is not a primary alignment
        continue
    pairs = read.get_aligned_pairs()
    regionpairs = [p for p in pairs if p[1] is not None and
                   p[1] >= RBSregion[1] and p[1] <= RBSregion[2]]
    try:
        i = 0
        start = regionpairs[i][0]
        while start is None:
            i += 1
            start = regionpairs[i][0]
        i = -1
        end = regionpairs[-1][0]
        while end is None:
            i -= 1
            end = regionpairs[i][0]
    except:
        continue
    if end - start < 30:
        continue
    if not read.query_name in RBSreads:
        RBSreads[read.query_name] = [read.seq[start:end]]
    else:
        RBSreads[read.query_name].append(read.seq[start:end])



def consensus(lst):
    return max(((item, lst.count(item)) for item in set(lst)), key=lambda a: a[1])

plasmids = [x.name for x in RBSregionrefs]
plasmidcounts = dict(zip(plasmids,[0]*len(plasmids)))
for read, RBSregions in RBSreads.items():
    RBScalls = []
    for RBSread in RBSregions:
        scores = [max([x.score for x in
                       pairwise2.align.globalms(RBSread, RBS, 2, -1, -.2, -.1)])
                  for RBS in RBSregionrefs]
        plasmidcall = plasmids[np.argmax(scores)]
        RBScalls.append(plasmidcall)
    if len(np.unique(RBScalls)) == 1:
        plasmidcounts[RBScalls[0]] += 1
    else:
        cns = consensus(RBScalls)
        if cns[1] > len(RBScalls) / 2:
            plasmidcounts[cns[0]] += 1
        else:
            print('{} RBS reads are ambiguous: {}'.format(read, RBScalls), file=sys.stderr)

print(bam + '\t' + '\t'.join([str(x[1]) for x in sorted(plasmidcounts.items(), key=lambda x: x[0])]))
