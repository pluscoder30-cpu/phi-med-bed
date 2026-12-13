# -*- coding: utf-8 -*-
"""trickle_meter.py — THE TRICKLE CHARGE (thin wrapper over ``phibed trickle``).

The implementation is the CLI's ``trickle`` command (phibed/cli.py:_trickle).
The bed is a trickle charger: every cycle the healing law adds
``dC = gamma*(C_target - C)`` (Law 206, gamma = 0.0118); the trickle is largest
at the low coherence and falls to zero AT the target (the equilibrium).

    python trickle_meter.py                 # the law's table
    python trickle_meter.py --measure 600   # + a measured run (1 cycle = 1 s)

See SYSTEM_MAP.md §2.
"""
import argparse
import sys
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
if str(CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="the trickle charge, stated + measured")
    ap.add_argument("--measure", default=None,
                    help="measure N cycles (1 cycle = 1 s), chunked by 60")
    args = ap.parse_args(argv)

    from phibed.cli import PhibedCLI
    cli = PhibedCLI()
    cmd = ["trickle"] + (["--measure", args.measure] if args.measure else [])
    t = cli.command(cmd)["trickle"]

    print("=" * 78)
    print("THE TRICKLE CHARGE — the per-cycle raise that holds the field")
    print("=" * 78)
    print(f"    gamma = {t['gamma']}  |  C_target = {t['C_target']}  |  "
          f"floor = {t['floor']:.15g}")
    print(f"    {'C':>8} {'gap':>10} {'dC/cycle':>12}")
    for r in t["table"]:
        print(f"    {r['C']:>8.4f} {r['gap']:>10.4f} {r['dC_per_cycle']:>12.6f}")
    if t["measured"]:
        print(f"\n    THE MEASURED TRICKLE (1 cycle = 1 s):")
        print(f"    {'t(s)':>6} {'cycles':>8} {'C':>12} {'dC/chunk':>10} "
              f"{'dC/cycle':>10}")
        for r in t["measured"]:
            print(f"    {r['t_s']:>6} {r['cycles']:>8} {r['C']:>12.9f} "
                  f"{r['dC_chunk']:>10.6f} {r['dC_per_cycle']:>10.6f}")
    print(f"\n    {t['meaning']}")
    print(f"    the law: {t['law']}")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
