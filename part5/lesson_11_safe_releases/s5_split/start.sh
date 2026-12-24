#!/bin/bash
# The old version, the new version and the door.
#   source start.sh 2     they stop when this shell ends
# Do they still run from the last time? Then stop them first.
[ -n "$SERVERS" ] && kill "${SERVERS[@]}" &&
  wait "${SERVERS[@]}" 2> /dev/null
SERVERS=()
export STAGE=laptop DESK_PASSWORD=$(openssl rand -hex 16)
BOX=$(mktemp -d)
export STAYDESK_DB=$BOX/staydesk.db CHATS_DB=$BOX/chats.db
trap 'kill "${SERVERS[@]}" 2> /dev/null; rm -r $BOX' EXIT

# One hotel for both versions, with rooms for a big test.
python -c "
import os, robot
from staydesk.hotel_db import connect
db = connect(os.environ['STAYDESK_DB'])
db.execute('UPDATE stock SET free = 100000')"

serve() { exec python -m uvicorn --log-level error --port "$@"; }
VERSION=1 serve 8111 server:app & SERVERS+=($!)
VERSION=${1:-2} serve 8112 server:app & SERVERS+=($!)
serve 8110 splitter:app & SERVERS+=($!)
for port in 8111/version 8112/version 8110/numbers; do
  until curl -s --noproxy '*' localhost:$port > /dev/null; do
    sleep 0.2
  done
done
