#!/bin/bash
# Our own small PostgreSQL. Only this laptop can reach it.
#   bash pg.sh start | stop | status
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
DATA=$(cd "$(dirname "$0")" && pwd)/pgdata  # next to this file
PORT=55107
READY="pg_isready -h 127.0.0.1 -p $PORT -U staydesk -d postgres"

case $1 in
start)
  if [ ! -d "$DATA/base" ]; then
    # one user, "staydesk"; the password is only a toy
    initdb -D "$DATA" -U staydesk --auth=scram-sha-256 \
      --pwfile=<(echo laptop-only) \
      --encoding=UTF8 --locale=C >/dev/null || exit 1
    echo "made a new, empty server"
  fi
  # -h: who may call. -k '': no other door into the server.
  pg_ctl -D "$DATA" status >/dev/null ||
    pg_ctl -D "$DATA" -l "$DATA/server.log" -w \
      -o "-p $PORT -h 127.0.0.1 -k ''" start >/dev/null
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
