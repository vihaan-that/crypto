import os
import pytest

import ecc_fp


def test_secp256r1_group_order_double_and_add():
    curve = ecc_fp.secp256r1_curve()
    G = curve.generator()
    # n*G should be point at infinity
    P = ecc_fp.scalar_mul_double_and_add(G, curve.n)
    assert P.is_infinity()


def test_secp256r1_group_order_montgomery():
    curve = ecc_fp.secp256r1_curve()
    G = curve.generator()
    P = ecc_fp.scalar_mul_montgomery_ladder(G, curve.n)
    assert P.is_infinity()


def test_scalar_mul_correctness_small():
    # small curve to validate algebra quickly
    # y^2 = x^3 + ax + b over prime 97, curve: y^2 = x^3 + 2x + 3
    p = 97
    a = 2
    b = 3
    # some small known point
    Gx = 3
    Gy = 6
    n = 5 * 97  # dummy large order, we won't test order here
    curve = ecc_fp.Curve(p, a, b, Gx, Gy, n)
    G = curve.generator()
    # compare double-and-add vs montgomery ladder for several scalars
    for k in [1, 2, 3, 10, 12345]:
        P1 = ecc_fp.scalar_mul_double_and_add(G, k)
        P2 = ecc_fp.scalar_mul_montgomery_ladder(G, k)
        assert P1 == P2


@pytest.mark.skipif(os.environ.get("RUN_BENCH") != "1", reason="Benchmark skipped unless RUN_BENCH=1")
def test_benchmark_secp256r1():
    # This is a microbenchmark that runs many scalar multiplications.
    # It is skipped by default to avoid long test times. To run, set RUN_BENCH=1.
    curve = ecc_fp.secp256r1_curve()
    avg, rss = ecc_fp.benchmark_scalar_mul(curve, iterations=1000, method="montgomery")
    # basic sanity: avg should be finite and rss an int
    assert avg > 0
    assert isinstance(rss, int)
