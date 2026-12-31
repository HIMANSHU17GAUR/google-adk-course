#!/bin/sh
# The password of the database goes into a safe, and not into the command: sh places/safe.sh
set -e
P=$(openssl rand -hex 24) # new, long, and nobody has ever seen it
echo "ALTER USER postgres PASSWORD '$P'" | docker exec -i database psql -q -U postgres
docker rm -f desk >/dev/null
echo "postgresql+asyncpg://postgres:$P@database/postgres" | docker run --rm -i -u 0 -v safe:/safe company-desk:1 \
  sh -c 'cat > /safe/database && chown runner /safe/database && chmod 400 /safe/database' # one reader only
docker run -d --name desk --network shop --restart unless-stopped --env-file box.env -e DATABASE="in the safe" \
  -v safe:/run/secrets:ro -p 8080:8080 company-desk:1 \
  sh -c 'export DATABASE=$(cat /run/secrets/database); exec uvicorn server.app:app --host 0.0.0.0 --port 8080' >/dev/null
until curl -sf localhost:8080/health >/dev/null; do sleep 1; done
echo "the desk is healthy, with a password from the safe"
