#!/bin/sh
# Three copies of our box on one laptop, and one door for all: sh scripts/copies.sh own | shared | stop
docker rm -f ann ben cleo database >/dev/null 2>&1
[ "$1" = stop ] && exit
docker network create shop >/dev/null 2>&1

if [ "$1" = shared ]; then   # one database for all copies
  docker run -d --name database --network shop -e POSTGRES_PASSWORD=practice postgres:17-alpine >/dev/null
  until docker exec database pg_isready -q -h localhost -U postgres; do sleep 1; done
  DATABASE="-e DATABASE=postgresql+asyncpg://postgres:practice@database/postgres"
fi

port=8081
for name in ann ben cleo; do
  docker run -d --name $name --network shop --env-file box.env $DATABASE -e COPY=$name -e CALLS="${CALLS:-200}" \
    -p $port:8080 company-desk:1 >/dev/null
  until curl -sf localhost:$port/health >/dev/null; do sleep 1; done
  echo "$name is ready"
  port=$((port + 1))
done
