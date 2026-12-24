#!/bin/bash
# Starts StayDesk on this laptop, with new, empty databases.
#   bash start.sh 1            one worker
#   bash start.sh 2            two workers
#   WORK=0.1 bash start.sh 2   each answer also calculates 0.1 s
export STAGE=laptop
export DESK_PASSWORD=$(openssl rand -hex 16)
export GOOGLE_API_KEY=not-a-key-the-robot-plays-the-model
BOX=$(mktemp -d)
export STAYDESK_DB=$BOX/staydesk.db
export CHATS_DB=$BOX/chats.db

# Build the hotel first. Two workers would both try to do it.
python -c "import staydesk"

exec uvicorn server:app --port 8088 --workers ${1:-1} \
  --log-level warning
