#!/usr/bin/env bash
API=http://localhost:8080/api/orders
H='Content-Type: application/json'

echo "--- 1. Normal order (expect 201) ---"
curl -i -X POST $API -H "$H" -d '{"customerId":"C-1001","amount":1250}'

echo; echo "--- 2. Bad input (expect 400) ---"
curl -i -X POST $API -H "$H" -d '{"customerId":"C-1001","amount":0}'

echo; echo "--- 3. Over the lab limit (expect 422) ---"
curl -i -X POST $API -H "$H" -d '{"customerId":"C-1001","amount":75000}'
echo
