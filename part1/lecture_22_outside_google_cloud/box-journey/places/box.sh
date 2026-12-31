#!/bin/sh
# Starts one version of our box, and waits until it's healthy: sh places/box.sh 1
docker run -d --name desk --network shop --restart unless-stopped --env-file box.env \
  --log-opt max-size=10m --log-opt max-file=3 \
  -e DATABASE=postgresql+asyncpg://postgres:practice@database/postgres $MORE -p 8080:8080 "company-desk:$1" >/dev/null
for i in $(seq 30); do
  curl -sf localhost:8080/health >/dev/null && echo "version $1 is healthy" && exit 0
  sleep 1
done
echo "version $1 doesn't start:"
docker logs desk 2>&1 | tail -3
exit 1
