#!/usr/bin/env bash
set -euo pipefail
BASE_URL=${BASE_URL:-http://localhost:8088}

curl -fsS "$BASE_URL/health" | python3 -m json.tool
RESPONSE=$(curl -fsS -X POST "$BASE_URL/api/orders" \
  -H 'Content-Type: application/json' \
  -d '{"customerId":"C-1001","amount":1250.00}')
echo "$RESPONSE" | python3 -m json.tool
ORDER_ID=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])' <<< "$RESPONSE")
curl -fsS "$BASE_URL/api/orders/$ORDER_ID" | python3 -m json.tool
