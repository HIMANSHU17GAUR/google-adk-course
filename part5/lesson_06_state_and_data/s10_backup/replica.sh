#!/bin/bash
# A second PostgreSQL that copies every change of the first one.
#   bash replica.sh start | stop
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
DATA=$(cd "$(dirname "$0")" && pwd)/pgdata_replica
MAIN="-h 127.0.0.1 -p 55606 -U staydesk"

case $1 in
start)
  # Always a new, full copy. An old one has missed too much.
  pg_ctl -D "$DATA" -m fast -w stop >/dev/null 2>&1
  rm -rf "$DATA"
  # -R writes the settings of a replica into it.
  pg_basebackup $MAIN -D "$DATA" -R --checkpoint=fast || exit 1
  pg_ctl -D "$DATA" -l "$DATA/server.log" -w \
    -o "-p 55607 -h 127.0.0.1 -k ''" start >/dev/null
  pg_isready -h 127.0.0.1 -p 55607 -U staydesk -d postgres
  ;;
stop)
  pg_ctl -D "$DATA" -m fast -w stop
  ;;
esac
