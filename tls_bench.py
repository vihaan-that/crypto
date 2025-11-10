#!/usr/bin/env python3
"""TLS handshake benchmark client.

Repeats N full HTTP GET requests to each server URL with 'Connection: close' to force fresh TLS handshakes.
Reports average/median/stdev of wall time per request, total CPU seconds used (process), and throughput (reqs/sec).

Usage:
  python3 tls_bench.py --urls https://localhost:8443/,https://localhost:8444/ --iterations 200 --out results.csv

Notes:
  - Uses requests (verify=False) for local self-signed certs by default. To validate properly, point verify to your CA file.
  - For accurate TLS-handshake-only measurement, ensure server returns small responses and use Connection: close.
"""
from __future__ import annotations

import argparse
import time
import statistics
import csv
from typing import List

import requests
import psutil


def bench_url(url: str, iterations: int, out_rows: List[List]) -> dict:
    session = requests.Session()
    session.headers.update({"Connection": "close", "User-Agent": "tls-bench/1.0"})
    # disable keep-alive to force new TCP/TLS per request
    times: List[float] = []
    failures = 0
    proc = psutil.Process()
    cpu_before = sum(proc.cpu_times()[:2])
    rss_before = proc.memory_info().rss
    t0 = time.perf_counter()
    for i in range(iterations):
        start = time.perf_counter()
        try:
            r = session.get(url, verify=False, timeout=10)
            # read content to ensure full request
            _ = r.content
        except Exception as e:
            failures += 1
            elapsed = time.perf_counter() - start
            times.append(elapsed)
            out_rows.append([url, i + 1, elapsed, False, str(e)])
            continue
        elapsed = time.perf_counter() - start
        times.append(elapsed)
        out_rows.append([url, i + 1, elapsed, True, ""])
    t1 = time.perf_counter()
    cpu_after = sum(proc.cpu_times()[:2])
    rss_after = proc.memory_info().rss
    total = t1 - t0
    mean = statistics.mean(times) if times else float('nan')
    med = statistics.median(times) if times else float('nan')
    stdev = statistics.stdev(times) if len(times) > 1 else 0.0
    throughput = (len(times) - failures) / total if total > 0 else 0.0
    return {
        'url': url,
        'iterations': iterations,
        'success': len(times) - failures,
        'failures': failures,
        'total_time': total,
        'mean': mean,
        'median': med,
        'stdev': stdev,
        'cpu_seconds': cpu_after - cpu_before,
        'rss_delta': rss_after - rss_before,
        'throughput_reqs_per_sec': throughput,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--urls', default='https://localhost:8443/,https://localhost:8444/', help='Comma-separated URLs to benchmark')
    parser.add_argument('--iterations', type=int, default=200, help='Number of requests per URL')
    parser.add_argument('--out', default='tls_bench_results.csv', help='Per-request CSV output')
    parser.add_argument('--summary', default='tls_bench_summary.csv', help='Summary CSV output')
    args = parser.parse_args()

    urls = [u.strip() for u in args.urls.split(',') if u.strip()]
    per_rows = []
    summary_rows = []
    for url in urls:
        print(f"Benchmarking {url} iterations={args.iterations}")
        res = bench_url(url, args.iterations, per_rows)
        print(f"{url}: mean={res['mean']:.6f}s median={res['median']:.6f}s stdev={res['stdev']:.6f}s cpu_s={res['cpu_seconds']:.3f} throughput={res['throughput_reqs_per_sec']:.2f}req/s failures={res['failures']}")
        summary_rows.append([res['url'], res['iterations'], res['success'], res['failures'], res['total_time'], res['mean'], res['median'], res['stdev'], res['cpu_seconds'], res['rss_delta'], res['throughput_reqs_per_sec']])

    # write per-request CSV
    with open(args.out, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['url','iteration','elapsed_seconds','success','error'])
        writer.writerows(per_rows)

    # write summary
    with open(args.summary, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['url','iterations','success','failures','total_time','mean','median','stdev','cpu_seconds','rss_delta','throughput_req_per_sec'])
        writer.writerows(summary_rows)

    print(f"Wrote per-request CSV to {args.out} and summary to {args.summary}")


if __name__ == '__main__':
    main()
