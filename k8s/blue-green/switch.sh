#!/usr/bin/env bash
set -euo pipefail
TARGET=${1:-green}
kubectl -n orderpulse patch service order-service-progressive \
  -p "{\"spec\":{\"selector\":{\"app\":\"order-service\",\"version\":\"${TARGET}\"}}}"
kubectl -n orderpulse get endpoints order-service-progressive
