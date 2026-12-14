#!/usr/bin/env bash
# Runs every performance test one after another against the perf server
# (start it first: ./loadtest/run-server.sh) and saves the results in
# loadtest/results/. Takes ~35 minutes with the defaults.
#
#   ./loadtest/run-all.sh
#   SOAK_DURATION=2h ./loadtest/run-all.sh
set -uo pipefail   # no -e: a failed threshold must not stop the next test

cd "$(git rev-parse --show-toplevel)/loadtest"
mkdir -p results
SOAK_DURATION="${SOAK_DURATION:-10m}"
JMETER="${JMETER:-jmeter}"

run_k6() {
  local name=$1; shift
  echo "=== k6 $name ($(date +%H:%M)) ==="
  k6 run --summary-export="results/$name.json" "$@" "k6/$name.js" 2>&1 \
    | sed -n '/THRESHOLDS/,$p' | grep -v '^running\|^default\|^\s*$' > "results/$name.txt"
  echo "  exit=${PIPESTATUS[0]} (0 = all thresholds passed, 99 = some failed)"
}

run_k6 smoke
run_k6 load
run_k6 stress
run_k6 spike
run_k6 soak -e DURATION="$SOAK_DURATION"

echo "=== JMeter ($(date +%H:%M)) ==="
rm -rf results/jmeter.jtl results/jmeter-report
"$JMETER" -n -t jmeter/mymarket.jmx -Jthreads=50 -Jrampup=30 -Jduration=180 \
  -l results/jmeter.jtl -e -o results/jmeter-report 2>&1 | grep '^summary ='
echo "JMeter HTML report: loadtest/results/jmeter-report/index.html"
