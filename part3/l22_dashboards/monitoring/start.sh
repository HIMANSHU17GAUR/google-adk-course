#!/bin/sh
# Start Prometheus (port 9090) and Grafana (port 3300) for this lesson.
# Data stays in monitoring/data. Stop: ./monitoring/stop.sh
cd "$(dirname "$0")/.." || exit 1
mkdir -p monitoring/data/prometheus monitoring/data/grafana
prometheus --config.file=monitoring/prometheus.yml \
  --storage.tsdb.path=monitoring/data/prometheus \
  --web.listen-address=127.0.0.1:9090 \
  --web.enable-otlp-receiver \
  > monitoring/data/prometheus.log 2>&1 &
echo $! > monitoring/data/prometheus.pid
GF_PATHS_DATA="$PWD/monitoring/data/grafana" \
GF_PATHS_LOGS="$PWD/monitoring/data/grafana" \
GF_PATHS_PROVISIONING="$PWD/monitoring/grafana/provisioning" \
grafana server --homepath "$(brew --prefix grafana)/share/grafana" \
  --config monitoring/grafana/grafana.ini \
  > monitoring/data/grafana.log 2>&1 &
echo $! > monitoring/data/grafana.pid
echo "Prometheus: http://127.0.0.1:9090"
echo "Grafana:    http://127.0.0.1:3300"
