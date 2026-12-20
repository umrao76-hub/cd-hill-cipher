import random

from cdhill import modular as mz
from cdhill.kpa import linear_kpa_solve, run_experiment, run_trial, static_encrypt, random_gl, summarize


def test_static_solver_recovers_key():
    rng = random.Random(5)
    K, _ = random_gl(rng)
    v = (1, 2, 3, 4)
    while True:
        P = [tuple(rng.randrange(26) for _ in range(4)) for _ in range(5)]
        try:
            Ks, vs = linear_kpa_solve(P, [static_encrypt(K, v, p) for p in P])
            break
        except ValueError:
            continue
    assert Ks == K and vs == v


def test_trial_invariants():
    rng = random.Random(7)
    for t in range(30):
        r = run_trial(rng, 7, t)
        assert r.static_recovered
        assert r.identity10_holds
        assert not r.K_hat_equals_K


def test_experiment_is_deterministic():
    a = summarize(run_experiment(3, 25))
    b = summarize(run_experiment(3, 25))
    assert a == b
