#!/bin/bash
# Writes every package with its exact version and its hashes.
#   bash lock.sh
uv pip compile requirements.in --python-version 3.13 \
  --exclude-newer 2026-12-24 --generate-hashes \
  --no-annotate --quiet -o requirements.lock
LOCK=requirements.lock
echo "names in requirements.in:    $(grep -c . requirements.in)"
echo "packages in the lock file:   $(grep -c == $LOCK)"
echo "hashes in the lock file:     $(grep -c sha256 $LOCK)"
grep -A 2 "^google-adk==" $LOCK
