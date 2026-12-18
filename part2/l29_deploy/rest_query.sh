#!/bin/bash
# Call the deployed workflow over REST with curl.
# Any language that can send HTTPS can do this.
PROJECT=$(gcloud config get-value project 2>/dev/null)
REGION=us-central1
TOKEN=$(gcloud auth print-access-token)
AUTH="Authorization: Bearer $TOKEN"
JSON="Content-Type: application/json"
URL="https://$REGION-aiplatform.googleapis.com/v1"
URL="$URL/projects/$PROJECT/locations/$REGION"
URL="$URL/reasoningEngines"

echo "0) find the engine by its display name"
ENGINE=$(curl -s -H "$AUTH" "$URL" | python3 find_engine.py)
URL="$URL/$ENGINE"

echo "1) create a session"
SESSION=$(curl -s "$URL:query" -H "$AUTH" -H "$JSON" \
  -d '{"class_method": "async_create_session",
       "input": {"user_id": "ravi"}}' | python3 session_id.py)
echo "   session: $SESSION"

echo "2) send a message (server-sent events)"
BODY='{"class_method": "async_stream_query",
  "input": {"user_id": "ravi", "session_id": "SID",
            "message": "Refund Rs 0 for order A-7"}}'
curl -s "$URL:streamQuery?alt=sse" -H "$AUTH" -H "$JSON" \
  -d "${BODY/SID/$SESSION}" | python3 last_text.py
