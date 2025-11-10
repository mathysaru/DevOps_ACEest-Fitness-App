#!/bin/bash
# Usage: ./bluegreen-svc-patch.sh blue|green
NS=aceest
TARGET=$1
if [ "$TARGET" != "blue" ] && [ "$TARGET" != "green" ]; then
  echo "Usage: $0 blue|green"
  exit 1
fi
kubectl -n ${NS} patch svc aceest-service -p "{\"spec\":{\"selector\":{\"app\":\"aceest\",\"color\":\"${TARGET}\"}}}"
