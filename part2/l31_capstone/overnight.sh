#!/bin/bash
# Two separate processes, one night apart.
rm -f refunds.db overnight_ledger.json
echo "== Monday =="
python overnight.py monday
echo "== (server restarts overnight) =="
echo "== Tuesday =="
python overnight.py tuesday \
  '{"approve": true, "note": "Damaged in delivery"}'
echo "== Tuesday, a second click =="
python overnight.py tuesday '{"approve": true}'
