#!/bin/bash
# Point in time recovery: the state of one second before the
# mistake.   bash back_in_time.sh
export LC_ALL=C PATH=$PATH:/opt/homebrew/bin
BOX=/tmp/staydesk_time  # a path without spaces
MAIN=postgresql://staydesk@127.0.0.1:55608/postgres
rm -rf "$BOX" && mkdir -p "$BOX/diary" && cd "$BOX" || exit 1

up() {  # up FOLDER: starts the server of this folder
  pg_ctl -D "$1" -l "$BOX/server.log" -w \
    -o "-p 55608 -h 127.0.0.1 -k ''" start >/dev/null
}
ask() { psql "$MAIN" -Atqc "$1"; }
count() { echo "$1: $(ask 'SELECT count(*) FROM bookings')"; }

# 1. A server that keeps every full page of its diary (WAL).
initdb -D main -U staydesk --auth=trust --locale=C >/dev/null
cat >>main/postgresql.conf <<END
archive_mode = on
archive_command = 'test ! -f $BOX/diary/%f && cp %p $BOX/diary/%f'
END
up main
ask "CREATE TABLE bookings (id int, made timestamptz)"

# 2. The nightly backup: a full copy of the files.
pg_basebackup -h 127.0.0.1 -p 55608 -U staydesk -D night
count "bookings when we make the backup"

# 3. A busy day, and then the mistake.
for n in $(seq 1 20); do
  ask "INSERT INTO bookings VALUES ($n, now())"
done
sleep 1
GOOD=$(ask "SELECT now()")
sleep 1
count "bookings before the mistake"
ask "DELETE FROM bookings"
count "bookings after the mistake"
ask "SELECT pg_switch_wal()" >/dev/null  # close the diary page
sleep 1
pg_ctl -D main -m fast -w stop >/dev/null

# 4. The old copy + the diary, up to the good moment.
cat >>night/postgresql.conf <<END
restore_command = 'cp $BOX/diary/%f %p'
recovery_target_time = '$GOOD'
recovery_target_action = 'promote'
END
touch night/recovery.signal
up night
count "bookings back in time"
pg_ctl -D night -m fast -w stop >/dev/null
