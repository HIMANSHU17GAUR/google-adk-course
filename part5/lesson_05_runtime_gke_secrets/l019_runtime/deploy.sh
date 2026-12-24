#!/bin/bash
# Sends StayDesk to Agent Runtime.
#   bash deploy.sh          a new home
#   bash deploy.sh 1234     a new version in the same home
set -e
PROJECT=$(gcloud config get-value project)

adk deploy agent_engine \
  --project=$PROJECT \
  --region=us-central1 \
  ${1:+--agent_engine_id=$1} \
  staydesk
