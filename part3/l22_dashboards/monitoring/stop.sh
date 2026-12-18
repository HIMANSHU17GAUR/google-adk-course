#!/bin/sh
# Stop the Prometheus and Grafana started by start.sh.
cd "$(dirname "$0")/data" || exit 0
for name in prometheus grafana; do
  [ -f $name.pid ] && kill "$(cat $name.pid)" 2>/dev/null
done
echo "stopped"
