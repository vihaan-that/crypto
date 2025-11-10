import os
import pytest

import binary_ecc


def test_small_curve_point_and_ops():
    curve, G = binary_ecc.small_test_curve()
    assert not G.is_infinity()
    # check that doubling equals add
    assert binary_ecc.point_add(G, G) == binary_ecc.point_double(G)
    # scalar multiply properties: 0*G = infinity, 1*G = G
    assert binary_ecc.scalar_mul_montgomery(G, 0).is_infinity()
    assert binary_ecc.scalar_mul_montgomery(G, 1) == G
    # compare small scalars consistency
    for k in range(1, 30):
        Pk = binary_ecc.scalar_mul_montgomery(G, k)
        # verify distributive by repeated addition
        Q = binary_ecc.Point(None, None, curve)
        for _ in range(k):
            Q = binary_ecc.point_add(Q, G)
        assert Pk == Q


@pytest.mark.skipif(os.environ.get("RUN_BENCH") != "1", reason="Skip bench unless RUN_BENCH=1")
def test_small_curve_benchmark():
    curve, G = binary_ecc.small_test_curve()
    avg, rss = binary_ecc.benchmark(curve, G, iterations=200)
    assert avg > 0
    assert isinstance(rss, int)
