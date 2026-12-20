# -*- coding: utf-8 -*-
"""The counts: the datasets, the categories, the genomes, the viruses."""
import json
from phibed.datasets.registry import DATASETS

print("=== DATASETS ===")
total = 0
for k, d in DATASETS.items():
    n = d.get("count")
    total += n if isinstance(n, int) else 0
    print(f"{k}: {d.get('category')} | n={n} | {d.get('format')} | {str(d.get('license',''))[:45]}")
print("total samples:", total)

cal = json.load(open("phibed/datasets/results/dataset_calibration.json", encoding="utf-8"))
print("=== CATEGORIES (coupled -> restored) ===")
for cat, v in cal["categories"].items():
    print(f"{cat}: n={v['n']} | coupled={v['baseline_mean']:.6f} | "
          f"restored={v['restored_baseline_mean']:.6f} | heal={v['heal_delta']:+.6f} | "
          f"sep_closed={v['separation_closed_frac']:.3f}")
print("verdict:", cal.get("verdict"))
