#!/bin/bash
# Our own small PostgreSQL. Only this laptop can reach it.
#   bash pg.sh start | stop | status
# No password (trust): never do this on a real server.
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
DATA=$(cd "$(dirname "$0")" && pwd)/pgdata  # next to this file
PORT=55808
CALL="-h 127.0.0.1 -p $PORT -U owner -d postgres"
# -h: who may call. -k '': no other door into the server.
# -N 20: only 20 connections, so that we see a full door.
SETTINGS="-p $PORT -h 127.0.0.1 -k '' -N 20"

case $1 in
start)
  if [ ! -d "$DATA/base" ]; then
    initdb -D "$DATA" -U owner --auth=trust \
      --encoding=UTF8 --locale=C >/dev/null || exit 1
    echo "made a new, empty server"
  fi
  pg_ctl -D "$DATA" status >/dev/null ||
    pg_ctl -D "$DATA" -l "$DATA/server.log" -w \
      -o "$SETTINGS" start >/dev/null || exit 1
  # The user and the database of StayDesk. The second time, both
  # are there already. This gives an error, and we do not show it.
  psql -q $CALL -c "CREATE ROLE staydesk LOGIN" 2>/dev/null
  psql -q $CALL -c \
    "CREATE DATABASE staydesk OWNER staydesk" 2>/dev/null
  pg_isready $CALL
  ;;
stop)
  pg_ctl -D "$DATA" -m fast -w stop
  ;;
status)
  pg_isready $CALL
  ;;
*)
  echo "use: bash pg.sh start | stop | status"
  ;;
esac
