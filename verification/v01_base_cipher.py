"""Section 5: base key, trajectory, Table 2, Examples 1-3 and Remark 6."""

from __future__ import annotations

from fractions import Fraction

from cdhill import modular as mz
from cdhill import paper_inputs as I
from cdhill.cipher import CDHillCipher
from cdhill.contraction import AffineContraction, sup_dist
from cdhill.horizons import freezing_bounds, horizon_ratio, reseed_horizon
from cdhill.report import Recorder, write_json

from .common import Context

NAME = "Base cipher and Section 5 worked examples (Examples 1-3)"


def _enc(cipher: CDHillCipher, text: str):
    blocks = mz.split_blocks(mz.text_to_numbers(text), len(cipher.K))
    cts, rks = cipher.encrypt_blocks(blocks)
    return cts, rks, mz.numbers_to_text(v for c in cts for v in c)


def run(ctx: Context):
    r = Recorder(NAME)
    K = mz.as_matrix(I.K_BASE)

    # --- base key ---------------------------------------------------------
    r.exact("sec5.det_K_int", "det K over the integers", mz.det_int(K), key="det_K_int")
    r.exact("sec5.det_K_mod26", "det K mod 26 (must be a unit)", mz.det_mod(K, 26), key="det_K_mod26")
    K_inv = mz.mat_inv_mod(K, 26)
    r.exact("sec5.K_inv", "K^{-1} mod 26 computed from the adjugate", K_inv, key="K_inv")
    r.prop("sec5.K_Kinv_identity", "K K^{-1} = I (mod 26) for the computed inverse",
           mz.mat_mul(K, K_inv, 26) == mz.identity(4), location="Sec. 5")

    # --- trajectory ---------------------------------------------------------
    T = AffineContraction(I.SEC5_A, I.SEC5_B)
    r.prop("sec5.lemma2", "Section 5 contraction satisfies Lemma 2", T.satisfies_lemma2(), location="Sec. 5")
    xs = T.fixed_point()
    r.exact("sec5.x_star", "fixed point x* = b/(1-k)", xs, key="sec5_x_star")
    traj = T.trajectory(I.SEC5_X0, 3)
    for n in (1, 2, 3):
        r.exact(f"sec5.x{n}", f"iterate x_{n}", traj[n], key=f"sec5_x{n}")
    R = sup_dist(traj[1], traj[0])
    r.exact("sec5.R", "R = ||x1 - x0||_inf", R, key="sec5_R")
    ratio = horizon_ratio(I.SEC5_DELTA_PHI, T.k, R)
    r.numeric("sec5.horizon_ratio", "ln((1/12) 0.5 / 0.4) / ln 0.5 (value inside the floor)",
              ratio, key="sec5_ratio", abs_tol=5e-4)
    r.exact("sec5.N_star", "N* from eq. (9) (exact evaluation)", reseed_horizon(T, I.SEC5_X0), key="sec5_N_star")

    # --- Table 2 --------------------------------------------------------------
    base_noreseed = CDHillCipher.base(K, I.SEC5_A, I.SEC5_B, I.SEC5_X0, horizon=None)
    rks = base_noreseed.round_keys(12)
    table2 = [{"n": rk.n, "D": rk.diag, "v": rk.shift} for rk in rks[:3]]
    r.exact("table2", "Round-key material (D_n, v_n) for n = 1, 2, 3", table2, key="table2")
    write_json(ctx.path("tables", "table2_round_keys.json"),
               [{"n": rk.n, "x_n": rk.x, "D_n": rk.diag, "v_n": rk.shift} for rk in rks])

    # --- Example 1 --------------------------------------------------------------
    P = mz.text_to_numbers(I.EX1_PLAIN)
    D1 = rks[0].diag
    D1P_raw = tuple(d * p for d, p in zip(D1, P))
    r.exact("ex1.D1P_raw", "D_1 P before reduction", D1P_raw, key="ex1_D1P_raw")
    D1P = mz.vec_mod(D1P_raw, 26)
    r.exact("ex1.D1P_mod", "D_1 P mod 26", D1P, key="ex1_D1P_mod")
    KD1P_raw = mz.mat_vec(K, D1P)
    r.exact("ex1.KD1P_raw", "K (D_1 P) before reduction", KD1P_raw, key="ex1_KD1P_raw")
    r.exact("ex1.KD1P_mod", "K (D_1 P) mod 26", mz.vec_mod(KD1P_raw, 26), key="ex1_KD1P_mod")
    cipher = CDHillCipher.base(K, I.SEC5_A, I.SEC5_B, I.SEC5_X0)  # horizon = N* (Algorithm 1)
    cts, _, text = _enc(cipher, I.EX1_PLAIN)
    r.exact("ex1.C1", "C_1 = K D_1 P + v_1 (mod 26)", cts[0], key="ex1_C1")
    r.exact("ex1.text", "Example 1 ciphertext", text, key="ex1_text")
    r.prop("ex1.decrypt", "Decryption (eq. 7) recovers MATH", cipher.decrypt_text(text) == I.EX1_PLAIN,
           cipher.decrypt_text(text), location="Example 1")

    # --- Example 2 --------------------------------------------------------------
    Pc = mz.text_to_numbers(I.EX2_PLAIN)
    c2 = cipher.encrypt_block_with(rks[1], Pc)
    r.exact("ex2.C2", "CODE under the round-2 key", c2, key="ex2_C2")
    r.exact("ex2.text", "Example 2 ciphertext", mz.numbers_to_text(c2), key="ex2_text")
    r.exact("ex2.round1_text", "CODE under the round-1 key", mz.numbers_to_text(cipher.encrypt_block_with(rks[0], Pc)),
            key="ex2_round1_text")
    r.prop("ex2.decrypt", "Decryption under round-2 key recovers CODE",
           cipher.decrypt_block_with(rks[1], c2) == Pc, location="Example 2")

    # --- Example 3 --------------------------------------------------------------
    cts3, rks3, text3 = _enc(cipher, I.EX3_PLAIN)
    r.exact("ex3.blocks", "MEET|MEAT|NOON ciphertext blocks", cts3, key="ex3_blocks")
    r.exact("ex3.text", "Example 3 ciphertext", text3, key="ex3_text")
    r.prop("ex3.decrypt", "Decryption recovers MEETMEATNOON", cipher.decrypt_text(text3) == I.EX3_PLAIN,
           cipher.decrypt_text(text3), location="Example 3")

    # --- Remark 6 ------------------------------------------------------------------
    fb = freezing_bounds(T, I.SEC5_X0)
    r.exact("rem6.eta_phi", "eta_phi = min_i dist(x*_i, Z/12)", fb["eta_phi"], key="rem6_eta_phi")
    r.exact("rem6.eta_psi", "eta_psi = min_i dist(x*_i, Z/26)", fb["eta_psi"], key="rem6_eta_psi")
    r.exact("rem6.N_eta_phi", "N(eta_phi)", fb["N_eta_phi"], key="rem6_N_eta_phi")
    r.exact("rem6.N_eta_psi", "N(eta_psi)", fb["N_eta_psi"], key="rem6_N_eta_psi")
    mats = [rk.material for rk in rks]
    changes = [rks[j].n for j in range(1, len(rks)) if mats[j] != mats[j - 1]]
    constant_from = max(changes) if changes else 1
    r.exact("rem6.constant_from", "First block from which the key stream (no re-seeding) is constant",
            constant_from, key="rem6_constant_from")
    r.prop("rem6.changes_at_4_5_6", "The key changes at blocks 4, 5 and 6",
           all(n in changes for n in (4, 5, 6)), {"blocks_where_key_changes": changes}, location="Remark 6")
    r.prop("rem6.consistent_with_prop5b", "Key constant for n > max(N(eta_phi), N(eta_psi))",
           all(mats[j] == mats[-1] for j in range(fb["N_eta_max"], len(mats))),
           {"guaranteed_constant_after": fb["N_eta_max"], "observed_constant_from": constant_from},
           location="Remark 6 / Prop. 5(b)")
    return r.checks
