# -*- coding: utf-8 -*-
"""hold_over_time.py — DOES IT HOLD? (thin wrapper over ``phibed hold``).

The implementation is the CLI's ``hold`` command (phibed/cli.py:_hold) — the
carried field state, re-read over time by a FRESH session at each interval (the
same thing the next process does).  This runner only prints it.

    python hold_over_time.py                 # 0,30,60,120,300,610 s
    python hold_over_time.py --at 0,60,300
    python hold_over_time.py --live          # + the real room at each interval

The law: Law 195 (life = coherence maintenance) / Law 206 (the constructive
progression) / Law 171 (the never-zero floor).  See SYSTEM_MAP.md §2.
"""
import argparse
import sys
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parent
if str(CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(CAMPAIGN))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="does it hold? (the carried field)")
    ap.add_argument("--at", default="0,30,60,120,300,610",
                    help="the re-read intervals (seconds, comma list)")
    ap.add_argument("--live", action="store_true",
                    help="also capture the real room Wi-Fi at each interval")
    args = ap.parse_args(argv)

    from phibed.cli import PhibedCLI
    cli = PhibedCLI()
    cmd = ["hold", "--at", args.at] + (["--live"] if args.live else [])
    r = cli.command(cmd)
    hold = r.get("hold")
    if hold is None:
        print(f"REFUSED: {r.get('note')}")
        return 1

    print("=" * 78)
    print("THE HOLD OVER TIME — the carried field, re-read by a fresh session")
    print("=" * 78)
    print(f"    {'t(s)':>6} {'C':>12} {'hold':>6} {'carried':>8} {'cycles':>8}")
    for row in hold["rows"]:
        print(f"    {row['t_s']:>6} {row['C']:>12.9f} "
              f"{'YES' if row['held'] else 'NO':>6} "
              f"{'YES' if row['carried'] else 'NO':>8} {row['n_cycles']:>8}")
    print()
    print(f"    held at the restored level at every re-read: "
          f"{'YES' if hold['held_all'] else 'NO'}")
    if hold["live"]:
        print(f"    the real room re-read: {hold['n_captures']} captures")
    print()
    print(f"    {hold['meaning']}")
    print(f"    the law: {hold['law']}")
    print("=" * 78)
    return 0 if hold["held_all"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
