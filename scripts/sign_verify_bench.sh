#!/usr/bin/env bash
set -euo pipefail

# sign_verify_bench.sh <type> <param> <iters>
# type: rsa or ec
# param: bits for rsa (e.g., 3072) or curve name for ec (prime256v1)

type=${1:-ec}
param=${2:-prime256v1}
iters=${3:-100}
msg=$(mktemp)
echo -n "benchmark message" > "$msg"

priv=bench_priv.pem
pub=bench_pub.pem

if [ "$type" = "rsa" ]; then
  openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:$param -out "$priv"
  openssl pkey -in "$priv" -pubout -out "$pub"
else
  openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:$param -out "$priv"
  openssl pkey -in "$priv" -pubout -out "$pub"
fi

sigfile=sig.bin
sign_csv=sign_times_${type}_${param}.csv
verify_csv=verify_times_${type}_${param}.csv
echo "iteration,seconds" > "$sign_csv"
echo "iteration,seconds" > "$verify_csv"

for i in $(seq 1 $iters); do
  start=$(date +%s.%N)
  if [ "$type" = "rsa" ]; then
    # RSA-PSS sign using pkeyutl
    openssl pkeyutl -sign -inkey "$priv" -in "$msg" -out "$sigfile" -pkeyopt rsa_padding_mode:pss -pkeyopt rsa_pss_saltlen:-1
  else
    openssl dgst -sha256 -sign "$priv" -out "$sigfile" "$msg"
  fi
  end=$(date +%s.%N)
  dt=$(python3 - <<PY
print(float("$end")-float("$start"))
PY
)
  echo "$i,$dt" >> "$sign_csv"

  start=$(date +%s.%N)
  if [ "$type" = "rsa" ]; then
    openssl pkeyutl -verify -pubin -inkey "$pub" -in "$msg" -sigfile "$sigfile" -pkeyopt rsa_padding_mode:pss -pkeyopt rsa_pss_saltlen:-1 >/dev/null 2>&1
  else
    openssl dgst -sha256 -verify "$pub" -signature "$sigfile" "$msg" >/dev/null 2>&1
  fi
  end=$(date +%s.%N)
  dt=$(python3 - <<PY
print(float("$end")-float("$start"))
PY
)
  echo "$i,$dt" >> "$verify_csv"
done

rm -f "$msg" "$sigfile" "$priv" "$pub"
echo "Wrote $sign_csv and $verify_csv"
