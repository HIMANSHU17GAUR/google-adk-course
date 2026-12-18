#!/usr/bin/env bash
# The quality gate: the checks of Part 3, cheapest first.
# Stops at the first failure.      ./quality_gate.sh
set -uo pipefail
cd "$(dirname "$0")"
REPORT=quality_report.md
NOW=$(date '+%Y-%m-%d %H:%M')
printf "# Quality report, %s\n\n" "$NOW" > "$REPORT"

gate() {                # gate "name" command ...
  local name=$1; shift
  local start=$SECONDS
  if "$@" > .gate.log 2>&1; then
    local result=PASS
  else
    local result=FAIL
  fi
  local secs=$((SECONDS - start))
  printf "%s  %-34s %4ss\n" "$result" "$name" "$secs"
  echo "- $result: $name ($secs s)" >> "$REPORT"
  if [ "$result" = FAIL ]; then     # show what failed
    { grep -E "Failed\. Expected|^FAILED" .gate.log \
      || tail -5 .gate.log; } | cut -c1-90 | tee -a "$REPORT"
    exit 1
  fi
}

gate "1. tool unit tests"   python -m pytest -q -m "not eval"
gate "2. golden replays"    adk test .
gate "3. evals and budgets" python -m pytest -q -m eval \
  -p no:warnings
echo "all gates passed" | tee -a "$REPORT"
