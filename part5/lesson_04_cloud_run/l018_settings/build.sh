#!/bin/bash
# Builds the box in Google Cloud and puts it on the shelf.
#   bash build.sh v3
set -e
VERSION=${1:?"Which version? For example: bash build.sh v3"}
REGION=us-central1
PROJECT=$(gcloud config get-value project)
SHELF=$REGION-docker.pkg.dev/$PROJECT/staydesk

gcloud builds submit \
  --region=$REGION \
  --tag $SHELF/app:$VERSION .
