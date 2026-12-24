#!/bin/bash
# The name on the box is the commit of the files inside.
#   bash name_the_box.sh
# Once, before the first box, so that no tag can move:
#   gcloud artifacts repositories update staydesk \
#     --location=us-central1 --immutable-tags
set -e

if [ -n "$(git status --porcelain)" ]; then
  echo "Some files are not saved in Git. No box."
  exit 1
fi

COMMIT=$(git rev-parse --short=7 HEAD)
bash build.sh "$COMMIT"
