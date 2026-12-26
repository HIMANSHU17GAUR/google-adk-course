#!/bin/sh
# A small check after each change: does the agent start, and is the most important fact right?
answer=$(uv run adk run --in_memory --timeout 60s agents/parcel_agent "Where is A100?") || exit 1
echo "$answer" | grep -q "Berlin" || { echo "WRONG ANSWER: $answer"; exit 1; }
echo "The agent is okay."
