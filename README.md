# ECC Efficiency & Security Study

**Comprehensive undergraduate project on Elliptic Curve Cryptography performance, security, and practical applications.**

📘 **[See PROJECT_COMPLETE.md for full project summary, benchmark results, and next steps](./PROJECT_COMPLETE.md)**

---

## Quick Start

### 1. Setup Environment (Ubuntu 24.04 / macOS)

```bash
# Ubuntu 24.04 setup
sudo apt update
sudo apt install -y build-essential gcc clang autoconf automake libtool pkg-config git curl ca-certificates \
    python3.11 python3.11-venv python3.11-dev python3-pip libssl-dev libsodium-dev libffi-dev libgmp-dev zlib1g-dev \
    valgrind wget unzip linux-tools-common

# Create virtual environment and install dependencies
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Run Tests

```bash
# Run all unit tests
python3 -m pytest tests/ -v

# Run with benchmarks (slower)
RUN_BENCH=1 python3 -m pytest tests/ -v
```

### 3. Run Comprehensive Benchmarks ⭐

```bash
# Full benchmark suite (100 iterations, ~10-15 minutes)
python3 benchmark_runner.py --out bench_all.csv --iterations 100

# Quick test (5 iterations, ~30 seconds)
python3 benchmark_runner.py --out bench_test.csv --iterations 5
```

### 4. Analyze Results ⭐

```bash
# Start Jupyter notebook
jupyter notebook

# Open bench_analysis.ipynb and run all cells
# (Update CSV filename in cell 4 to match your benchmark output)
```

---

## Project Components

### Core Implementations
- **ecc_fp.py** - Pure-Python ECC over prime fields (secp256r1)
- **binary_ecc.py** - ECC over binary fields GF(2^m)
- **lib_ecc.py** - Production ECC wrappers (cryptography, coincurve)
- **lib_rsa.py** - RSA utilities (2048/3072/4096-bit keys)

### Benchmarking Suite
- **benchmark_runner.py** - Unified benchmark harness (CPU, memory, timing)
- **bench_analysis.ipynb** - Jupyter notebook with plots and analysis
- **scripts/** - Shell scripts for TLS, keygen, sign/verify benchmarks

### Demos
- **Bitcoin** - btc_keys.py (secp256k1 keypair + address derivation), btc_sign_tx.py
- **TLS** - app.py (Flask HTTPS server), tls_bench.py (handshake measurements)

---

## Makefile Targets

```bash
make env          # Create .venv and install requirements.txt
make run-tests    # Run pytest with coverage
make bench        # Run benchmark_runner.py
make docker-build # Build Docker image
make docker-run   # Run shell in Docker container
make clean        # Remove .venv, __pycache__, etc.
```

---

## Docker Setup

```bash
# Build the Docker image (Ubuntu 24.04 + Python 3.11)
docker build -t ecc-env:latest .

# Run interactive shell with workspace mounted
docker run --rm -it -v $(pwd):/workspace ecc-env:latest
```

---

## Optional macOS Setup

```bash
# Install Homebrew packages
brew update
brew install python@3.11 openssl libsodium autoconf automake libtool pkg-config git

# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Notes and Troubleshooting

### Library Installation
- If `coincurve` fails to build, ensure `libssl-dev`, `build-essential`, `pkg-config`, and `libffi-dev` are installed
- You may need to install `libsecp256k1` from source for some systems
- On macOS, ensure OpenSSL is linked correctly: `export LDFLAGS="-L$(brew --prefix openssl)/lib"`

### CPU Performance Benchmarks
For reproducible CPU measurements, set CPU governor to `performance`:

```bash
sudo cpupower frequency-set -g performance
```

### Benchmarking Tools
- **hyperfine** - CLI benchmarking (installed in Dockerfile)
- **perf** - Linux profiling (`perf stat python3 script.py`)
- **valgrind** - Memory profiling (`valgrind --tool=massif python3 script.py`)
- **psutil** - CPU/memory monitoring in Python (used by benchmark_runner.py)

---

## Quick Reference: ECC vs RSA Performance

Based on benchmark results (5 iterations):

| Operation | Algorithm | Mean Time | Notes |
|-----------|-----------|-----------|-------|
| Sign | ECC P-256 | ~120 µs | Fast, small keys |
| Verify | ECC P-256 | ~147 µs | Slightly slower than sign |
| Sign | RSA-2048 | ~757 µs | 6× slower than ECC |
| Sign | RSA-4096 | ~11.6 ms | 97× slower than ECC |
| Scalar Mul | Pure-Python | ~72 ms | Educational only (1000× slower) |

**Security equivalence**: ECC-256 ≈ RSA-3072 ≈ 128-bit security

---

## 📚 Further Reading

- **[PROJECT_COMPLETE.md](./PROJECT_COMPLETE.md)** - Full project summary, deliverables, and next steps
- **[README_BTC.md](./README_BTC.md)** - Bitcoin secp256k1 demo and curve comparison
- **Standards**: NIST FIPS 186-4, SEC 2 (secp256r1, secp256k1), RFC 5639 (Brainpool)
- **Books**: "Guide to Elliptic Curve Cryptography" (Hankerson, Menezes, Vanstone)

---

*Project created for undergraduate cryptography study (6-week timeline)*
*All code is for educational purposes - not production-ready*
