"""Quantizers mapping trajectory coordinates in [0,1] to round-key material.

Base scheme over Z_26 (manuscript eqs. (3)-(4)):

    phi(t) = u_{min(floor(12 t), 11)},  U = (1,3,5,7,9,11,15,17,19,21,23,25)
    psi(t) = floor(26 t) mod 26

Prime-field family H_p (Definition 14):

    phi_p(t) = 1 + min(floor((p-1) t), p-2)
    psi_p(t) = floor(p t) mod p

All functions take an exact :class:`~fractions.Fraction` (or an
``(numerator, denominator)`` pair through the ``*_nd`` variants) and use
integer floor division only, so cell boundaries are resolved exactly.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from .modular import is_prime, units

UNITS_26: tuple[int, ...] = units(26)
assert UNITS_26 == (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25)


def _check_range(t: Fraction) -> None:
    if not 0 <= t <= 1:
        raise ValueError(f"quantizer argument {t} outside [0,1]")


def phi_index(t: Fraction) -> int:
    """Index j = min(floor(12 t), 11) of the phi-cell containing t."""
    _check_range(t)
    return min((12 * t.numerator) // t.denominator, 11)


def phi(t: Fraction) -> int:
    return UNITS_26[phi_index(t)]


def psi(t: Fraction) -> int:
    _check_range(t)
    return ((26 * t.numerator) // t.denominator) % 26


def phi_p(t: Fraction, p: int) -> int:
    _check_range(t)
    return 1 + min(((p - 1) * t.numerator) // t.denominator, p - 2)


def psi_p(t: Fraction, p: int) -> int:
    _check_range(t)
    return ((p * t.numerator) // t.denominator) % p


@dataclass(frozen=True)
class QuantizerPair:
    """A (diagonal-entry, shift) quantizer pair together with its modulus.

    ``diag_cells`` / ``shift_cells`` give the number of cells of each
    quantizer (12 and 26 for the base scheme) and are used to compute the
    cell widths delta_phi = 1/diag_cells, delta_psi = 1/shift_cells.
    """

    modulus: int
    diag_fn: Callable[[Fraction], int]
    shift_fn: Callable[[Fraction], int]
    diag_cells: int
    shift_cells: int
    name: str

    @property
    def delta_phi(self) -> Fraction:
        return Fraction(1, self.diag_cells)

    @property
    def delta_psi(self) -> Fraction:
        return Fraction(1, self.shift_cells)

    def diag_index(self, t: Fraction) -> int:
        """Cell index of t for the diagonal quantizer (capped like phi)."""
        _check_range(t)
        return min((self.diag_cells * t.numerator) // t.denominator, self.diag_cells - 1)

    def shift_index(self, t: Fraction) -> int:
        _check_range(t)
        return ((self.shift_cells * t.numerator) // t.denominator) % self.shift_cells


BASE_Z26 = QuantizerPair(26, phi, psi, 12, 26, "Z26 (phi, psi)")


def prime_field_quantizers(p: int) -> QuantizerPair:
    if not is_prime(p):
        raise ValueError(f"{p} is not prime")
    if p < 3:
        raise ValueError("p must be at least 3 so that phi_p has a non-empty range")
    return QuantizerPair(p, lambda t: phi_p(t, p), lambda t: psi_p(t, p), p - 1, p, f"GF({p})")
