#!/bin/sh
# Talk to a running `adk api_server --port 8080` with curl.
URL=http://127.0.0.1:8080

# 1) create a session called s1 for user asha
curl -s -X POST $URL/apps/teller/users/asha/sessions/s1
echo

# 2) send one message, 3) print each event in one line
curl -s -X POST $URL/run \
  -H "Content-Type: application/json" \
  -d '{"app_name": "teller", "user_id": "asha",
       "session_id": "s1",
       "new_message": {"role": "user",
         "parts": [{"text": "Balance of account 7?"}]}}' \
  | jq -r '.[] | .content.parts[0]
      | if .functionCall then "TOOL CALL   "
          + .functionCall.name
        elif .functionResponse then "TOOL RESULT "
          + (.functionResponse.response | tostring)
        else "ANSWER      " + .text end'
