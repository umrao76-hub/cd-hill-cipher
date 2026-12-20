import random
from fractions import Fraction as F

import pytest

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import CDHillCipher
from cdhill.contraction import diag_frac
from cdhill.kpa import random_contraction, random_gl


def base(horizon="auto"):
    return CDHillCipher.base(I.K_BASE, I.SEC5_A, I.SEC5_B, I.SEC5_X0, horizon=horizon)


def test_example1():
    assert base().encrypt_text("MATH") == "EKST"


def test_example3():
    c = base()
    assert c.encrypt_text("MEETMEATNOON") == "BMFOPOUTWHRW"
    assert c.decrypt_text("BMFOPOUTWHRW") == "MEETMEATNOON"


def test_auto_horizon_is_nstar():
    c = base()
    assert c.schedule.horizon == 3


def test_reseed_rotation_happens():
    c = base()
    rks = c.round_keys(7)
    assert [rk.reseeded_after for rk in rks] == [False, False, True, False, False, True, False]
    # block 4 uses T(rotate(x3))
    x3 = rks[2].x
    rot = x3[1:] + x3[:1]
    assert rks[3].x == c.schedule.T.apply(rot)


def test_padding():
    c = base()
    with pytest.raises(ValueError):
        c.encrypt_text("ABC")
    ct = c.encrypt_text("ABC", pad="X")
    assert c.decrypt_text(ct) == "ABCX"


def test_rejects_non_invertible_key():
    with pytest.raises(ValueError):
        CDHillCipher.base(((2, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)),
                          I.SEC5_A, I.SEC5_B, I.SEC5_X0)


@pytest.mark.parametrize("seed", range(10))
def test_random_round_trip(seed):
    rng = random.Random(seed)
    K, _ = random_gl(rng)
    a, b, x0 = random_contraction(rng)
    c = CDHillCipher.base(K, diag_frac(a), b, x0)
    msg = [tuple(rng.randrange(26) for _ in range(4)) for _ in range(30)]
    cts, _ = c.encrypt_blocks(msg)
    assert c.decrypt_blocks(cts)[0] == msg


def test_polyalphabetic():
    c = base(horizon=None)
    cts, _ = c.encrypt_blocks([mz.text_to_numbers("MATH")] * 3)
    assert len(set(cts)) == 3
