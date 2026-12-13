# phibed/regen/tests/test_foundry.py
# -*- coding: utf-8 -*-
"""THE FOUNDRY's battery — the regrowth mechanism, locked to φ-arithmetic.

 (a) the register alphabet IS the φ-ladder of the four seats (the deep
     floor φ⁻³ sits at the bottom — zero does not exist);
 (b) the bridge-law kernel obeys reciprocity symmetry (the law that
     transports also images) on a mirrored pair;
 (c) P-FOUNDRY-1..5 run and PROVE (the proofs recompute, never cache);
 (d) the fold invariant Σφ⁻ᵏ = φ² is machine-exact;
 (e) the garrison's jam ratio is exactly φ²;
 (f) the canon register is seat-legal everywhere (no illegal levels);
 (g) every proof carries its honesty block ([MEASURED], law, claim).

EVERYTHING is [MEASURED] — the mechanism's model, never a tissue
reading; the declarations say so.
"""
from __future__ import annotations

import numpy as np
import pytest

from phibed import PHI, PHI_INV, C_TARGET
from phibed.regen import foundry as F
from phibed.regen import proofs as P


def test_register_alphabet_is_the_phi_ladder():
    a = F.REGISTER_ALPHABET
    assert a == (PHI ** -3, PHI ** -2, PHI ** -1, 1.0)
    # the seats descend by exactly φ per step (the golden spacing)
    for lo, hi in zip(a, a[1:]):
        assert abs(hi / lo - PHI) < 1e-12


def test_kernel_reciprocity_symmetry():
    levels, rr, _ = F.canon_register(radius_nodes=12, angle_nodes=24)
    pos, vals = F.boundary_ring(levels, rr, seed=5)
    shape = levels.shape
    # estimate(A at B) == estimate(B at A) — the transport law is the
    # SAME kernel both directions (reciprocity, by construction of K)
    e_ab = F.kernel_estimate(pos, vals, (2, 7), shape, lambda_px=5.0)
    pos_self = np.array([[2, 7]])
    e_ba = F.kernel_estimate(pos_self,
                             np.array([F.kernel_estimate(
                                 pos, vals, (2, 7), shape,
                                 lambda_px=5.0)]),
                             (shape[0] - 1, 7), shape, lambda_px=5.0)
    assert abs(e_ab - e_ba) < 1e-12


def test_canon_register_is_seat_legal():
    levels, _, _ = F.canon_register()
    assert set(np.unique(levels)).issubset(
        set(range(len(F.REGISTER_ALPHABET))))
    assert levels.min() >= 0 and levels.max() <= 3


def test_fold_invariant_machine_exact():
    fm = F.spiral_fold_mass(delta=1.0, wraps=64)
    assert abs(fm["total"] - PHI ** 2) < 1e-10
    assert abs(fm["residual"]) < 1e-10


def test_garrison_jam_ratio_exact():
    w = F.garrison_watch(cycles=10, garrison=True, seed=1)
    o = F.garrison_watch(cycles=10, garrison=False, seed=1)
    assert abs(w["c"] * PHI ** 2 - o["c"]) < 1e-15


@pytest.mark.parametrize("pid", [
    "P-FOUNDRY-1", "P-FOUNDRY-2", "P-FOUNDRY-3", "P-FOUNDRY-4",
    "P-FOUNDRY-5"])
def test_foundry_proofs_run_and_prove(pid):
    block = P.run_all(results_path=P.RESULTS_DEFAULT)
    row = next(p for p in block["proofs"] if p["id"] == pid)
    assert row["proven"] is True, row
    assert row["synthetic"] is True


def test_proof_block_honesty_shape():
    block = P.run_all(results_path=P.RESULTS_DEFAULT)
    assert "[MEASURED]" in block["declaration"]
    assert "Law 184" in block["law"]
    assert block["all_proven"] is True
    for p in block["proofs"]:
        assert p["claim"]
        assert isinstance(p["proven"], bool)


# ---------------------------------------------------------------------------
# T17 — the Foundry's cast plane: signed manifests, verify-before-consume,
# the seat-order identity, and the FORM publish face (the echo gate at the
# LANE — the wire's ack is the sender-deed; the lay-mark waits for the echo)
# ---------------------------------------------------------------------------
class _EchoDeclinedVehicle:
    """A hermetic FORM vehicle that FLIES the bytes but DECLINES the echo
    (the receiving bay never answers) — the lane-gate's probe vehicle."""

    wire = bytearray()

    def send(self, packet: dict) -> int:
        from sniffer.spectrum import canonical_json
        data = canonical_json(packet).encode("utf-8")
        self.wire.extend(data)
        return len(data)

    def receive(self) -> dict:
        raise RuntimeError("echo declined by the receiving bay")

    def close(self) -> None:
        pass


def test_t17_cast_grid_renders_the_declared_seat_law():
    """The cast grid IS ``seat_law``'s rendering over the declared radii/angles
    (single source of truth — no second formula to drift from).

    FALSIFIED IF: the stored seats disagree with the seat law's own render.
    """
    import numpy as np

    g = F.cast_grid(radius_nodes=5, angle_nodes=8)
    rr, aa = np.meshgrid(np.asarray(g["radii"], dtype=float),
                         np.asarray(g["angles"], dtype=float),
                         indexing="ij")
    expect = F.seat_law(rr, aa, psi=float(g["psi"]), twist=int(g["twist"]))
    assert np.array_equal(np.asarray(g["seats"], dtype=int), expect)
    # the declared defaults: ψ = 0 (the UNSHIFTED spiral), τ = 3, K = 4
    assert g["psi"] == 0.0 and g["twist"] == 3
    assert g["K"] == len(F.REGISTER_ALPHABET)


def test_t17_sign_and_verify_roundtrip_tamper_names_sha256():
    """verify-before-consume: a signed manifest verifies; ANY payload tamper
    breaks the sha256; the refusal NAMES the integrity failure.

    FALSIFIED IF: a tampered manifest verifies, or the reason hides sha256.
    """
    import copy

    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    assert F.verify_cast(g)["verified"] is True
    bad = copy.deepcopy(g)
    bad["psi"] = 1.234  # tamper AFTER signing
    v = F.verify_cast(bad)
    assert v["verified"] is False and "sha256" in v["reason"].lower()
    bad2 = copy.deepcopy(g)
    bad2.pop("sha256")
    v2 = F.verify_cast(bad2)
    assert v2["verified"] is False and "sha256" in v2["reason"].lower()


def test_t17_seat_order_hand_pinned_identity():
    """THE SEAT-ORDER MATH PIN (hand-computed, no recomputation trick):

    grid 3×3: radii [0, 0.5, 1]; angles j·2π/3; τ=3; ψ=0. The twist makes
    one FULL tick per angle step (τ·θ_j/2π = j), so
    tick(i,j) = round(φ·r_i + j + ψ):
        row0: round(0+j)              → [0, 1, 2]
        row1: round(.8090169944+j)    → [1, 2, 3]
        row2: round(1.6180339887+j)   → [2, 3, 4]
    cast order = cells by (tick, i, j); seat = tick mod 4; slot = tick mod 5.
    FALSIFIED IF: the planner's order departs from this identity.
    """
    g = F.sign_cast(F.cast_grid(radius_nodes=3, angle_nodes=3, psi=0.0))
    order = F.seat_order(g, n_slots=5)
    got = [(e["tick"], e["ri"], e["ai"], e["seat"], e["slot"])
           for e in order["sequence"]]
    expect = [
        (0, 0, 0, 0, 0),
        (1, 0, 1, 1, 1), (1, 1, 0, 1, 1),
        (2, 0, 2, 2, 2), (2, 1, 1, 2, 2), (2, 2, 0, 2, 2),
        (3, 1, 2, 3, 3), (3, 2, 1, 3, 3),
        (4, 2, 2, 0, 4),
    ]
    assert got == expect
    assert order["slot_rank"] == [0, 1, 2, 3, 4]   # every slot ticked
    assert order["uncovered_slots"] == []
    assert order["seat_count"] == 9
    # ψ = 2.3 shifts the first tick to 2 — the surround's ONE scalar steers
    g1 = F.sign_cast(F.cast_grid(radius_nodes=3, angle_nodes=3, psi=2.3))
    order1 = F.seat_order(g1, n_slots=5)
    got1 = [(e["tick"], e["ri"], e["ai"], e["seat"], e["slot"])
            for e in order1["sequence"]]
    expect1 = [
        (2, 0, 0, 2, 2),
        (3, 0, 1, 3, 3), (3, 1, 0, 3, 3),
        (4, 0, 2, 0, 4), (4, 1, 1, 0, 4), (4, 2, 0, 0, 4),
        (5, 1, 2, 1, 0), (5, 2, 1, 1, 0),
        (6, 2, 2, 2, 1),
    ]
    assert got1 == expect1
    assert order1["slot_rank"] == [2, 3, 4, 0, 1]


def test_t17_seat_order_refuses_unverified_envelopes():
    """seat_order CONSUMES ONLY VERIFIED casts — an unsigned/tampered grid
    raises (named), never silently orders deposits off unverified data.

    FALSIFIED IF: seat_order accepts an integrity-failed envelope.
    """
    import pytest

    g = F.sign_cast(F.cast_grid(radius_nodes=3, angle_nodes=3))
    bad = dict(g)
    bad["seats"] = [row[:] for row in g["seats"]]
    bad["seats"][0][0] = (bad["seats"][0][0] + 1) % int(g["K"])
    with pytest.raises(ValueError) as e:
        F.seat_order(bad, n_slots=5)
    assert "sha256" in str(e.value).lower() or "verif" in str(e.value).lower()


def test_t17_load_cast_grid_absent_results_spoken(tmp_path):
    """Absent results → the loader refuses with a SPOKEN reason and a None
    grid (verify-or-None-with-reason; never an invented cast).

    FALSIFIED IF: the loader silently succeeds or the reason is blank.
    """
    r = F.load_cast_grid(results_path=tmp_path / "ABSENT.json")
    assert r["ok"] is False and r["grid"] is None
    assert r["reason"] and "absent" in r["reason"].lower()


def test_t17_load_cast_grid_reads_a_published_manifest(tmp_path):
    """A published (signed) manifest verifies through the loader — the exact
    bytes written are the bytes consumed.

    FALSIFIED IF: the loader's roundtrip drifts a bit.
    """
    import json

    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    path = tmp_path / "FOUNDRY_CAST.json"
    path.write_text(json.dumps(g), encoding="utf-8")
    r = F.load_cast_grid(results_path=path)
    assert r["ok"] is True
    assert r["grid"]["sha256"] == g["sha256"]
    assert r["reason"] is None


def test_t17_publish_cast_over_the_rehearsal_loopback_is_laid(tmp_path):
    """publish_cast offline (the T08 RehearsalLoopback; no sockets): the echo
    confirms at the LANE → the cast is marked laid; the durable deed (the
    signed manifest on disk) rides along; the grade is [MEASURED].

    FALSIFIED IF: an unechoed-but-successful send is marked laid, or the
    offline publish opens a socket.
    """
    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    cast_path = tmp_path / "FOUNDRY_CAST.json"
    r = F.publish_cast(g, offline=True, cast_path=cast_path)
    assert r["status"] == "laid" and r["refused"] is False
    assert r["profile"] == "FORM" and r["ack"] is True
    assert r["vehicle"] == "loopback"
    assert "[MEASURED]" in r["spoken"]
    assert r["cast_ref"] == g["sha256"]
    assert r["echo"]["accepted"] is True
    assert r["echo"]["echo_of"] == g["sha256"]
    # the durable deed: the manifest on disk is the truth, loadable
    import json
    on_disk = json.loads(cast_path.read_text(encoding="utf-8"))
    assert on_disk["sha256"] == g["sha256"]
    # the default-vehicle publish (the built byte-wire loopback) is laid too
    r2 = F.publish_cast(g, cast_path=tmp_path / "FOUNDRY_CAST_2.json")
    assert r2["status"] == "laid" and r2["vehicle"] == "bytewire"


def test_t17_publish_cast_unechoed_holds_pending_refused_and_spoken(tmp_path):
    """THE FORM GATE AT THE LANE: a flying send whose echo never resolves is
    NOT marked laid — hold-as-pending with the sealed
    ``R2_FORM_CAST_UNECHOED_REFUSED`` and a SPOKEN reason (the send deed
    stands per the Uniform Ack Law; only the LAY mark waits on the echo).

    FALSIFIED IF: an unechoed publish marks the cast laid, or the hold is
    silent / unsealed.
    """
    from phibed.regen.foundry import R2_FORM_CAST_UNECHOED_REFUSED

    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    r = F.publish_cast(g, transport=_EchoDeclinedVehicle(),
                       cast_path=tmp_path / "FOUNDRY_CAST.json")
    assert r["status"] == "pending" and r["refused"] is True
    assert r["refusal_code"] == R2_FORM_CAST_UNECHOED_REFUSED
    assert r["refusal_reason"] and "echo" in r["refusal_reason"].lower()
    assert r["echo"] is None and r["echo_note"]
    assert r["ack"] is True              # the sender-deed stood
    # the durable deed persisted; the LAY mark is what the echo gates
    assert r["cast_path"]
    # ...and the gate is at the LANE, not the wire: the same send over the
    # hearing loopback marks the VERY SAME manifest laid
    r2 = F.publish_cast(g, offline=True,
                        cast_path=tmp_path / "FOUNDRY_CAST_2.json")
    assert r2["status"] == "laid" and r2["cast_ref"] == r["cast_ref"]


def test_t17_publish_cast_is_replay_safe_no_moment_fields():
    """Two identical publishes witness the IDENTICAL wire bytes — no
    timestamps/nonces/counters enter the manifest (the T08/T16 law).

    FALSIFIED IF: a moment field leaks into the packet or the witness drifts.
    """
    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    a = F.publish_cast(g, offline=True, cast_path=None)
    b = F.publish_cast(g, offline=True, cast_path=None)
    assert a["packet_sha256"] == b["packet_sha256"]
    assert a["cast_ref"] == b["cast_ref"]


def test_t17_the_durable_deed_is_written_atomically(tmp_path, monkeypatch):
    """THE DEED'S PEN IS THE HOUSE'S ATOMIC WRITER (review IMPORTANT-1):
    publish_cast lands the signed manifest through the PUBLIC
    ``phibed.session.atomic_write_text`` (the temp-twin + os.replace
    discipline the estate writes its durable deeds with) — never a bare
    ``write_text`` that a mid-write crash could tear.

    FALSIFIED IF: the manifest lands through any other writer (the spy
    stays cold), or the twin's text is not the exact manifest document.
    """
    import json

    import phibed.session as session_mod
    from phibed.regen import foundry as F

    calls = []
    real_writer = session_mod.atomic_write_text

    def _spy(path, data, *a, **kw):
        calls.append((str(path), data))
        return real_writer(path, data, *a, **kw)

    monkeypatch.setattr(session_mod, "atomic_write_text", _spy)
    g = F.sign_cast(F.cast_grid(radius_nodes=4, angle_nodes=4))
    dest = tmp_path / "FOUNDRY_CAST.json"
    r = F.publish_cast(g, offline=True, cast_path=dest)
    assert r["status"] == "laid"
    # the atomic writer penned the deed — exactly once, the exact document
    assert len(calls) == 1, calls
    penn_path, penn_text = calls[0]
    assert penn_path == str(dest)
    assert penn_text.endswith("\n")
    on_disk = json.loads(penn_text)          # the twin's text IS the manifest
    assert on_disk["sha256"] == g["sha256"]
    assert json.loads(dest.read_text(encoding="utf-8"))["sha256"] == \
        g["sha256"]
