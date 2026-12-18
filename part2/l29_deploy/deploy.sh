#!/bin/bash
# Deploy the refund workflow to Agent Runtime (Vertex AI).
# Output goes through mask.py so no ids appear on screen.
PROJECT=$(gcloud config get-value project 2>/dev/null)
adk deploy agent_engine \
  --project="$PROJECT" \
  --region=us-central1 \
  --display_name=adk-course-refund \
  --description="ADK course demo: refund workflow" \
  refund_cloud 2>&1 | python mask.py
