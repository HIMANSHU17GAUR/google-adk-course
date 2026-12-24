#!/bin/bash
# The old version, its copy and the door.
#   bash run.sh careless    the copy may write
#   bash run.sh walls       the copy may only look
export STAGE=laptop DESK_PASSWORD=$(openssl rand -hex 16)
BOX=$(mktemp -d)
export STAYDESK_DB=$BOX/staydesk.db
trap 'kill $(jobs -p) 2> /dev/null; rm -r $BOX' EXIT
export PYTHONPATH=../s5_split
python -c "
import os, robot
from staydesk.hotel_db import connect
db = connect(os.environ['STAYDESK_DB'])
db.execute('UPDATE stock SET free = 1000')"

WALLS=no; [ "$1" = walls ] && WALLS=yes
export WALLS
RUN="python -m uvicorn --log-level error --port"
ROLE=old CHATS_DB=$BOX/chats.db $RUN 8121 server:app &
ROLE=copy CHATS_DB=$BOX/copy.db $RUN 8122 server:app &
$RUN 8120 shadow_door:app &
for port in 8121 8122 8120/pairs; do
  until curl -s --noproxy '*' localhost:$port > /dev/null; do
    sleep 0.2
  done
done
python shadow.py
