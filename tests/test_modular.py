import random

import pytest
import sympy

from cdhill import modular as mz


def test_units_of_26():
    assert mz.units(26) == (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25)


@pytest.mark.parametrize("seed", range(20))
def test_det_matches_sympy(seed):
    rng = random.Random(seed)
    n = rng.randrange(1, 7)
    M = mz.as_matrix([[rng.randrange(-30, 30) for _ in range(n)] for _ in range(n)])
    assert mz.det_int(M) == sympy.Matrix(M).det()


@pytest.mark.parametrize("seed", range(20))
def test_inverse_mod_26_matches_sympy(seed):
    rng = random.Random(100 + seed)
    while True:
        M = mz.as_matrix([[rng.randrange(26) for _ in range(4)] for _ in range(4)])
        if mz.is_invertible_mod(M, 26):
            break
    inv = mz.mat_inv_mod(M, 26)
    assert mz.mat_mul(M, inv, 26) == mz.identity(4)
    assert inv == mz.as_matrix(sympy.Matrix(M).inv_mod(26).tolist())


def test_singular_raises():
    with pytest.raises(ValueError):
        mz.mat_inv_mod(((2, 0), (0, 1)), 26)


def test_gl_orders():
    assert mz.gl_order_prime_field(4, 2) == 20160
    assert mz.gl_order_mod(4, 26) == mz.gl_order_prime_field(4, 2) * mz.gl_order_prime_field(4, 13)
    assert mz.gl_order_mod(2, 4) == 96  # known value


def test_text_round_trip():
    assert mz.numbers_to_text(mz.text_to_numbers("Hello World")) == "HELLOWORLD"
    with pytest.raises(ValueError):
        mz.split_blocks((1, 2, 3), 2)
