Data S1 script descriptions.

Before running these scripts, download raw sequencing fastq data from SRA
(Accession #: PRJNA1041632) and store in a folder ../allfastqs

refs: folder containing reference plasmid genomes:
  refs/library_plasmid_genome.fa: plasmids used in competition experiments
  refs/RBSregions.fa: sequence regions around variable RBS in competition plasmids
  refs/plasmidgenome_nocut.fa: plasmids used in BDEC evolution experiments
  refs/plasmidgenome_constitutive_nocut.fa: plasmids used in v2 evolution experiments

competition_analysis.sh: generate competition alignments and calculate strain frequencies
evolution_analysis.sh: generate evolution alignments and find mutations
create_alignment.sh: aligns raw fastqs against plasmid genome (run by competition_analysis.sh and evolution_analysis.sh)
countRBSes.py: calculates frequency of competition strains (run by competition_analysis.sh)
getdepth.sh: calculates plasmid sequence depth at resistance markers (run by evolution_analysis.sh)
parsevcf.py: parses vcf file into read and variant data csv files (run by evolution_analysis.sh)
model_example.nb: Mathematica notebook running model for parameter values in supplemental example
model_scanning.m: Mathematica script used for simulating parameter ranges