#!/bin/sh
# Ten percent of the guests, then all. And the way back: sh cloud/release.sh 10 | 100 | back REVISION
set -e
S="company-desk --project=my-adk-project --region=europe-west1"
case "$1" in
  back) gcloud run services update-traffic $S --to-revisions="$2"=100 ;;
  *) gcloud run services update-traffic $S --to-tags=new="$1" ;;
esac
