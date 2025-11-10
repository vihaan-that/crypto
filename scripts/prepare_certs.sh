#!/usr/bin/env bash
set -euo pipefail

# Prepare RSA and EC self-signed certs for TLS benchmarks
# Output directory: scripts/certs

OUTDIR="$(dirname "$0")/certs"
mkdir -p "$OUTDIR"

echo "Generating RSA-3072 key and self-signed cert..."
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out "$OUTDIR"/rsa3072.key
openssl req -new -x509 -key "$OUTDIR"/rsa3072.key -sha256 -days 365 -subj "/CN=localhost" -out "$OUTDIR"/rsa3072.crt
cat "$OUTDIR"/rsa3072.key "$OUTDIR"/rsa3072.crt > "$OUTDIR"/rsa3072.pem

echo "Generating EC P-256 key and self-signed cert..."
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:prime256v1 -out "$OUTDIR"/ec_p256.key
openssl req -new -x509 -key "$OUTDIR"/ec_p256.key -sha256 -days 365 -subj "/CN=localhost" -out "$OUTDIR"/ec_p256.crt
cat "$OUTDIR"/ec_p256.key "$OUTDIR"/ec_p256.crt > "$OUTDIR"/ec_p256.pem

echo "Certs generated in $OUTDIR"
