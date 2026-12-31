#!/bin/sh
# One machine: our box and its database. They come back by themselves: sh places/machine.sh start VERSION | stop
set -e
case "$1" in
  stop) docker rm -f desk desk-old database >/dev/null 2>&1; exit ;;
esac
docker network create shop >/dev/null 2>&1 || true
docker run -d --name database --network shop --restart unless-stopped -v chats:/var/lib/postgresql/data \
  -e POSTGRES_PASSWORD=practice -p 127.0.0.1:5433:5432 postgres:17-alpine >/dev/null
until docker exec database pg_isready -q -h localhost -U postgres; do sleep 1; done
sh places/box.sh "$2"
