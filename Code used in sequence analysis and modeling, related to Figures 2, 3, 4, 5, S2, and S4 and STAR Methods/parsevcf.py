#!/bin/env python
import sys
import os
import pysam
import pandas as pd
import seaborn as sns

vcf = pysam.VariantFile(sys.argv[1])
variants = vcf.fetch()

vardata = list()
readdata = list()
for v in variants:
    info = dict(v.info.items())
    vardict = dict(
        varid=int(v.id),
        chrom=v.chrom,
        pos=v.pos,
        ref=v.ref,
        alt=v.alts,
        start=v.start,
        stop=v.stop
    )
    for key, refkey in zip(('gap', 'svtype', 'length', 'cistart', 'ciend'),
                           ('GAP', 'SVTYPE', 'SVLEN', 'CIPOS', 'CIEND')):
        try:
            vardict.update({key: info[refkey]})
        except:
            pass
    vardata.append(vardict)
    for altread in info['ALT_READ_IDS']:
        _,order,orderID,strain,plate,well,readid = altread.split('_')
        readdata.append(dict(
            varid=int(v.id),
            order=order,
            orderID=int(orderID),
            read=int(readid)
        ))

vcf.close()

outdir = os.path.dirname(sys.argv[1])
vardata = pd.DataFrame(vardata)
vardata.set_index('varid', inplace=True)
readdata = pd.DataFrame(readdata)

runinfo = pd.read_csv(os.path.join(outdir, 'runinfo.csv'), sep='\t')
readdata = pd.merge(readdata, runinfo, on=['order', 'orderID'])
readdata.drop(columns=['order', 'orderID'], inplace=True)
colorder = [c for c in readdata.columns if c not in ['varid', 'read']] + ['varid', 'read']
readdata = readdata[colorder]

vardata.to_csv(os.path.join(outdir, 'vardata.csv'))
readdata.to_csv(os.path.join(outdir, 'readdata.csv'), index=False)
