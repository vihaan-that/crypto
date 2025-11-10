"""Pure-Python short Weierstrass elliptic curve over prime field (Fp).

Provides:
- FieldElement: modular arithmetic helper
- Curve: curve parameters container
- Point: affine point on curve (with point-at-infinity)
- scalar multiplication algorithms: double-and-add and Montgomery ladder
- simple microbenchmark when run as __main__

No external crypto libraries are required to use these primitives (only standard library and psutil for optional benchmarking).
"""
from __future__ import annotations

import time
import secrets
from dataclasses import dataclass
from typing import Optional, Tuple

try:
    import psutil
except Exception:  # pragma: no cover - psutil optional
    psutil = None


class FieldElement:
    def __init__(self, num: int, prime: int):
        if prime <= 0:
            raise ValueError("Prime must be positive")
        self.p = prime
        self.num = num % prime

    def __repr__(self) -> str:
        return f"FieldElement_{self.p}({self.num})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, FieldElement):
            return self.num == other.num and self.p == other.p
        return False

    def __add__(self, other: FieldElement) -> FieldElement:
        assert self.p == other.p
        return FieldElement(self.num + other.num, self.p)

    def __sub__(self, other: FieldElement) -> FieldElement:
        assert self.p == other.p
        return FieldElement(self.num - other.num, self.p)

    def __neg__(self) -> FieldElement:
        return FieldElement(-self.num, self.p)

    def __mul__(self, other: FieldElement) -> FieldElement:
        assert self.p == other.p
        return FieldElement(self.num * other.num, self.p)

    def __pow__(self, exponent: int) -> FieldElement:
        e = exponent % (self.p - 1)
        return FieldElement(pow(self.num, e, self.p), self.p)

    def inv(self) -> FieldElement:
        # Fermat's little theorem (p prime)
        return FieldElement(pow(self.num, self.p - 2, self.p), self.p)

    def __truediv__(self, other: FieldElement) -> FieldElement:
        assert self.p == other.p
        return self * other.inv()


@dataclass
class Curve:
    p: int
    a: int
    b: int
    Gx: int
    Gy: int
    n: int

    def generator(self) -> "Point":
        return Point(FieldElement(self.Gx, self.p), FieldElement(self.Gy, self.p), self)


class Point:
    __slots__ = ("x", "y", "curve")

    def __init__(self, x: Optional[FieldElement], y: Optional[FieldElement], curve: Curve):
        self.curve = curve
        if x is None and y is None:
            # point at infinity
            self.x = None
            self.y = None
            return
        if x is None or y is None:
            raise ValueError("Both coordinates must be None for infinity or not None for an affine point")
        if x.p != curve.p or y.p != curve.p:
            raise ValueError("Field mismatch between point and curve prime")
        # verify curve equation: y^2 = x^3 + a*x + b
        if (y ** 2) != (x ** 3 + FieldElement(curve.a, curve.p) * x + FieldElement(curve.b, curve.p)):
            raise ValueError("Point is not on the curve")
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        if self.is_infinity():
            return "Point(infinity)"
        return f"Point({self.x.num},{self.y.num})_Curve(p={self.curve.p})"

    def is_infinity(self) -> bool:
        return self.x is None and self.y is None

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Point):
            return False
        if self.is_infinity() and other.is_infinity():
            return True
        if self.is_infinity() or other.is_infinity():
            return False
        return self.x == other.x and self.y == other.y and self.curve == other.curve

    def __neg__(self) -> "Point":
        if self.is_infinity():
            return self
        return Point(self.x, FieldElement(-self.y.num, self.curve.p), self.curve)

    def __add__(self, other: "Point") -> "Point":
        if self.curve != other.curve:
            raise ValueError("Points are not on same curve")
        # handle infinities
        if self.is_infinity():
            return other
        if other.is_infinity():
            return self

        p = self.curve.p
        if self.x == other.x and self.y.num != other.y.num:
            # P + (-P) = O
            return Point(None, None, self.curve)

        if self == other:
            # point doubling
            if self.y.num == 0:
                return Point(None, None, self.curve)
            s = (FieldElement(3, p) * (self.x ** 2) + FieldElement(self.curve.a, p)) / (FieldElement(2, p) * self.y)
        else:
            # point addition
            if self.x == other.x:
                return Point(None, None, self.curve)
            s = (other.y - self.y) / (other.x - self.x)

        x_r = s ** 2 - self.x - other.x
        y_r = s * (self.x - x_r) - self.y
        return Point(x_r, y_r, self.curve)

    def __rmul__(self, coefficient: int) -> "Point":
        return scalar_mul_double_and_add(self, coefficient)


def scalar_mul_double_and_add(point: Point, k: int) -> Point:
    """Simple double-and-add left-to-right (binary) method."""
    if k % point.curve.n == 0 or point.is_infinity():
        return Point(None, None, point.curve)
    if k < 0:
        # k * P = -k * (-P)
        return scalar_mul_double_and_add(-point, -k)

    result = Point(None, None, point.curve)
    addend = point
    kk = k
    while kk:
        if kk & 1:
            result = result + addend
        addend = addend + addend
        kk >>= 1
    return result


def scalar_mul_montgomery_ladder(point: Point, k: int) -> Point:
    """Montgomery ladder for (more) constant-time scalar multiplication.

    Returns k*point.
    """
    if point.is_infinity() or k % point.curve.n == 0:
        return Point(None, None, point.curve)
    if k < 0:
        return scalar_mul_montgomery_ladder(-point, -k)

    R0 = Point(None, None, point.curve)
    R1 = point
    bits = k.bit_length()
    for i in reversed(range(bits)):
        bit = (k >> i) & 1
        if bit == 0:
            R1 = R0 + R1
            R0 = R0 + R0
        else:
            R0 = R0 + R1
            R1 = R1 + R1
    return R0


# Utility: generate a random scalar in [1, n-1]
def random_scalar(n: int) -> int:
    return secrets.randbelow(n - 1) + 1


def benchmark_scalar_mul(curve: Curve, iterations: int = 1000, method: str = "montgomery") -> Tuple[float, int]:
    """Run scalar multiplication of random scalars on curve's generator.

    Returns (avg_time_seconds_per_op, rss_bytes)
    """
    G = curve.generator()
    method_fn = scalar_mul_montgomery_ladder if method == "montgomery" else scalar_mul_double_and_add
    # warmup
    for _ in range(5):
        k = random_scalar(curve.n)
        _ = method_fn(G, k)

    proc = psutil.Process() if psutil is not None else None
    rss_before = proc.memory_info().rss if proc is not None else 0
    t0 = time.perf_counter()
    for _ in range(iterations):
        k = random_scalar(curve.n)
        _ = method_fn(G, k)
    t1 = time.perf_counter()
    rss_after = proc.memory_info().rss if proc is not None else 0

    total = t1 - t0
    avg = total / iterations if iterations else float('inf')
    rss = rss_after - rss_before
    print(f"benchmark: method={method} iterations={iterations} total={total:.6f}s avg={avg:.6f}s rss_delta={rss}")
    return avg, rss


### secp256r1 parameters helper ###
def secp256r1_curve() -> Curve:
    # parameters from SEC 2 / NIST P-256 (aka prime256v1)
    p = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
    a = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFC
    b = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
    Gx = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
    Gy = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
    n = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
    return Curve(p, a, b, Gx, Gy, n)


if __name__ == "__main__":
    # quick smoke test + benchmark
    curve = secp256r1_curve()
    G = curve.generator()
    print("Generator:", G)
    # check group order: n*G == infinity
    P = scalar_mul_montgomery_ladder(G, curve.n)
    print("n*G is infinity?", P.is_infinity())
    # run microbenchmark (1000 scalar mult)
    benchmark_scalar_mul(curve, iterations=1000, method="montgomery")
