from fractions import Fraction as F

from cdhill.keyspace import brute_force_gl_order, gl4_z26, singular_probability_z26, storage_bits
from cdhill import modular as mz


def test_gl4_values():
    g = gl4_z26()
    assert g["GL4_Z2"] == 20160
    assert g["GL4_Z13"] == 28560 * 28548 * 28392 * 26364
    assert abs(g["bits"] - 73.4) < 0.05


def test_brute_force_small():
    assert brute_force_gl_order(2, 3) == mz.gl_order_prime_field(2, 3) == 48
    assert brute_force_gl_order(2, 6) == mz.gl_order_mod(2, 6)


def test_remark8():
    sp = singular_probability_z26()
    assert sp["crt_factorisation_ok"]
    assert abs(float(sp["p_singular"]) - 0.718) < 5e-4


def test_storage():
    assert storage_bits(True)["total_bits"] == 1616
    assert storage_bits(False)["total_bytes"] == F(106)
