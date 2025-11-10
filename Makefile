.PHONY: env run-tests bench bench-quick docker-build docker-run clean

VENV := .venv
PY := $(VENV)/bin/python3
PIP := $(VENV)/bin/pip

env:
	python3.11 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

run-tests:
	$(PY) -m pytest -q

bench:
	@echo "Running comprehensive benchmarks (100 iterations)..."
	$(PY) benchmark_runner.py --out bench_all.csv --iterations 100
	@echo "Benchmark results written to bench_all.csv"
	@echo "Open bench_analysis.ipynb in Jupyter to analyze results"

bench-quick:
	@echo "Running quick benchmarks (5 iterations)..."
	$(PY) benchmark_runner.py --out bench_test.csv --iterations 5
	@echo "Quick benchmark results written to bench_test.csv"

docker-build:
	docker build -t ecc-env:latest .

docker-run:
	docker run --rm -it -v $$(pwd):/workspace ecc-env:latest

clean:
	rm -rf $(VENV) .pytest_cache __pycache__
