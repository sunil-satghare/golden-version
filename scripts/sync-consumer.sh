#!/usr/bin/env bash
# Sync a consumer app lockfile from the Golden Version API.
# Usage: ./scripts/sync-consumer.sh checkout-web
set -euo pipefail
APP="${1:?app name required}"
API="${API:-http://localhost:8000/api}"

echo "Fetching golden lockfile for $APP ..."
curl -s "$API/apps/$APP/lockfile" | python3 -m json.tool

SUB_ID=$(curl -s "$API/subscriptions" | python3 -c "
import sys, json
app='$APP'
subs=json.load(sys.stdin)
match=next((s for s in subs if s['app_name']==app), None)
print(match['id'] if match else '')
")

if [[ -z "$SUB_ID" ]]; then
  echo "No subscription found for $APP" >&2
  exit 1
fi

echo "Syncing subscription $SUB_ID ..."
curl -s -X POST "$API/subscriptions/$SUB_ID/sync" | python3 -m json.tool
echo
echo "Updated lockfile:"
curl -s "$API/apps/$APP/lockfile" | python3 -m json.tool
