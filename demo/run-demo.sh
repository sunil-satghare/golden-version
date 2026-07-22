#!/usr/bin/env bash
# Golden Version — end-to-end hackathon demo script
set -euo pipefail
API="${API:-http://localhost:8000/api}"

echo "═══════════════════════════════════════════════════"
echo "  GOLDEN VERSION — Shift-Left Demo"
echo "═══════════════════════════════════════════════════"
echo

echo "▶ 1. Platform health"
curl -s "$API/health" | python3 -m json.tool
echo

echo "▶ 2. Impact metrics (before vs after shift-left)"
curl -s "$API/metrics" | python3 -m json.tool
echo

echo "▶ 3. Golden catalog"
curl -s "$API/packages" | python3 -c "import sys,json; pkgs=json.load(sys.stdin); print(f'{len(pkgs)} packages');
[print(f\"  [{p['status']:10}] {p['ecosystem']:6} {p['name']} @ {p['golden_version']}  (subs={p['subscribers']})\") for p in pkgs]"
echo

echo "▶ 4. Artifactory golden repos"
curl -s "$API/artifactory/repos" | python3 -m json.tool
echo

echo "▶ 5. Run vulnerability scan cycle"
curl -s -X POST "$API/pipeline/scan" | python3 -c "import sys,json; d=json.load(sys.stdin);
[print(f\"  {r['status']:10} {r['name']} golden={r['golden_version']} candidate={r['candidate']}\") for r in d['results']]"
echo

echo "▶ 6. Inject demo CVE on lodash → show left-shift response"
LODASH=$(curl -s "$API/packages" | python3 -c "import sys,json; print(next(p['id'] for p in json.load(sys.stdin) if p['name']=='lodash'))")
curl -s -X POST "$API/pipeline/inject-cve/$LODASH" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"  Injected {d['cve']['cve']} · candidate {d.get('candidate')}\")"
echo

echo "▶ 7. Promote patched candidate to golden + publish Artifactory"
curl -s -X POST "$API/pipeline/promote" -H 'Content-Type: application/json' \
  -d "{\"package_id\":\"$LODASH\"}" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['message']); print('  Artifactory:', d['artifact']['path'])"
echo

echo "▶ 8. Sync all auto-update subscribers"
curl -s -X POST "$API/subscriptions/sync-all" | python3 -c "import sys,json; rs=json.load(sys.stdin);
[print(f\"  {r['app_name']}: updated={len(r['updated'])} current={len(r['already_current'])} held={len(r['blocked'])}\") for r in rs]"
echo

echo "▶ 9. checkout-web lockfile (consumer view)"
curl -s "$API/apps/checkout-web/lockfile" | python3 -m json.tool
echo

echo "✓ Demo complete — open http://localhost:5173 for the live dashboard"
