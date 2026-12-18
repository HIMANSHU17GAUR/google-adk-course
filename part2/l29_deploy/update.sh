#!/bin/bash
# Same command plus --update_if_exists: updates in place.
# Settings come from refund_cloud/.agent_engine_config.json
PROJECT=$(gcloud config get-value project 2>/dev/null)
adk deploy agent_engine \
  --project="$PROJECT" \
  --region=us-central1 \
  --display_name=adk-course-refund \
  --update_if_exists \
  refund_cloud 2>&1 | python mask.py
