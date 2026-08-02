#!/usr/bin/env bash
API=http://localhost:8080/api/orders
ID=${1:?usage: ./scripts/prove-persistence.sh <order-id>}

echo "=== 1. App is running — fetch the order ==="
curl -s "$API/$ID"; echo; echo

echo "=== 2. Killing the app ==="
kill $(lsof -ti :8080) 2>/dev/null
sleep 3
curl -s "$API/$ID" || echo "  -> connection refused: the app is gone"
echo

echo "=== 3. Restarting the app ==="
(cd java-order-service && mvn -q spring-boot:run > /tmp/op-app.log 2>&1 &)
until curl -sf http://localhost:8080/actuator/health > /dev/null 2>&1; do
  sleep 2
done
echo "  -> app is back up"; echo

echo "=== 4. Same order, after a full restart ==="
curl -s "$API/$ID"; echo
