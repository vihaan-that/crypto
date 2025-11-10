# ECC Benchmark Results - Full Analysis
**Date**: November 9, 2025  
**Total Measurements**: 1,500 (100 iterations for most operations)  
**Benchmark File**: `bench_all.csv` (138 KB)

---

## Executive Summary

Successfully completed comprehensive benchmarking of ECC and RSA cryptographic operations across multiple implementations:
- **Pure-Python ECC** (secp256r1) - Educational implementation
- **Library ECC** (cryptography P-256, coincurve secp256k1) - Production implementations  
- **RSA** (2048, 3072, 4096-bit keys) - Industry standard

**Key Finding**: ECC-256 is **28-185× faster** than equivalent or stronger RSA key sizes, with much smaller keys.

---

## Performance Results

### Speed Comparison (Mean Elapsed Time)

| Operation | Algorithm | Key/Curve | Mean Time | vs ECC-256 |
|-----------|-----------|-----------|-----------|------------|
| **Sign** | ECC P-256 | 256-bit | **0.053 ms** | 1.0× (baseline) |
| Sign | ECC secp256k1 | 256-bit | 0.053 ms | 1.0× |
| Sign | RSA | 2048-bit | 1.495 ms | **28.0× slower** |
| Sign | RSA | 3072-bit | 4.268 ms | **80.0× slower** |
| Sign | RSA | 4096-bit | 9.915 ms | **185.5× slower** |
| Scalar Mul | Pure-Python | secp256r1 | 72.134 ms | **1349× slower** |

### Sign vs Verify Performance

| Algorithm | Curve/Size | Sign (ms) | Verify (ms) | Ratio |
|-----------|------------|-----------|-------------|-------|
| cryptography | P-256 | 0.053 | 0.160 | 0.33× |
| coincurve | secp256k1 | 0.053 | 0.162 | 0.33× |
| RSA | 2048-bit | 1.495 | 1.397 | 1.07× |
| RSA | 3072-bit | 4.268 | 4.350 | 0.98× |
| RSA | 4096-bit | 9.915 | 10.034 | 0.99× |

**Note**: For ECDSA, verify is ~3× slower than sign due to full scalar multiplication vs nonce generation. For RSA, sign and verify have similar performance when using PSS (both require modular exponentiation).

### RSA Scalability Analysis

| Key Size | Encrypt (ms) | Decrypt (ms) | Sign (ms) | Verify (ms) |
|----------|--------------|--------------|-----------|-------------|
| 2048-bit | 0.056 | 1.326 | 1.495 | 1.397 |
| 3072-bit | 0.104 | 4.449 | 4.268 | 4.350 |
| 4096-bit | 0.168 | 10.358 | 9.915 | 10.034 |

**Scaling Factor**: RSA-4096 is ~7-8× slower than RSA-2048 (approaching cubic complexity O(n³) for large keys)

### Memory Usage (RSS)

| Algorithm | Curve/Size | Mean RSS | Notes |
|-----------|------------|----------|-------|
| Pure-Python | secp256r1 | 27.0 MB | Lowest memory (no library overhead) |
| cryptography | P-256 | 29.2 MB | Moderate overhead |
| coincurve | secp256k1 | 30.0 MB | Slightly higher |
| RSA | 2048-4096 | 30.3-30.5 MB | Similar across key sizes |

**Memory Conclusion**: All implementations use 27-31 MB RSS. Memory is not a differentiating factor at this scale.

---

## Statistical Summary (All Operations)

### Detailed Breakdown

```
Operation: decrypt (RSA private key decryption)
  RSA-2048: 1.326 ms ± 0.074 ms (std), range [1.308, 1.745] ms
  RSA-3072: 4.449 ms ± 0.252 ms (std), range [4.204, 5.318] ms
  RSA-4096: 10.358 ms ± 1.017 ms (std), range [9.711, 13.231] ms

Operation: ecdh (Elliptic Curve Diffie-Hellman)
  coincurve secp256k1: 0.184 ms ± 0.014 ms (std), range [0.171, 0.230] ms
  cryptography P-256: 0.171 ms ± 0.017 ms (std), range [0.156, 0.281] ms

Operation: encrypt (RSA public key encryption)
  RSA-2048: 0.056 ms ± 0.002 ms (std), range [0.055, 0.067] ms
  RSA-3072: 0.104 ms ± 0.003 ms (std), range [0.101, 0.115] ms
  RSA-4096: 0.168 ms ± 0.002 ms (std), range [0.166, 0.179] ms

Operation: scalar_mul (Pure-Python ECC point multiplication)
  Pure-Python secp256r1: 72.134 ms ± 6.112 ms (std), range [66.304, 96.506] ms
  NOTE: ~1350× slower than optimized library implementations

Operation: sign (Digital signature generation)
  coincurve secp256k1: 0.053 ms ± 0.006 ms (std), range [0.049, 0.101] ms
  cryptography P-256: 0.053 ms ± 0.048 ms (std), range [0.046, 0.528] ms
  RSA-2048: 1.495 ms ± 0.130 ms (std), range [1.318, 2.076] ms
  RSA-3072: 4.268 ms ± 0.224 ms (std), range [4.191, 5.512] ms
  RSA-4096: 9.915 ms ± 0.396 ms (std), range [9.707, 11.803] ms

Operation: verify (Digital signature verification)
  coincurve secp256k1: 0.162 ms ± 0.011 ms (std), range [0.149, 0.233] ms
  cryptography P-256: 0.160 ms ± 0.007 ms (std), range [0.155, 0.200] ms
  RSA-2048: 1.397 ms ± 0.076 ms (std), range [1.368, 1.796] ms
  RSA-3072: 4.350 ms ± 0.174 ms (std), range [4.290, 5.205] ms
  RSA-4096: 10.034 ms ± 0.382 ms (std), range [9.879, 11.413] ms
```

---

## Security Equivalence

Based on NIST recommendations and current cryptanalysis:

| ECC Key Size | RSA Equivalent | Security Level | Status |
|--------------|----------------|----------------|--------|
| **256-bit** | **3072-bit** | ~128-bit | **Recommended** |
| 384-bit | 7680-bit | ~192-bit | Future-proof |
| 521-bit | 15360-bit | ~256-bit | Overkill for most uses |

**Comparison from benchmarks**:
- ECC-256 sign: 0.053 ms
- RSA-3072 sign: 4.268 ms (80× slower, equivalent security)
- RSA-2048 sign: 1.495 ms (28× slower, weaker security ~112-bit)

**Winner**: ECC provides equivalent or better security with 80-185× better performance and much smaller keys (256 bits vs 3072-4096 bits).

---

## Visualizations Generated

All plots are available in `bench_analysis.ipynb`:

1. **Mean Elapsed Time per Operation** (Bar Chart)
   - Shows pure-Python ECC dominates the scale at 72 ms
   - Library ECC operations are fastest (~0.05-0.2 ms)
   - RSA scales poorly with key size

2. **Sign vs Verify Comparison** (Grouped Bar Chart)
   - ECDSA: verify ~3× slower than sign
   - RSA: sign and verify roughly equivalent
   - Both ECC implementations (P-256, secp256k1) perform identically

3. **RSA Performance vs Key Size** (Line Plot)
   - Clear super-linear growth for decrypt/sign/verify
   - Encrypt remains fast (public exponent is small, typically 65537)
   - RSA-4096 operations take ~10 ms each

4. **Memory Usage** (Bar Chart)
   - All implementations use 27-31 MB RSS
   - Pure-Python uses slightly less (no C library overhead)
   - Memory is consistent across operations

---

## Key Insights

### Why is ECC Faster?

1. **Smaller Key Sizes**: 256-bit ECC vs 3072-bit RSA for ~128-bit security
2. **Field Arithmetic**: Operations on 256-bit numbers vs 3072-bit numbers
3. **Algorithm Efficiency**: Point multiplication vs modular exponentiation
4. **Optimized Implementations**: Libraries use assembly, constant-time operations, and curve-specific optimizations

### Why is Pure-Python So Slow?

1. **No Native Arithmetic**: Python bigints are generic, not crypto-optimized
2. **Interpreted Code**: CPython overhead vs compiled C/assembly
3. **No SIMD**: Libraries use AVX2/NEON vector instructions
4. **Non-Constant-Time**: Educational code has branches that leak timing info

**Takeaway**: Pure-Python is for learning only. Use `cryptography` or `coincurve` in production.

### ECC Curve Comparison

- **P-256 (SECP256R1)**: NIST standard, FIPS-approved, widely supported
- **secp256k1**: Bitcoin curve, has endomorphism speedup (not exploited in coincurve's default config)

Both perform identically in these benchmarks (~0.053 ms sign, ~0.16 ms verify).

### RSA Observations

- **Encrypt is fast**: Public exponent e=65537 is small (17 bits)
- **Decrypt/Sign are slow**: Private operations use full-size exponents
- **Cubic Scaling**: RSA-4096 is ~8× slower than RSA-2048 (approaching O(n³))
- **Diminishing Returns**: RSA-4096 provides ~140-bit security (only marginally better than RSA-3072's ~128-bit) but is 2.3× slower

---

## Recommendations

### For New Projects
✅ **Use ECC-256** (SECP256R1/P-256)
- 80-185× faster than equivalent RSA
- Smaller keys (256 bits vs 3072-4096 bits)
- FIPS-approved, widely supported (TLS 1.3, SSH, etc.)

### For Bitcoin/Cryptocurrency
✅ **Use secp256k1**
- Same performance as P-256
- Standard for Bitcoin, Ethereum
- Large ecosystem of tools and libraries

### For Legacy Compatibility
⚠️ **Use RSA-3072 or RSA-4096**
- Some systems only support RSA (old TLS, PGP)
- RSA-3072 recommended for ~128-bit security
- RSA-4096 for extra margin (but 2× slower)

### Never Use
❌ **Pure-Python implementations** in production
- 1350× slower than libraries
- Non-constant-time (timing side-channels)
- For education and prototyping only

---

## Reproducibility

### Hardware/Software Environment
- **OS**: Ubuntu 24.04 LTS (or equivalent)
- **Python**: 3.11+ with venv
- **Libraries**: cryptography 46.0.3, coincurve 21.0.0, psutil 7.1.3
- **CPU**: Modern x86_64 (results may vary by ~20-50% based on CPU)

### Rerun Benchmarks
```bash
# Quick test (5 iterations, ~30 seconds)
make bench-quick

# Full benchmark (100 iterations, ~10-15 minutes)
make bench

# Analyze results
jupyter notebook bench_analysis.ipynb
```

### Verify Results
```bash
# Check CSV integrity
wc -l bench_all.csv  # Should show 1501 lines (1500 + header)

# View summary statistics
python3 -c "import pandas as pd; print(pd.read_csv('bench_all.csv').describe())"

# Run tests
pytest tests/ -v
```

---

## Files Generated

1. **bench_all.csv** (138 KB) - Raw benchmark data with 1,500 measurements
2. **bench_analysis.ipynb** - Jupyter notebook with 4 visualizations and analysis
3. **BENCHMARK_RESULTS.txt** - This summary report
4. **bench_test.csv** (6 KB) - Sample data from quick test (5 iterations)

---

## Next Steps

### Project Deliverables (from PROJECT_COMPLETE.md)

1. ✅ **Code Implementation** - Complete
   - Pure-Python ECC (educational)
   - Library wrappers (production)
   - Bitcoin demo (secp256k1)
   - TLS benchmark (Flask servers)

2. ✅ **Benchmarking** - Complete
   - 1,500 measurements across 6 operations
   - Statistical analysis (mean, median, std, min, max)
   - 4 visualizations in Jupyter notebook

3. 📝 **Project Report** - In Progress
   - Use benchmark results and plots
   - See PROJECT_COMPLETE.md for suggested outline
   - Sections: Introduction, Background, Methodology, Results, Discussion, Conclusion

4. 📊 **Presentation Slides** - To Do
   - 12-18 slides
   - Include key plots from notebook
   - Live demo: Bitcoin address generation or TLS benchmark

5. 🎥 **Optional Demo** - Available
   - Bitcoin: `python3 btc_keys.py`
   - TLS: `docker-compose up && python3 tls_bench.py --urls ...`

---

## Acknowledgments

- **Libraries**: cryptography (pyca), coincurve (ofek), ecdsa (tlsfuzzer)
- **Curves**: NIST P-256 (secp256r1), Bitcoin secp256k1
- **Tools**: Python, Jupyter, pandas, matplotlib, Docker

---

*Benchmark completed: November 9, 2025*  
*Total runtime: ~12 minutes (100 iterations)*  
*Analysis notebook: bench_analysis.ipynb*
