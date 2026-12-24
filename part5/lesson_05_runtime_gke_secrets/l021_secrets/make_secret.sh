#!/bin/bash
# Makes a new password, and puts it into Secret Manager.
# Nobody sees it: not on the screen, and not in the history.
#   bash make_secret.sh
set -e
NAME=staydesk-desk-password

gcloud secrets describe $NAME >/dev/null 2>&1 ||
  gcloud secrets create $NAME --replication-policy=automatic

python3 -c "import secrets; print(secrets.token_urlsafe(24), end='')" |
  gcloud secrets versions add $NAME --data-file=-
