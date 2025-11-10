"""Elliptic curves over binary fields GF(2^m) using polynomial basis (Python ints).

This module implements:
- GF2m arithmetic: addition (XOR), carry-less multiplication, modular reduction
- multiplicative inverse via extended Euclidean for polynomials over GF(2)
- short Weierstrass form for binary curves: y^2 + x*y = x^3 + a*x^2 + b
- point addition, doubling, and scalar multiplication via Montgomery ladder

It also contains educational comments on why binary fields were historically used
and where they appear (smart cards, hardware accelerators, certain NIST/SECG
binary curves such as sect163k1, sect233k1).

The representation: field elements are Python ints whose bits represent
polynomial coefficients (LSB = constant term). The irreducible polynomial
is an int with bit m set and other taps set according to the polynomial.

"""
from __future__ import annotations

import time
import secrets
from dataclasses import dataclass
from typing import Optional, Tuple

try:
    import psutil
except Exception:  # psutil optional for benchmarking
    psutil = None


def deg(x: int) -> int:
    return x.bit_length() - 1


def gf2_add(x: int, y: int) -> int:
    """Addition in GF(2^m) is XOR."""
    return x ^ y


def gf2_mul(x: int, y: int) -> int:
    """Carry-less multiplication of two polynomials represented as ints."""
    z = 0
    while y:
        if y & 1:
            z ^= x
        y >>= 1
        x <<= 1
    return z


def gf2_mod(x: int, irr: int, m: int) -> int:
    """Reduce polynomial x modulo the irreducible polynomial irr of degree m."""
    # irr is assumed to have degree m (bit m set)
    while deg(x) >= m:
        shift = deg(x) - m
        x ^= (irr << shift)
    return x


def gf2_mul_mod(x: int, y: int, irr: int, m: int) -> int:
    return gf2_mod(gf2_mul(x, y), irr, m)


def gf2_inv(x: int, irr: int) -> int:
    """Multiplicative inverse in GF(2^m) using extended Euclidean algorithm.

    Returns inverse of x modulo irr. irr must be an irreducible polynomial.
    """
    if x == 0:
        raise ZeroDivisionError("Inverse of zero")
    # Extended GCD over GF(2)[x]
    a, b = irr, x
    u, v = 0, 1
    while b != 0:
        da = deg(a)
        db = deg(b)
        if da < db:
            a, b = b, a
            u, v = v, u
            da, db = db, da
        shift = da - db
        a ^= b << shift
        u ^= v << shift
    # Now a is gcd, should be 1 for invertible
    if a != 1:
        raise ValueError("Element has no inverse (gcd != 1)")
    # u is inverse of original x modulo irr, reduce
    m = deg(irr)
    return gf2_mod(u, irr, m)


@dataclass
class BinaryCurve:
    m: int
    irr_poly: int  # irreducible polynomial (as int)
    a: int
    b: int
    Gx: int
    Gy: int
    n: int

    def field_reduce(self, x: int) -> int:
        return gf2_mod(x, self.irr_poly, self.m)

    def field_mul(self, x: int, y: int) -> int:
        return gf2_mul_mod(x, y, self.irr_poly, self.m)

    def field_add(self, x: int, y: int) -> int:
        return gf2_add(x, y)

    def field_inv(self, x: int) -> int:
        return gf2_inv(x, self.irr_poly)


class Point:
    __slots__ = ("x", "y", "curve")

    def __init__(self, x: Optional[int], y: Optional[int], curve: BinaryCurve):
        self.curve = curve
        if x is None and y is None:
            self.x = None
            self.y = None
            return
        if x is None or y is None:
            raise ValueError("Both coordinates None for infinity or both present")
        # reduce
        x = curve.field_reduce(x)
        y = curve.field_reduce(y)
        # verify equation: y^2 + x*y = x^3 + a*x^2 + b
        left = curve.field_add(curve.field_mul(y, y), curve.field_mul(x, y))
        right = curve.field_add(curve.field_add(curve.field_mul(curve.field_mul(x, x), x), curve.field_mul(curve.a, curve.field_mul(x, x))), curve.b)
        if left != right:
            raise ValueError("Point not on curve")
        self.x = x
        self.y = y

    def is_infinity(self) -> bool:
        return self.x is None and self.y is None

    def __repr__(self) -> str:
        if self.is_infinity():
            return "Point(inf)"
        return f"Point(x=0x{self.x:x}, y=0x{self.y:x})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return False
        if self.is_infinity() and other.is_infinity():
            return True
        if self.is_infinity() or other.is_infinity():
            return False
        return self.x == other.x and self.y == other.y and self.curve == other.curve


def point_add(P: Point, Q: Point) -> Point:
    curve = P.curve
    if P.is_infinity():
        return Q
    if Q.is_infinity():
        return P
    if P.x == Q.x:
        if P.y ^ Q.y == 0:
            # P == Q, handle doubling separate
            return point_double(P)
        # x1 == x2 and y1 != y2 -> infinity
        return Point(None, None, curve)

    # lambda = (y1 + y2) / (x1 + x2)
    num = curve.field_add(P.y, Q.y)
    den = curve.field_add(P.x, Q.x)
    lam = curve.field_mul(num, curve.field_inv(den))
    x3 = curve.field_add(curve.field_add(curve.field_add(curve.field_mul(lam, lam), lam), P.x), curve.field_add(Q.x, curve.a))
    y3 = curve.field_add(curve.field_mul(lam, curve.field_add(P.x, x3)), curve.field_add(x3, P.y))
    return Point(x3, y3, curve)


def point_double(P: Point) -> Point:
    curve = P.curve
    if P.is_infinity():
        return P
    if P.x == 0:
        return Point(None, None, curve)
    # lambda = x + (y / x)
    lam = curve.field_add(P.x, curve.field_mul(P.y, curve.field_inv(P.x)))
    x3 = curve.field_add(curve.field_add(curve.field_mul(lam, lam), lam), curve.a)
    y3 = curve.field_add(curve.field_mul(curve.field_mul(P.x, P.x), 1), curve.field_mul(curve.field_add(lam, 1), x3))
    # reduce
    x3 = curve.field_reduce(x3)
    y3 = curve.field_reduce(y3)
    return Point(x3, y3, curve)


def scalar_mul_montgomery(P: Point, k: int) -> Point:
    if P.is_infinity() or k == 0:
        return Point(None, None, P.curve)
    if k < 0:
        raise ValueError("Negative scalars not supported for simplicity")
    R0 = Point(None, None, P.curve)
    R1 = P
    for i in reversed(range(k.bit_length())):
        bit = (k >> i) & 1
        if bit == 0:
            R1 = point_add(R0, R1)
            R0 = point_double(R0)
        else:
            R0 = point_add(R0, R1)
            R1 = point_double(R1)
    return R0


def random_scalar(nbits: int) -> int:
    return secrets.randbits(nbits)


def benchmark(curve: BinaryCurve, P: Point, iterations: int = 100) -> Tuple[float, int]:
    proc = psutil.Process() if psutil is not None else None
    rss_before = proc.memory_info().rss if proc is not None else 0
    t0 = time.perf_counter()
    for _ in range(iterations):
        k = random_scalar(curve.m)
        _ = scalar_mul_montgomery(P, k)
    t1 = time.perf_counter()
    rss_after = proc.memory_info().rss if proc is not None else 0
    total = t1 - t0
    avg = total / iterations
    print(f"binary benchmark: iters={iterations} total={total:.6f}s avg={avg:.6f}s rss_delta={rss_after - rss_before}")
    return avg, rss_after - rss_before


### Small example and notes ###

# Historical notes:
# Binary fields GF(2^m) were popular historically for elliptic curve cryptography
# because they map well to hardware: addition is XOR, and carry-less multiplication
# can be implemented efficiently with shift/xor operations and dedicated
# instructions (e.g., CLMUL on x86). This made them attractive for smart cards
# and embedded devices and led to standardized binary curves in NIST/SECG such
# as sect163k1, sect233k1, etc. Today prime-field curves (e.g., curve25519,
# secp256k1, P-256) and Edwards forms are often preferred due to simpler
# implementations and constant-time libraries, but binary curves still appear
# in legacy systems and hardware-optimized implementations.


# Example small test curve (toy) over GF(2^8) for unit tests
def small_test_curve() -> Tuple[BinaryCurve, Point]:
    # irreducible poly x^8 + x^4 + x^3 + x + 1 (0x11D) is commonly used in AES
    m = 8
    irr = 0x11d
    a = 1
    b = 1
    # search for a small point G satisfying curve equation
    curve = BinaryCurve(m=m, irr_poly=irr, a=a, b=b, Gx=0, Gy=0, n=0)
    for x in range(1, 1 << m):
        # compute right side = x^3 + a*x^2 + b
        x2 = curve.field_mul(x, x)
        x3 = curve.field_mul(x2, x)
        rhs = curve.field_add(curve.field_add(x3, curve.field_mul(a, x2)), b)
        # find y such that y^2 + x*y = rhs
        for y in range(0, 1 << m):
            left = curve.field_add(curve.field_mul(y, y), curve.field_mul(x, y))
            if left == rhs:
                curve.Gx = x
                curve.Gy = y
                return curve, Point(x, y, curve)
    raise RuntimeError("No point found for small test curve")


if __name__ == "__main__":
    curve, G = small_test_curve()
    print("Small test curve found G:", G)
    # quick consistency: check doubling and addition
    R = point_add(G, G)
    D = point_double(G)
    print("P+P == 2P?", R == D)
    # benchmark
    benchmark(curve, G, iterations=200)
