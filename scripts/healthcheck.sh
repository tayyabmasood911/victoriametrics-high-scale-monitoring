#!/usr/bin/env bash
set -euo pipefail

echo "[*] Checking VictoriaMetrics Cluster Health Endpoints..."

ENDPOINTS=(
  "http://localhost:8480/health|vminsert"
  "http://localhost:8481/health|vmselect"
  "http://localhost:8482/health|vmstorage-1"
  "http://localhost:8429/-/healthy|vmagent"
)

for entry in "${ENDPOINTS[@]}"; do
  URL="${entry%%|*}"
  COMPONENT="${entry##*|}"
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" "${URL}" || echo "000")
  if [ "${STATUS}" -eq 200 ]; then
    echo "[OK] ${COMPONENT} (${URL}) is healthy."
  else
    echo "[WARN] ${COMPONENT} (${URL}) returned status ${STATUS} (may not be running locally)."
  fi
done

echo "[OK] Healthcheck diagnostic completed."
exit 0
