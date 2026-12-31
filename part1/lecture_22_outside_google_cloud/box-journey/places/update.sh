#!/bin/sh
# A new version on one machine. If it isn't healthy, the old one comes back: sh places/update.sh 2
docker stop desk >/dev/null && docker rename desk desk-old
if sh places/box.sh "$1"; then
  docker rm desk-old >/dev/null
else
  docker rm -f desk >/dev/null
  docker rename desk-old desk && docker start desk >/dev/null
  until curl -sf localhost:8080/health >/dev/null; do sleep 1; done
  echo "the old version is back"
  exit 1
fi
