#!/bin/sh
# A closed room with two doors: the front door for people, and the gate to Google. sh places/basement.sh start | stop
docker rm -f front gate desk >/dev/null 2>&1
docker network rm basement >/dev/null 2>&1
[ "$1" = stop ] && exit
docker network create --internal basement >/dev/null # no way out, and no way in
docker network create shop >/dev/null 2>&1

docker run -d --name desk --network basement --env-file box.env \
  -e HTTPS_PROXY=http://gate:3128 company-desk:1 >/dev/null
docker create --name gate --network shop company-desk:1 python -m scripts.gate places/list.txt >/dev/null
docker create --name front --network shop -p 8443:443 caddy:2-alpine >/dev/null
docker cp -q places/Caddyfile front:/etc/caddy/Caddyfile
for door in gate front; do # these two stand in both rooms
  docker network connect basement $door
  docker start $door >/dev/null
done
sleep 4
docker ps --format '{{.Names}}: {{.Networks}} {{.Ports}}'
