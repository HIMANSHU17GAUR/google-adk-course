#!/bin/sh
# The letterbox, and the helper in the warehouse. The helper opens no door. sh places/letterbox.sh start | stop
docker rm -f warehouse database >/dev/null 2>&1
[ "$1" = stop ] && exit
docker network create shop >/dev/null 2>&1
docker run -d --name database --network shop -e POSTGRES_PASSWORD=practice -p 127.0.0.1:5433:5432 \
  postgres:17-alpine >/dev/null
until docker exec database pg_isready -q -h localhost -U postgres; do sleep 1; done
docker run -d --name warehouse --network shop \
  -e LETTERBOX=postgresql+asyncpg://postgres:practice@database/postgres \
  company-desk:1 python -m scripts.warehouse >/dev/null
until docker logs warehouse | grep -q letterbox; do sleep 1; done
echo "the helper is at work"
