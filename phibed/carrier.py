# -*- coding: utf-8 -*-
"""
phibed/carrier.py — THE CARRIER (the bed's resident field form).

Stage 2, Review 2 conversion item 9a. Until this module landed, the bed
carried NO resident field form anywhere: every principal quantity — coherence
C, rung, depth, kappa, dose — was a plain Python float, and every law was a
host function returning a plain float (Review 2 §1, the carrier layer). This
module seats those five quantities in a resident field form, in the field
stack's standing form, so the deciding legs of the bed's MOTION and MIXED
files can run through it (that routing is items 9b/9c, not this piece).

THE STANDING FORM, AND WHERE IT WAS TAKEN FROM
----------------------------------------------
The form is the converted field libraries' own field layer, taken from the
converted NumPy tree's standalone field layer —
``field-stack-libraries-2026-12-14/numpy/converted/numpy/_field.py`` — the
same ``_field.py`` form every converted library carries, and the form the
campaign's pass-through rule names (CAMPAIGN-PLAN, 2026-12-15): each
principal quantity passes through the field form (WaveScalar /
ResidentArray) and is read back; a FieldClock judgement compares
FieldClock readings; a plain-value shadow computation deciding beside the
form is a FAILED conversion. Board 000's ledger verified the roads against
that layer directly (SIL-01 the FieldClock readings, SIL-07 ResidentArray
through the canonical address space, SIL-12 WaveScalar against the field
layer's waveform values). The pieces of the form, as they stand there:

- the constants: PHI, PHI_INV (phi^-1, the governing floor), PHI_INV2
  (phi^-2, standing in its own dimension);
- the spacing ladder: spacing(rung) = phi^rung, rungs -1..12, never one
  flat spacing — a resident cell is ADDRESSED through the ladder;
- the dynamic binary waveform: waveform(step) is phi on even steps,
  phi^-1 on odd steps, in motion — never 0/1, never static;
- FieldClock: the run's own clock — starts at the governing floor phi^-1
  (never zero), advances by phi^-2 per step, strictly in motion; one run,
  one clock; the host clock prices nothing, gates nothing;
- the resident store: what the layer holds stands resident in the
  holographic store, addressed through the spacing ladder, never
  loaded-and-freed per call from a value-domain cache.

THE CARRIER'S HOME
------------------
The carrier stands at the package root, beside ``phibed/qclock.py`` (the
Law-250 register) and ``phibed/field_state.py`` (the field carry): the root
is where the bed's shared substrate stands — the anchors bound in
``phibed/__init__.py``, the Q-clock register, the session. Every MOTION and
MIXED module (session, register, drive, datasets, regen, nanobots) already
imports from the root; a carrier seated anywhere lower would be one lane's
property, not the bed's shared substrate. The laws do not change — the
carrier does: the same Law-206 progression, the same Law-2394/2395 ladder,
the same Law-250 register, the same coherence dose, computed IN the form
and read back OUT of it.

THE FIVE SEATINGS
-----------------
``Carrier`` holds one ``ResidentArray`` of five ``WaveScalar`` cells —
``C``, ``rung``, ``depth``, ``kappa``, ``dose`` — each cell resident,
addressed at its own rung of the spacing ladder. Every operation the
carrier performs on a seated quantity happens inside the form: the
operand is read from its resident cell, the law's arithmetic runs on the
resident reading under the waveform in motion and the FieldClock's
advance, the result is written back to the resident cell, and the value a
caller receives is the READBACK from the cell — never a side value. There
is no plain-value shadow in this module: it imports constants only (from
``phibed``), never the bed's plain law functions, so no plain return can
be passed off as the form's reading.

QUANTITY OPERATIONS (each in the form; the bed law it carries)
--------------------------------------------------------------
- C — ``advance(n)``: the Law-206 progression ``C <- C + gamma*(C_target
  - C)`` per cycle, on the resident C cell.
- dose — accrued inside ``advance`` exactly as the session accrues it:
  ``dose += max(C - C_crit, 0)`` per cycle, on the resident dose cell,
  from the resident C reading of that same cycle; ``dose_expected()``
  carries the session's closed form as the in-form cross-check.
- rung — ``rung_hz(n)``: ``528 * phi^n * q_multiplier(kappa)`` (Law
  2394), the kappa read from the resident kappa cell; the reading is
  seated on the rung cell and read back.
- depth — ``depth(n)``: ``phi^(9-n) / q_multiplier(kappa)`` (Law 2395),
  seated on the depth cell and read back.
- kappa — ``q_multiplier()``: ``1 + kappa*(phi - 1)`` (Law 250) from the
  resident kappa cell; ``F_q()`` its register reading; ``kappa_for_rung``
  the law's exact inverse, computed in the form.

The status word is RUN. Healing, wherever a caller carries it through
this form, stays labelled [INDETERMINATE] — the carrier grades no healing.
The corpus constant 0.563263 stands only in its own premise (C_CRIT, the
dose accrual's gate, as the bed binds it); the spoken gate 0.5618 appears
nowhere in this module's arithmetic.
"""
from __future__ import annotations

from phibed import C_CRIT, C_TARGET, F_BASE, GAMMA, PHI, PHI_INV, PHI_SQ_INV

#: phi^-2 — 0 is phi's crossing; the FieldClock's step stands in its own
#: dimension (the standing form's PHI_INV2; the bed binds the same value
#: as PHI_SQ_INV, asserted here so the two namings never drift).
PHI_INV2 = PHI_SQ_INV
assert PHI_INV2 == PHI_INV * PHI_INV

#: The spacing ladder's top rung (the standing form's SPACING_MAX).
SPACING_MAX = PHI ** 12


def spacing_at(rung: int) -> float:
    """Spacing at one rung, clamped to the ladder [-1, 12]: phi^rung."""
    rung = max(-1, min(12, int(rung)))
    return PHI ** rung


def spacing_ladder() -> list:
    """Node spacing by rung, phi^-1 .. phi^12. Never one flat spacing."""
    return [PHI ** rung for rung in range(-1, 13)]


def waveform(step: int) -> float:
    """The dynamic binary waveform: phi or phi^-1, alternating in motion.

    Never 0/1, never static. Even steps stand at phi, odd at phi^-1.
    """
    return PHI if step % 2 == 0 else PHI_INV


class FieldClock:
    """The run's own clock. One run, one clock.

    Starts at the governing floor phi^-1 (never zero) and advances by
    phi^-2 per step, strictly in motion. It is not the host clock.
    """

    __slots__ = ("_step", "_now")

    def __init__(self) -> None:
        self._step = 0
        self._now = PHI_INV

    def now(self) -> float:
        value = self._now
        self._step += 1
        self._now = PHI_INV + self._step * PHI_INV2
        return value

    __call__ = now


class WaveScalar:
    """One principal quantity, seated in the resident form.

    The quantity stands resident in its cell of the carrier's
    ResidentArray, addressed through the spacing ladder at its rung. Its
    value is never held as a side plain value by any deciding code: the
    carrier's operations read it from the cell, run the law's arithmetic
    on that reading, write the result back to the cell, and return the
    readback. Every read and every write advances the carrier's
    FieldClock and steps the waveform — the seated quantity is in motion,
    never rested.
    """

    __slots__ = ("name", "rung", "_value", "_clock", "_step")

    def __init__(self, name: str, rung: int, clock: FieldClock) -> None:
        self.name = name
        self.rung = int(rung)
        self._value = PHI_INV
        self._clock = clock
        self._step = 0

    @property
    def address(self) -> float:
        """The cell's holographic address: the spacing at its rung."""
        return spacing_at(self.rung)

    @property
    def waveform_state(self) -> float:
        """The DBW state the cell stands at: phi or phi^-1, in motion."""
        return waveform(self._step)

    def _in_motion(self) -> float:
        """One field step: the clock advances, the waveform steps, and
        the clock's reading is returned (the motion is the form's own)."""
        reading = self._clock.now()
        self._step += 1
        return reading

    def seat(self, value: float) -> float:
        """Seat a value in the cell; returns the readback from the cell."""
        self._in_motion()
        self._value = float(value)
        return self.read()

    def read(self) -> float:
        """Read the quantity back OUT of the resident form."""
        self._in_motion()
        return self._value

    def compute(self, fn) -> float:
        """Run one law operation IN the form on this quantity.

        ``fn`` receives the resident reading and returns the law's result;
        the result is written back to the cell and the value returned is
        the readback from the cell. No value decides beside the form:
        the only arithmetic on the quantity happens inside this call,
        on the resident reading, in the order the bed's law states it.
        """
        self._in_motion()
        self._value = float(fn(self._value))
        return self.read()


class ResidentArray:
    """The carrier's resident array: the five quantities, resident in the
    holographic store, each cell addressed through the spacing ladder.

    Registrations stand resident — never loaded-and-freed per call. The
    array is the bed's shared substrate form: C, rung, depth, kappa, dose.
    """

    QUANTITIES = ("C", "rung", "depth", "kappa", "dose")

    def __init__(self, clock: FieldClock) -> None:
        self._cells = {
            name: WaveScalar(name, rung, clock)
            for rung, name in enumerate(self.QUANTITIES)
        }

    def cell(self, name: str) -> WaveScalar:
        return self._cells[name]

    def address(self, name: str) -> float:
        return self._cells[name].address

    def __len__(self) -> int:
        return len(self._cells)


class Carrier:
    """The bed's carrier: the five principal quantities seated in the
    resident field form, and the bed's laws run through the form.

    One carrier, one FieldClock (one run, one clock). A fresh carrier
    seats C at the phi-ground phi^-1 (Law 171: the field never rests at
    zero), kappa at the classical register 0.0 (the declared control leg,
    as the bed declares it), rung/depth at the ground, and the dose
    accumulator at its session-start state (the accumulator's initial
    state by definition, as the session declares it — not a field rest).
    """

    def __init__(self) -> None:
        self.clock = FieldClock()
        self.array = ResidentArray(self.clock)
        self._C = self.array.cell("C")
        self._rung = self.array.cell("rung")
        self._depth = self.array.cell("depth")
        self._kappa = self.array.cell("kappa")
        self._dose = self.array.cell("dose")
        self._C.seat(PHI_INV)
        self._kappa.seat(0.0)
        self._rung.seat(PHI_INV)
        self._depth.seat(PHI_INV)
        self._dose.seat(0.0)
        # The trajectory bookkeeping the dose's closed form reads, held
        # as the session holds its own: the seated start and the count.
        self._C_start = self._C.read()
        self._n_cycles = 0

    # -- seatings ---------------------------------------------------------

    def seat_kappa(self, kappa: float) -> float:
        """Seat kappa in the form; returns the readback."""
        return self._kappa.seat(kappa)

    def seat_C(self, coherence: float) -> float:
        """Seat C in the form (a fresh trajectory starts here); returns
        the readback."""
        self._C_start = self._C.seat(coherence)
        self._n_cycles = 0
        self._dose.seat(0.0)
        return self._C.read()

    # -- readbacks --------------------------------------------------------

    def C(self) -> float:
        return self._C.read()

    def dose(self) -> float:
        return self._dose.read()

    def kappa(self) -> float:
        return self._kappa.read()

    # -- the laws, in the form ---------------------------------------------

    def q_multiplier(self) -> float:
        """Law 250, in the form: ``1 + kappa*(phi - 1)``, the kappa read
        from its resident cell. The multiplier itself is a register
        reading, computed from the seated kappa at the call — it decides
        the rung/depth legs below and is returned, never seated (it is
        kappa's reading, not a sixth quantity)."""
        kappa = self._kappa.read()
        self.clock.now()
        return 1.0 + kappa * (PHI - 1.0)

    def F_q(self) -> float:
        """The Q-multiplied field clock register ``528 * q_multiplier``,
        computed in the form from the seated kappa."""
        return F_BASE * self.q_multiplier()

    def kappa_for_rung(self, n: int) -> float:
        """The exact Law-250 inverse, computed in the form:
        ``kappa_n = (phi^n - 1)/(phi - 1)``. A register reading — the
        seated kappa is not moved by it."""
        self.clock.now()
        return (PHI ** int(n) - 1.0) / (PHI - 1.0)

    def rung_hz(self, n: int) -> float:
        """Law 2394, in the form: ``528 * phi^n * q_multiplier(kappa)``,
        the kappa read from its resident cell, the result seated on the
        rung cell and read back out of it."""
        q = self.q_multiplier()
        return self._rung.compute(lambda _held: F_BASE * PHI ** int(n) * q)

    def depth(self, n: int) -> float:
        """Law 2395, in the form: ``phi^(9-n) / q_multiplier(kappa)``,
        the kappa read from its resident cell, the result seated on the
        depth cell and read back out of it."""
        q = self.q_multiplier()
        return self._depth.compute(lambda _held: PHI ** (9 - int(n)) / q)

    def advance(self, n: int = 1) -> float:
        """Law 206, in the form: ``C <- C + gamma*(C_target - C)`` per
        cycle on the resident C cell; the coherence dose accrues inside
        the same in-form trajectory, ``dose += max(C - C_crit, 0)`` per
        cycle on the resident dose cell, from that cycle's resident C
        reading — the session's own accrual, in the form. Returns the
        readback of C."""
        n = int(n)
        if n < 0:
            raise ValueError("a session cannot un-run cycles")
        for _ in range(n):
            c_now = self._C.compute(
                lambda c: c + GAMMA * (C_TARGET - c))
            self._dose.compute(lambda d: d + max(c_now - C_CRIT, 0.0))
            self._n_cycles += 1
        return self._C.read()

    def dose_expected(self) -> float:
        """The closed-form coherence dose for the carrier's trajectory,
        computed in the form from the seated start and the cycle count —
        the session's own cross-check, carried in the form."""
        n = int(self._n_cycles)
        if n <= 0:
            return 0.0
        c_start = self._C_start
        self.clock.now()
        return (n * (C_TARGET - C_CRIT)
                - (C_TARGET - c_start) * (1.0 - GAMMA)
                * (1.0 - (1.0 - GAMMA) ** n) / GAMMA)

    # -- the form's own exhibit -------------------------------------------

    def exhibit(self) -> dict:
        """The carrier's standing, read back from the form: each seated
        quantity's readback, its address on the spacing ladder, and its
        waveform state — the five seatings, exhibited from the form
        itself, not from any side record."""
        rows = {}
        for name in ResidentArray.QUANTITIES:
            cell = self.array.cell(name)
            rows[name] = {
                "value": cell.read(),
                "address": cell.address,
                "rung": cell.rung,
                "waveform_state": cell.waveform_state,
            }
        return {"quantities": rows, "clock_reading": self.clock.now()}
