#!/bin/bash
# Approve a paused workflow over HTTP, as an app would.
# Runs from part2/l21_approvals; serves the l20_hitl agents.
PORT=8081
URL=http://127.0.0.1:$PORT
APP=expense_approval
adk api_server --port $PORT --no-reload ../l20_hitl \
    > /tmp/api.log 2>&1 &
SERVER=$!
trap 'kill $SERVER' EXIT
until curl -s $URL/list-apps > /dev/null; do
  sleep 0.5
done

echo "1) Create a session"
curl -s -X POST $URL/apps/$APP/users/asha/sessions/s1 \
  > /dev/null

echo "2) Submit the claim"
curl -s -X POST $URL/run -H "Content-Type: application/json" \
  -d '{"app_name": "'$APP'", "user_id": "asha",
       "session_id": "s1",
       "new_message": {"role": "user", "parts": [{"text":
       "Asha Rao: team dinner after launch, Rs 6400"}]}}' \
  > /tmp/run1.json
PAUSE=$(python3 pause_id.py < /tmp/run1.json)
echo "   paused, interrupt id: $PAUSE"

echo "3) The manager approves (any app, any time later)"
curl -s -X POST $URL/run -H "Content-Type: application/json" \
  -d '{"app_name": "'$APP'", "user_id": "asha",
       "session_id": "s1",
       "new_message": {"role": "user", "parts": [{
         "functionResponse": {"id": "'$PAUSE'",
           "name": "adk_request_input",
           "response": {"approve": true,
                        "note": "Approved via API"}}}]}}' \
  | python3 last_text.py
