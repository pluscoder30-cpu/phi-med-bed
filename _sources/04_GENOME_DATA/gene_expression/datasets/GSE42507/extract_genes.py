import csv, sys, json, re, math, os

base = r'C:\Users\delta\brain\v6\research\research_output\datasets\GSE42507'
fpath = os.path.join(base, 'GSE42507_series_matrix.txt')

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

with open(fpath, 'r') as f:
    lines = f.readlines()

# Find data table start
data_start = 0
for i, line in enumerate(lines):
    if line.startswith('!series_matrix_table_begin'):
        data_start = i + 1
        break

# Parse using csv reader which handles quoted fields
reader = csv.reader(lines[data_start:], delimiter='\t')
all_rows = list(reader)
header = all_rows[0]

print(f'Samples: {len(header) - 1} (columns: ID_REF + {len(header) - 1} samples)')
print(f'Data rows: {len(all_rows) - 1}')

probe_to_gene = {v: k for k, v in gene_probes.items()}

# Find matching rows
results = {}
for row in all_rows[1:]:
    if not row or len(row) < 45:
        continue
    probe = row[0]
    if probe in probe_to_gene:
        gene = probe_to_gene[probe]
        values = [float(x) for x in row[1:45]]
        results[gene] = {'probe': probe, 'values': values}

print(f'Found {len(results)} gene probes matching')

outpath = os.path.join(base, 'EXTRACTED_GENES.txt')
with open(outpath, 'w') as f:
    f.write('GSE42507 EXTRACTED GENE EXPRESSION DATA\n')
    f.write('=' * 80 + '\n')
    f.write('Platform: GPL6480 (Agilent-014850 Whole Human Genome 4x44K G4112F)\n')
    f.write('44 samples, log-transformed normalized intensity values\n')
    f.write('Groups: Non-responders (n=15), Modest-responders (n=14), Extreme-responders (n=15)\n')
    f.write('=' * 80 + '\n\n')
    
    for gene in sorted(results.keys()):
        r = results[gene]
        vals = r['values']
        n = len(vals)
        mean = sum(vals) / n
        var = sum((v - mean)**2 for v in vals) / n
        sd = var ** 0.5
        f.write(f'--- {gene} (Probe: {r["probe"]}) ---\n')
        f.write(f'  N={n}, Mean={mean:.4f}, SD={sd:.4f}\n')
        f.write(f'  Min={min(vals):.4f}, Max={max(vals):.4f}\n')
        val_strs = ', '.join(f'{v:.4f}' for v in vals)
        f.write(f'  Values: {val_strs}\n\n')

# Print summary to stdout
print('\n' + '=' * 100)
print(f'{"Gene":<12} {"Probe":<18} {"Mean":<14} {"SD":<14} {"Min":<14} {"Max":<14}')
print('-' * 86)
for gene in sorted(results.keys()):
    r = results[gene]
    vals = r['values']
    mean = sum(vals) / len(vals)
    var = sum((v - mean)**2 for v in vals) / len(vals)
    sd = var ** 0.5
    print(f'{gene:<12} {r["probe"]:<18} {mean:<14.4f} {sd:<14.4f} {min(vals):<14.4f} {max(vals):<14.4f}')

print(f'\nOutput written to: {outpath}')
