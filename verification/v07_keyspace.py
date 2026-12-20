"""Sections 6.3 and 6.5, Remark 8 and Proposition 16: exact keyspace arithmetic."""

from __future__ import annotations

import math

from cdhill import modular as mz
from cdhill.keyspace import (brute_force_gl_order, gl4_z26, singular_probability_z26, storage_bits,
                             working_memory_bits)
from cdhill.report import Recorder, write_json

from .common import Context

NAME = "Keyspace and storage (Sections 6.3, 6.5, Remark 8, Proposition 16)"


def run(ctx: Context):
    r = Recorder(NAME)
    g = gl4_z26()
    r.exact("keyspace.GL4_Z2", "|GL4(Z2)| from the product formula", g["GL4_Z2"], key="GL4_Z2")
    r.prop("keyspace.GL4_Z2_bruteforce", "|GL4(Z2)| by enumerating all 2^16 matrices equals the formula",
           brute_force_gl_order(4, 2) == g["GL4_Z2"], location="Sec. 6.3")
    small = [(2, 13), (3, 3), (2, 5)] + ([] if ctx.quick else [(2, 26)])
    ok_small = {f"GL{n}(Z{m})": brute_force_gl_order(n, m) == mz.gl_order_mod(n, m) for n, m in small}
    r.prop("keyspace.formula_small_cases", "Group-order formula agrees with brute-force enumeration on small cases",
           all(ok_small.values()), ok_small, location="Sec. 6.3")
    r.exact("keyspace.GL4_Z13_exact", "|GL4(Z13)| exact value, product of (13^4 - 13^i), i = 0..3", g["GL4_Z13"],
            key="GL4_Z13_exact")
    r.numeric("keyspace.GL4_Z13", "|GL4(Z13)| (manuscript gives 6.10e17)", float(g["GL4_Z13"]),
              key="GL4_Z13_approx", rel_tol=0.005)
    r.info("keyspace.GL4_Z26_exact", "|GL4(Z26)| exact value", g["GL4_Z26"], location="Sec. 6.3")
    r.prop("keyspace.crt", "|GL4(Z26)| = |GL4(Z2)| |GL4(Z13)| (CRT)", g["crt_product_ok"], location="Sec. 6.3")
    r.numeric("keyspace.GL4_Z26", "|GL4(Z26)| (manuscript gives 1.23e22)", float(g["GL4_Z26"]),
              key="GL4_Z26_approx", rel_tol=0.005)
    r.numeric("keyspace.bits", "log2 |GL4(Z26)|", g["bits"], key="GL4_Z26_bits", abs_tol=0.05)

    sp = singular_probability_z26()
    r.numeric("rem8.factor_Z2", "|GL4(Z2)|/2^16", float(sp["factor_Z2"]), key="rem8_factor_Z2", abs_tol=5e-5)
    r.numeric("rem8.factor_Z13", "|GL4(Z13)|/13^16", float(sp["factor_Z13"]), key="rem8_factor_Z13", abs_tol=5e-5)
    r.numeric("rem8.p_singular", "1 - |GL4(Z26)|/26^16", float(sp["p_singular"]), key="rem8_p_singular",
              abs_tol=5e-4)
    r.prop("rem8.crt_factorisation", "|GL4(Z26)|/26^16 = (|GL4(Z2)|/2^16)(|GL4(Z13)|/13^16) exactly "
           "(no squared factor; reviewer's 'squared' reading is a PDF artefact)", sp["crt_factorisation_ok"],
           location="Remark 8")

    b31 = math.log2(mz.gl_order_prime_field(4, 31))
    r.numeric("prop16.bits_p31", "log2 |GL4(GF(31))|", b31, key="prop16_bits_p31", abs_tol=0.05)
    r.info("prop16.bits_p257", "log2 |GL4(GF(257))| (for the GF(257) instantiation of Sec. 7.10)",
           round(math.log2(mz.gl_order_prime_field(4, 257)), 3), location="Prop. 16")

    dense, diag = storage_bits(True), storage_bits(False)
    r.exact("storage.dense_bits", "Secret size, dense A (bits)", dense["total_bits"], key="storage_dense_bits")
    r.exact("storage.dense_bytes", "Secret size, dense A (bytes)", dense["total_bytes"], key="storage_dense_bytes")
    r.exact("storage.diag_bits", "Secret size, diagonal A (bits)", diag["total_bits"], key="storage_diag_bits")
    r.exact("storage.diag_bytes", "Secret size, diagonal A (bytes)", diag["total_bytes"], key="storage_diag_bytes")
    w = working_memory_bits()
    r.exact("storage.working_bits", "Per-block working memory (bits)", w["total_bits"], key="working_bits")
    r.numeric("storage.working_bytes", "Per-block working memory (bytes, manuscript rounds 57)",
              float(w["total_bytes"]), key="working_bytes", abs_tol=0.5)
    write_json(ctx.path("keyspace", "keyspace.json"),
               {"GL4": g, "remark8": sp, "GL4_GF31_bits": b31, "storage_dense": dense, "storage_diag": diag,
                "working_memory": w, "small_case_bruteforce": ok_small})
    return r.checks
