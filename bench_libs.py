"""Benchmark ECC and RSA operations across libraries.

Produces CSV with columns:
 library,algorithm,operation,params,iterations,mean,median,stdev,rss_delta_bytes

Example usage:
    python3 bench_libs.py --out results.csv --iterations 100

Note: ensure requirements.txt deps are installed. The script will skip optional libraries if unavailable.
"""
from __future__ import annotations

import csv
import argparse
import time
import statistics
from typing import List

import psutil

from lib_ecc import (
    crypto_generate_secp256r1_key,
    crypto_serialize_public,
    crypto_sign,
    crypto_verify,
    crypto_compute_ecdh,
)
from lib_rsa import generate_rsa_key, rsa_oaep_encrypt, rsa_oaep_decrypt, rsa_pss_sign, rsa_pss_verify

try:
    import coincurve
    from lib_ecc import coincurve_generate_key, coincurve_sign, coincurve_verify, coincurve_ecdh
    HAS_COINCURVE = True
except Exception:
    coincurve = None
    HAS_COINCURVE = False


def time_iterations(func, iterations: int) -> (float, float, float, int):
    proc = psutil.Process()
    rss_before = proc.memory_info().rss
    times: List[float] = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        func()
        t1 = time.perf_counter()
        times.append(t1 - t0)
    rss_after = proc.memory_info().rss
    mean = statistics.mean(times)
    med = statistics.median(times)
    stdev = statistics.stdev(times) if len(times) > 1 else 0.0
    return mean, med, stdev, rss_after - rss_before


def bench_ecc(iterations: int, writer):
    # cryptography ECDSA sign/verify and ECDH
    msg = b"benchmark message"
    print("Preparing cryptography keys...")
    sk = crypto_generate_secp256r1_key()
    pk = sk.public_key()
    pk_bytes = crypto_serialize_public(pk)

    def crypto_sign_once():
        crypto_sign(sk, msg)

    def crypto_verify_once():
        sig = crypto_sign(sk, msg)
        crypto_verify(pk, sig, msg)

    def crypto_ecdh_once():
        # generate ephemeral peer key each iteration to include scalar mult cost
        peer = crypto_generate_secp256r1_key()
        crypto_compute_ecdh(sk, crypto_serialize_public(peer.public_key()))

    for op_name, fn in [("sign", crypto_sign_once), ("verify", crypto_verify_once), ("ecdh", crypto_ecdh_once)]:
        mean, med, stdev, rss = time_iterations(fn, iterations)
        writer.writerow(["cryptography", "secp256r1", op_name, "", iterations, mean, med, stdev, rss])

    # coincurve (if available)
    if HAS_COINCURVE:
        print("Preparing coincurve keys...")
        priv = coincurve.PrivateKey()
        pub_bytes = priv.public_key.format()

        def cc_sign_once():
            priv.sign(msg)

        def cc_verify_once():
            sig = priv.sign(msg)
            coincurve.PublicKey(pub_bytes).verify(sig, msg)

        def cc_ecdh_once():
            peer = coincurve.PrivateKey()
            priv.ecdh(peer.public_key.format())

        for op_name, fn in [("sign", cc_sign_once), ("verify", cc_verify_once), ("ecdh", cc_ecdh_once)]:
            mean, med, stdev, rss = time_iterations(fn, iterations)
            writer.writerow(["coincurve", "secp256k1", op_name, "", iterations, mean, med, stdev, rss])


def bench_rsa(iterations: int, writer):
    msg = b"benchmark message for rsa"
    for size in (2048, 3072, 4096):
        print(f"Generating RSA {size} key (may be slow)")
        # key generation bench (single op repeated) - but generating many keys is expensive
        def gen_once():
            generate_rsa_key(size)

        # fewer iterations for generation if large
        gen_iters = iterations if size == 2048 else max(10, iterations // 10)
        mean, med, stdev, rss = time_iterations(gen_once, gen_iters)
        writer.writerow(["cryptography", "rsa", "keygen", f"{size}", gen_iters, mean, med, stdev, rss])

        sk = generate_rsa_key(size)
        pk = sk.public_key()
        ct = rsa_oaep_encrypt(pk, msg)

        def decrypt_once():
            rsa_oaep_decrypt(sk, ct)

        mean, med, stdev, rss = time_iterations(decrypt_once, iterations)
        writer.writerow(["cryptography", "rsa", "oaep_decrypt", f"{size}", iterations, mean, med, stdev, rss])

        def encrypt_once():
            rsa_oaep_encrypt(pk, msg)

        mean, med, stdev, rss = time_iterations(encrypt_once, iterations)
        writer.writerow(["cryptography", "rsa", "oaep_encrypt", f"{size}", iterations, mean, med, stdev, rss])

        def sign_once():
            rsa_pss_sign(sk, msg)

        mean, med, stdev, rss = time_iterations(sign_once, iterations)
        writer.writerow(["cryptography", "rsa", "pss_sign", f"{size}", iterations, mean, med, stdev, rss])

        def verify_once():
            sig = rsa_pss_sign(sk, msg)
            rsa_pss_verify(pk, sig, msg)

        mean, med, stdev, rss = time_iterations(verify_once, iterations)
        writer.writerow(["cryptography", "rsa", "pss_verify", f"{size}", iterations, mean, med, stdev, rss])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="bench_results.csv")
    parser.add_argument("--iterations", type=int, default=1000)
    args = parser.parse_args()

    with open(args.out, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["library", "algorithm", "operation", "params", "iterations", "mean", "median", "stdev", "rss_delta_bytes"])
        bench_ecc(args.iterations, writer)
        bench_rsa(args.iterations, writer)

    print("Benchmarks completed, results in", args.out)


if __name__ == "__main__":
    main()
