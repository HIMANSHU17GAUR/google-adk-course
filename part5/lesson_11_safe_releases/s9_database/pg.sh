#!/bin/bash
# Our own small PostgreSQL. Only this laptop can reach it.
#   bash pg.sh start | stop | status
# No password (trust): never do this on a real server.
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
DATA=$(cd "$(dirname "$0")" && pwd)/pgdata  # next to this file
PORT=55111
READY="pg_isready -h 127.0.0.1 -p $PORT -U staydesk -d postgres"

case $1 in
start)
  if [ ! -d "$DATA/base" ]; then
    initdb -D "$DATA" -U staydesk --auth=trust \
      --encoding=UTF8 --locale=C >/dev/null || exit 1
    echo "made a new, empty server"
  fi
  # -h: who may call. -k '': no other door into the server.
  pg_ctl -D "$DATA" status >/dev/null ||
    pg_ctl -D "$DATA" -l "$DATA/server.log" -w \
      -o "-p $PORT -h 127.0.0.1 -k ''" start >/dev/null || exit 1
  $READY
  ;;
stop)
  pg_ctl -D "$DATA" -m fast -w stop
  ;;
status)
  $READY
  ;;
*)
  echo "use: bash pg.sh start | stop | status"
  ;;
esac
