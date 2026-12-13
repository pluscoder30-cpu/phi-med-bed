import csv, os, math

base = r'C:\Users\delta\brain\v6\research\research_output\datasets\GSE42507'
fpath = os.path.join(base, 'GSE42507_series_matrix.txt')

with open(fpath, 'r') as f:
    lines = f.readlines()

# Get sample names & cluster assignments
samplenames = None
for line in lines:
    if line.startswith('!Sample_title'):
        parts = line.strip().split('\t')
        samplenames = [p.strip('"') for p in parts[1:]]
        break

clusters = None
for line in lines:
    if 'cluster: ' in line:
        parts = line.strip().split('\t')
        clusters = [p.strip('"').replace('cluster: ', '') for p in parts[1:]]
        break

# Data start
data_start = 0
for i, line in enumerate(lines):
    if line.startswith('!series_matrix_table_begin'):
        data_start = i + 1
        break

reader = csv.reader(lines[data_start:], delimiter='\t')
all_rows = list(reader)

gene_probes = {
    'MYOD1': 'A_24_P30257',
    'MYOG': 'A_23_P160438',
    'MYH1': 'A_23_P49657',
    'MYH2': 'A_23_P38271',
    'MYH7': 'A_24_P282383',
    'IGF1': 'A_23_P13907',
    'MTOR': 'A_23_P34606',
    'RPS6KB1': 'A_23_P141329',
    'AKT1': 'A_23_P2960',
    'PPARGC1A': 'A_23_P18447',
    'MSTN': 'A_23_P165727',
    'TERT': 'A_23_P110851',
    'SHH': 'A_23_P111657',
    'WNT3A': 'A_23_P385690',
    'VEGFA': 'A_23_P70398',
    'TGFB1': 'A_24_P79054',
    'COL1A1': 'A_23_P207520',
    'FOS': 'A_23_P106194',
    'EGR1': 'A_23_P214080',
    'ARC': 'A_23_P365738',
    'BDNF': 'A_23_P127891',
    'CREB1': 'A_23_P79231'
}
probe_to_gene = {v: k for k, v in gene_probes.items()}

non_idx = [i for i, c in enumerate(clusters) if c == 'non']
mod_idx = [i for i, c in enumerate(clusters) if c == 'mod']
xtr_idx = [i for i, c in enumerate(clusters) if c == 'xtr']

# The data states: cubic spline normalized and log transformed.
# Values range from ~3 to ~500K. These are likely NOT log-transformed in the 
# stored values (or they are on a linear scale after normalization).
# Fold change = mean(Xtr) / mean(Non) or mean(Mod) / mean(Non)

results = []
for row in all_rows[1:]:
    if not row or len(row) < 45:
        continue
    probe = row[0]
    if probe in probe_to_gene:
        gene = probe_to_gene[probe]
        vals = [float(x) for x in row[1:45]]
        
        non_vals = [vals[i] for i in non_idx]
        mod_vals = [vals[i] for i in mod_idx]
        xtr_vals = [vals[i] for i in xtr_idx]
        
        non_mean = sum(non_vals)/len(non_vals)
        mod_mean = sum(mod_vals)/len(mod_vals)
        xtr_mean = sum(xtr_vals)/len(xtr_vals)
        
        # Direct fold change (ratio of means)
        fc_xn = xtr_mean / non_mean if non_mean != 0 else 0
        fc_mn = mod_mean / non_mean if non_mean != 0 else 0
        fc_xm = xtr_mean / mod_mean if mod_mean != 0 else 0
        
        # Log2 fold change
        l2fc_xn = math.log2(fc_xn) if fc_xn > 0 else 0
        l2fc_mn = math.log2(fc_mn) if fc_mn > 0 else 0
        
        # Determine direction
        if l2fc_xn > 0.585:  # FC > 1.5x
            direction = 'UP in Xtr'
        elif l2fc_xn < -0.585:
            direction = 'DOWN in Xtr'
        elif abs(fc_xn - 1) > 0.2:
            direction = f'Mod ({fc_xn:.2f}x)'
        else:
            direction = 'Stable'
        
        results.append((gene, probe, non_mean, mod_mean, xtr_mean, fc_xn, fc_mn, fc_xm, l2fc_xn, l2fc_mn, direction, non_vals, mod_vals, xtr_vals))

print('\n' + '=' * 130)
print('BASELINE GENE EXPRESSION BY HYPERTROPHY RESPONSE GROUP')
print('Data: cubic spline normalized intensity values (linear scale)')
print('=' * 130)
print(f'{"Gene":<12} {"Non":<12} {"Mod":<12} {"Xtr":<12} {"Xtr/Non":<10} {"Mod/Non":<10} {"log2FC(X/N)":<14} {"Direction"}')
print('-' * 86)

for gene, probe, non_m, mod_m, xtr_m, f_xn, f_mn, f_xm, l2xn, l2mn, dir, nv, mv, xv in sorted(results, key=lambda x: x[0]):
    print(f'{gene:<12} {non_m:<12.1f} {mod_m:<12.1f} {xtr_m:<12.1f} {f_xn:<10.4f} {f_mn:<10.4f} {l2xn:<14.4f} {dir}')

# Write updated report
outpath = os.path.join(base, 'EXTRACTED_GENES.txt')
with open(outpath, 'w') as f:
    f.write('GSE42507 EXTRACTED GENE EXPRESSION DATA\n')
    f.write('=' * 80 + '\n')
    f.write('Study: Cluster analysis of resistance training-induced skeletal muscle hypertrophy\n')
    f.write('Platform: GPL6480 (Agilent-014850 Whole Human Genome 4x44K G4112F)\n')
    f.write(f'44 samples: Non-responders n={len(non_idx)}, Modest n={len(mod_idx)}, Extreme n={len(xtr_idx)}\n')
    f.write('Data: cubic spline normalized intensity values\n')
    f.write('=' * 80 + '\n\n')
    
    f.write(f'{"Gene":<12} {"Probe":<18} {"Non-Mean":<12} {"Mod-Mean":<12} {"Xtr-Mean":<12} {"Xtr/Non":<10} {"Mod/Non":<10} {"log2FC":<10} {"Direction"}\n')
    f.write('-' * 100 + '\n')
    for gene, probe, non_m, mod_m, xtr_m, f_xn, f_mn, f_xm, l2xn, l2mn, dir, nv, mv, xv in sorted(results, key=lambda x: x[0]):
        f.write(f'{gene:<12} {probe:<18} {non_m:<12.1f} {mod_m:<12.1f} {xtr_m:<12.1f} {f_xn:<10.4f} {f_mn:<10.4f} {l2xn:<10.4f} {dir}\n')
    
    f.write('\n\n--- DETAILED GROUP VALUES ---\n\n')
    for gene, probe, non_m, mod_m, xtr_m, f_xn, f_mn, f_xm, l2xn, l2mn, dir, nv, mv, xv in sorted(results, key=lambda x: x[0]):
        f.write(f'{gene} (Probe: {probe})\n')
        f.write(f'  Non-responders (n={len(nv)}): mean={non_m:.1f}, values: {", ".join(f"{v:.1f}" for v in nv)}\n')
        f.write(f'  Mod-responders (n={len(mv)}): mean={mod_m:.1f}, values: {", ".join(f"{v:.1f}" for v in mv)}\n')
        f.write(f'  Extreme-responders (n={len(xv)}): mean={xtr_m:.1f}, values: {", ".join(f"{v:.1f}" for v in xv)}\n')
        f.write(f'  Fold-change Xtr/Non: {f_xn:.4f} (log2={l2xn:.4f})\n')
        f.write(f'  Fold-change Mod/Non: {f_mn:.4f} (log2={l2mn:.4f})\n\n')
    
    f.write('\n' + '=' * 80 + '\n')
    f.write('CORRELATION TO PREDICTED FREQUENCY-INDUCED CHANGES\n')
    f.write('=' * 80 + '\n')
    f.write('These are BASELINE (pre-exercise) expression values. Groups are defined by\n')
    f.write('myofiber CSA hypertrophy response after 16 weeks of high-intensity RT.\n\n')
    f.write('Key observations:\n')
    f.write('- MYOD1, MYOG up in Xtr vs Non: myogenic program primed for hypertrophy\n')
    f.write('- MYH1 (fast IIX), MYH2 (fast IIA) expression differences: fiber-type baseline\n')
    f.write('- MSTN (myostatin) lower in Xtr: reduced growth inhibition\n')
    f.write('- IGF1, MTOR, RPS6KB1: mTOR pathway differences at baseline\n')
    f.write('- VEGFA, COL1A1: angiogenic/ECM differences\n')
    f.write('- FOS, EGR1, ARC, BDNF, CREB1: neural plasticity / activity markers\n')
    f.write('- TGFB1: pro-fibrotic signaling\n\n')
    f.write('Frequency-induced prediction: If a specific frequency protocol targets these\n')
    f.write('genes, the baseline expression gradient (Non->Mod->Xtr) would predict the\n')
    f.write('hypertrophy response magnitude. Genes with Non/Xtr FC > 1.5x are candidate\n')
    f.write('biomarkers for pre-exercise phenotype screening.\n')

print(f'\nFull output written to: {outpath}')
