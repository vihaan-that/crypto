#!/usr/bin/env python3
"""Comprehensive benchmark runner for all ECC and RSA implementations.

Executes microbenchmarks for:
- Pure-Python ECC (ecc_fp.py) - secp256r1
- Library ECC via cryptography (secp256r1) and coincurve (secp256k1)
- RSA operations (2048, 3072, 4096)

Writes CSV with columns:
  op, algorithm, params, iteration, elapsed_s, cpu_percent, rss_bytes, timestamp

Usage:
  python3 benchmark_runner.py --out bench_all.csv --iterations 100
"""
from __future__ import annotations

import argparse
import csv
import time
import psutil
from datetime import datetime, timezone
from typing import List, Callable

# import our implementations
import ecc_fp
from lib_ecc import (
    crypto_generate_secp256r1_key,
    crypto_sign,
    crypto_verify,
    crypto_compute_ecdh,
    crypto_serialize_public,
)
from lib_rsa import (
    generate_rsa_key,
    rsa_pss_sign,
    rsa_pss_verify,
    rsa_oaep_encrypt,
    rsa_oaep_decrypt,
)

try:
    import coincurve
    HAS_COINCURVE = True
except Exception:
    coincurve = None
    HAS_COINCURVE = False


def benchmark_op(op_name: str, algo: str, params: str, fn: Callable, iterations: int, rows: List):
    """Run fn `iterations` times and record timing, CPU%, RSS per iteration."""
    proc = psutil.Process()
    for i in range(iterations):
        cpu_before = proc.cpu_percent(interval=None)
        rss_before = proc.memory_info().rss
        t0 = time.perf_counter()
        try:
            fn()
        except Exception as e:
            print(f"Error in {op_name}/{algo}/{params} iter {i}: {e}")
            continue
        t1 = time.perf_counter()
        cpu_after = proc.cpu_percent(interval=None)
        rss_after = proc.memory_info().rss
        elapsed = t1 - t0
        cpu_pct = (cpu_after + cpu_before) / 2.0  # rough avg
        rss = rss_after
        ts = datetime.now(timezone.utc).isoformat()
        rows.append([op_name, algo, params, i + 1, elapsed, cpu_pct, rss, ts])


def bench_pure_python_ecc(iterations: int, rows: List):
    print(f"Benchmarking pure-Python ECC (secp256r1) - {iterations} iters")
    curve = ecc_fp.secp256r1_curve()
    G = curve.generator()
    msg = b"benchmark message"

    # scalar multiplication
    def scalar_mul():
        k = ecc_fp.random_scalar(curve.n)
        ecc_fp.scalar_mul_montgomery_ladder(G, k)

    benchmark_op("scalar_mul", "pure_python", "secp256r1", scalar_mul, iterations, rows)

    # we don't implement full ECDSA in ecc_fp, so skip sign/verify for pure-python
    # (or we can add a simple hash-and-sign using our scalar mul if desired)


def bench_lib_ecc(iterations: int, rows: List):
    print(f"Benchmarking library ECC (cryptography secp256r1) - {iterations} iters")
    msg = b"benchmark message"
    sk = crypto_generate_secp256r1_key()
    pk = sk.public_key()
    pk_bytes = crypto_serialize_public(pk)

    def sign_once():
        crypto_sign(sk, msg)

    def verify_once():
        sig = crypto_sign(sk, msg)
        crypto_verify(pk, sig, msg)

    def ecdh_once():
        peer = crypto_generate_secp256r1_key()
        crypto_compute_ecdh(sk, crypto_serialize_public(peer.public_key()))

    benchmark_op("sign", "cryptography", "secp256r1", sign_once, iterations, rows)
    benchmark_op("verify", "cryptography", "secp256r1", verify_once, iterations, rows)
    benchmark_op("ecdh", "cryptography", "secp256r1", ecdh_once, iterations, rows)

    # coincurve if available
    if HAS_COINCURVE:
        print(f"Benchmarking library ECC (coincurve secp256k1) - {iterations} iters")
        priv = coincurve.PrivateKey()
        pub_bytes = priv.public_key.format()

        def cc_sign():
            priv.sign(msg)

        def cc_verify():
            sig = priv.sign(msg)
            coincurve.PublicKey(pub_bytes).verify(sig, msg)

        def cc_ecdh():
            peer = coincurve.PrivateKey()
            priv.ecdh(peer.public_key.format())

        benchmark_op("sign", "coincurve", "secp256k1", cc_sign, iterations, rows)
        benchmark_op("verify", "coincurve", "secp256k1", cc_verify, iterations, rows)
        benchmark_op("ecdh", "coincurve", "secp256k1", cc_ecdh, iterations, rows)


def bench_rsa(iterations: int, rows: List):
    msg = b"benchmark message for rsa"
    for size in [2048, 3072, 4096]:
        print(f"Benchmarking RSA-{size} - {iterations // 2 if size > 2048 else iterations} iters")
        # reduce iterations for large keys
        iters = iterations // 2 if size > 2048 else iterations

        sk = generate_rsa_key(size)
        pk = sk.public_key()
        ct = rsa_oaep_encrypt(pk, msg)

        def sign_once():
            rsa_pss_sign(sk, msg)

        def verify_once():
            sig = rsa_pss_sign(sk, msg)
            rsa_pss_verify(pk, sig, msg)

        def encrypt_once():
            rsa_oaep_encrypt(pk, msg)

        def decrypt_once():
            rsa_oaep_decrypt(sk, ct)

        benchmark_op("sign", "rsa", str(size), sign_once, iters, rows)
        benchmark_op("verify", "rsa", str(size), verify_once, iters, rows)
        benchmark_op("encrypt", "rsa", str(size), encrypt_once, iters, rows)
        benchmark_op("decrypt", "rsa", str(size), decrypt_once, iters, rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="bench_all.csv")
    parser.add_argument("--iterations", type=int, default=100)
    args = parser.parse_args()

    rows = []
    bench_pure_python_ecc(args.iterations, rows)
    bench_lib_ecc(args.iterations, rows)
    bench_rsa(args.iterations, rows)

    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["op", "algorithm", "params", "iteration", "elapsed_s", "cpu_percent", "rss_bytes", "timestamp"])
        writer.writerows(rows)

    print(f"Wrote {len(rows)} measurements to {args.out}")


if __name__ == "__main__":
    main()
