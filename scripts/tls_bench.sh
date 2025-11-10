#!/usr/bin/env bash
set -euo pipefail

# tls_bench.sh <cert-pem> <port> <iters> <outcsv>
# cert-pem: combined key+cert PEM (openssl s_server -cert expects separate files but we'll point to cert and key by names)

CERTDIR="$(dirname "$0")/certs"
RSA_CERT="$CERTDIR/rsa3072.crt"
RSA_KEY="$CERTDIR/rsa3072.key"
EC_CERT="$CERTDIR/ec_p256.crt"
EC_KEY="$CERTDIR/ec_p256.key"

iters=${1:-100}
outdir="$(dirname "$0")/results"
mkdir -p "$outdir"

RSA_PORT=4443
EC_PORT=4444

cleanup() {
  echo "Cleaning up servers..."
  pkill -f "openssl s_server -accept $RSA_PORT" || true
  pkill -f "openssl s_server -accept $EC_PORT" || true
}
trap cleanup EXIT

echo "Starting RSA server on port $RSA_PORT"
openssl s_server -accept $RSA_PORT -cert "$RSA_CERT" -key "$RSA_KEY" -www >/dev/null 2>&1 &
sleep 0.5

echo "Starting EC server on port $EC_PORT"
openssl s_server -accept $EC_PORT -cert "$EC_CERT" -key "$EC_KEY" -www >/dev/null 2>&1 &
sleep 0.5

rsa_out="$outdir/rsa_tls_times.csv"
ec_out="$outdir/ec_tls_times.csv"
echo "iteration,time_connect,time_appconnect,time_total" > "$rsa_out"
echo "iteration,time_connect,time_appconnect,time_total" > "$ec_out"

for i in $(seq 1 $iters); do
  read tc ta tp <<< $(curl -k -o /dev/null -s -w "%{time_connect} %{time_appconnect} %{time_total}" https://localhost:$RSA_PORT/)
  echo "$i,$tc,$ta,$tp" >> "$rsa_out"
done

for i in $(seq 1 $iters); do
  read tc ta tp <<< $(curl -k -o /dev/null -s -w "%{time_connect} %{time_appconnect} %{time_total}" https://localhost:$EC_PORT/)
  echo "$i,$tc,$ta,$tp" >> "$ec_out"
done

echo "Results: $rsa_out and $ec_out"
