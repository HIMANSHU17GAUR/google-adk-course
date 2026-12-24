#!/bin/bash
# Our own small PostgreSQL. Only this laptop can reach it.
#   bash pg.sh start | stop | status
# No password (trust): never do this on a real server.
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
DATA=$(cd "$(dirname "$0")" && pwd)/pgdata  # next to this file
PORT=55830
CALL="-h 127.0.0.1 -p $PORT -U owner -d postgres"
# -h: who may call. -k '': no other door into the server.
# It writes its log as JSON (pgdata/db.json), one line for each
# query that is finished, and one line when a query waits for a
# lock for more than 1 second. The values of a query stay out.
SETTINGS="-p $PORT -h 127.0.0.1 -k '' -N 30
  -c logging_collector=on -c log_destination=jsonlog
  -c log_directory=. -c log_filename=db
  -c log_min_duration_statement=0 -c log_parameter_max_length=0
  -c log_lock_waits=on -c log_timezone=UTC"

case $1 in
start)
  if [ ! -d "$DATA/base" ]; then
    initdb -D "$DATA" -U owner --auth=trust \
      --encoding=UTF8 --locale=C >/dev/null || exit 1
    echo "made a new, empty server"
  fi
  # echo makes one line of the settings
  pg_ctl -D "$DATA" status >/dev/null ||
    pg_ctl -D "$DATA" -l "$DATA/server.log" -w \
      -o "$(echo $SETTINGS)" start >/dev/null || exit 1
  # The second time, the database is there already. This gives an
  # error, and we do not show it.
  psql -q $CALL -c "CREATE DATABASE staydesk" 2>/dev/null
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
