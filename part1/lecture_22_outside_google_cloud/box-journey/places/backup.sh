#!/bin/sh
# All chats in one file: sh places/backup.sh save | restore FILE | count
P="docker exec -i database"
case "$1" in
  save) F="chats-$(date +%Y-%m-%d-%H%M).dump" && $P pg_dump -U postgres -Fc postgres > "$F" && ls -lh "$F" | awk '{print $5, $9}' ;;
  restore) $P pg_restore -U postgres -d postgres --clean --if-exists < "$2" && echo "restored from $2" ;;
  count) $P psql -U postgres -tAc "SELECT count(*) || ' chats, ' || (SELECT count(*) FROM events) || ' events' FROM sessions" ;;
esac
