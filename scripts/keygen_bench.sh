#!/usr/bin/env bash
set -euo pipefail

# keygen_bench.sh <algo> <param> <iters> <outfile>
# algo: rsa or ec
# param: bits for rsa (e.g., 2048,3072), curve name for ec (prime256v1)

algo=${1:-ec}
param=${2:-prime256v1}
iters=${3:-100}
outfile=${4:-keygen_times_${algo}_${param}.csv}

rm -f "$outfile"
echo "iteration,seconds" > "$outfile"

for i in $(seq 1 $iters); do
  start=$(date +%s.%N)
  if [ "$algo" = "rsa" ]; then
    openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:$param -out /tmp/key.pem >/dev/null 2>&1
  else
    openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:$param -out /tmp/key.pem >/dev/null 2>&1
  fi
  end=$(date +%s.%N)
  dt=$(python3 - <<PY
print(float("$end")-float("$start"))
PY
)
  echo "$i,$dt" >> "$outfile"
  rm -f /tmp/key.pem
done

echo "Wrote $outfile"
