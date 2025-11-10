# ECC Project - Quick Start Guide

## 🚀 5-Minute Quick Start

### 1. Setup (one-time)
```bash
# Clone/navigate to project
cd /home/vihaan/Documents/sem7/crypto

# Create virtual environment and install dependencies
make env
source .venv/bin/activate
```

### 2. Verify Installation
```bash
# Run unit tests
make run-tests

# Should see output like:
# tests/test_binary_ecc.py ...  [100%]
# tests/test_ecc_fp.py ...     [100%]
# ===== X passed in Y.XXs =====
```

### 3. Run Quick Benchmarks
```bash
# 5 iterations (~30 seconds)
make bench-quick

# Output: bench_test.csv with 56 measurements
```

### 4. Analyze Results
```bash
# Start Jupyter
jupyter notebook

# Open bench_analysis.ipynb
# Run all cells (Ctrl+A, Shift+Enter)
# See 4 plots:
#   1. Mean elapsed time per operation
#   2. Sign vs Verify comparison
#   3. RSA performance vs key size
#   4. Memory usage
```

---

## 📊 Full Benchmark Run

```bash
# 100 iterations (~10-15 minutes)
make bench

# Output: bench_all.csv with ~1500 measurements
```

---

## 🧪 Individual Component Testing

### Pure-Python ECC
```bash
python3 ecc_fp.py
# Runs benchmarks for secp256r1 scalar multiplication
# Expected output: ~70ms per operation
```

### Binary Field ECC
```bash
python3 binary_ecc.py
# Runs small curve demonstration
# Educational only (not used in practice)
```

### Library Benchmarks
```bash
python3 bench_libs.py
# Compares cryptography (P-256) vs RSA
# CSV output to stdout
```

### Bitcoin Demo
```bash
# Generate secp256k1 keypair and addresses
python3 btc_keys.py

# Example output:
# Private Key (WIF): KwDiBf89QgGbjEhKnhXJuH7LrciVrZi3qYjgd9M7rFU73sVHnoWn
# Public Key: 02c6047f9441ed7d6d3045406e95c07cd85c778e4b8cef3ca7abac09b95c709ee5
# P2PKH Address: 1BvBMSEYstWetqTFn5Au4m4GFg7xJaNVN2
# P2WPKH Address: bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4

# Sign a simple transaction
python3 btc_sign_tx.py
# Demonstrates ECDSA signing with DER encoding
```

### TLS Handshake Benchmarks
```bash
# Generate certificates
bash scripts/prepare_certs.sh

# Start servers (in separate terminal)
docker-compose up

# Run benchmarks (in another terminal)
python3 tls_bench.py --urls https://localhost:8443 https://localhost:8444 --iterations 20

# Measures:
#   - TLS handshake time (time_connect, time_appconnect)
#   - CPU usage
#   - Memory (RSS)
```

---

## 📁 Key Files Reference

| File | Purpose |
|------|---------|
| `benchmark_runner.py` | Unified benchmark harness (all implementations) |
| `bench_analysis.ipynb` | Jupyter notebook with plots and analysis |
| `ecc_fp.py` | Pure-Python ECC over prime fields |
| `binary_ecc.py` | ECC over binary fields GF(2^m) |
| `lib_ecc.py` | Library wrappers (cryptography, coincurve) |
| `lib_rsa.py` | RSA utilities (OAEP, PSS) |
| `btc_keys.py` | Bitcoin secp256k1 keypair + address derivation |
| `btc_sign_tx.py` | Bitcoin transaction signing demo |
| `app.py` | Flask HTTPS server for TLS benchmarks |
| `tls_bench.py` | TLS handshake benchmark client |
| `PROJECT_COMPLETE.md` | Full project summary and deliverables |

---

## 🔧 Troubleshooting

### "coincurve not found" warning
- Optional dependency for secp256k1 (Bitcoin curve)
- Install: `pip install coincurve`
- If build fails, install libsecp256k1 from source

### Jupyter notebook cells fail with FileNotFoundError
- Update CSV filename in cell 4: `df = pd.read_csv('bench_test.csv')`
- Ensure you ran benchmarks first: `make bench-quick`

### Pure-Python ECC is very slow
- Expected! ~1000× slower than library implementations
- Educational only, not for production use

### RSA-4096 benchmarks hang
- Normal - RSA-4096 operations take 10-15ms each
- For quick testing, use `--iterations 5` instead of 100

### Docker build fails
- Ensure Docker daemon is running: `sudo systemctl start docker`
- Build with verbose output: `docker build --progress=plain -t ecc-env:latest .`

---

## 📈 Expected Benchmark Results

Based on sample run (5 iterations, modern CPU):

| Operation | Algorithm | Mean Time | Relative Speed |
|-----------|-----------|-----------|----------------|
| Scalar Mul | Pure-Python | 72 ms | 1× (baseline) |
| Sign | ECC P-256 | 120 µs | **600× faster** |
| Verify | ECC P-256 | 147 µs | 490× faster |
| ECDH | ECC P-256 | 305 µs | 236× faster |
| Sign | RSA-2048 | 757 µs | 95× faster |
| Sign | RSA-3072 | 2.2 ms | 33× faster |
| Sign | RSA-4096 | 11.6 ms | 6× faster |

**Key Takeaways:**
- ECC is 5-10× faster than RSA for equivalent security
- Pure-Python is educational only (1000× slower than optimized C)
- RSA-4096 is 15× slower than RSA-2048 (cubic complexity)

---

## 🎓 Learning Objectives Achieved

- ✅ Understand ECC mathematical foundations (point addition, scalar multiplication)
- ✅ Implement ECC from scratch (educational)
- ✅ Use production crypto libraries correctly (cryptography, coincurve)
- ✅ Benchmark systematically (timing, CPU, memory)
- ✅ Analyze performance trade-offs (ECC vs RSA, key sizes)
- ✅ Apply to real-world scenarios (TLS, Bitcoin)
- ✅ Document and present findings (Jupyter, visualizations)

---

## 🔜 Next Steps After Quick Start

1. **Run full benchmarks**: `make bench` (100 iterations, ~15 min)
2. **Generate final plots**: Open `bench_analysis.ipynb`, run all cells, export plots
3. **Write project report**: See `PROJECT_COMPLETE.md` for suggested outline
4. **Create slide deck**: 12-18 slides with live demo
5. **Optional**: Power measurements, side-channel analysis, post-quantum comparison

---

## 📞 Additional Resources

- **Full Documentation**: [PROJECT_COMPLETE.md](./PROJECT_COMPLETE.md)
- **Bitcoin Demo Guide**: [README_BTC.md](./README_BTC.md)
- **Setup Instructions**: [README.md](./README.md)
- **Standards**: NIST FIPS 186-4, SEC 2, BIP-32/173
- **Books**: "Guide to Elliptic Curve Cryptography" (Hankerson et al.)

---

*Quick start guide - updated 2025-11-09*
