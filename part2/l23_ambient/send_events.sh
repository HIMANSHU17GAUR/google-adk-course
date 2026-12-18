#!/bin/bash
# Play Pub/Sub: push ticket events to the local endpoint.
URL=http://127.0.0.1:8082/apps/ticket_events/trigger/pubsub
AUTH="Authorization: Bearer local-demo-only"
rm -f processed.json
python serve_local.py & SERVER=$!
trap 'kill $SERVER' EXIT
until curl -s http://127.0.0.1:8082/list-apps > /dev/null; do
  sleep 0.5
done

push() {   # $1 = message id, $2 = ticket JSON
  DATA=$(printf '%s' "$2" | base64)
  curl -s -o /dev/null -w "  HTTP %{http_code}\n" \
    -X POST $URL \
    -H "Content-Type: application/json" -H "$AUTH" \
    -d '{"message": {"data": "'$DATA'", "messageId": "'$1'",
         "attributes": {"source": "helpdesk"}},
         "subscription": "projects/demo/subscriptions/t1"}'
}

echo "event 101:"; push 101 '{"id": "T-101", "text":
  "Payment page shows error 500, nobody can pay"}'
echo "event 102:"; push 102 '{"id": "T-102", "text":
  "How do I change my delivery address?"}'
echo "event 101 again (Pub/Sub redelivery):"
push 101 '{"id": "T-101", "text":
  "Payment page shows error 500, nobody can pay"}'
echo "--- processed.json"; cat processed.json; echo
echo "--- without the token:"
curl -s -o /dev/null -w "  HTTP %{http_code}\n" \
  -X POST $URL -H "Content-Type: application/json" -d '{}'
