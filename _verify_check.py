# -*- coding: utf-8 -*-
"""Inspect the chain verification result."""
from phibed.cli import PhibedCLI

cli = PhibedCLI()
cli.command(["session"])
chain = cli.session.chain
print("chain path:", chain.path)
v = chain.verify()
print("verify result:", v)
print("keys:", list(v.keys()) if isinstance(v, dict) else type(v))
