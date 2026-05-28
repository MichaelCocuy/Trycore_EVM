#!/usr/bin/env bash
# Runs the full SonarQube quality check end-to-end:
#   1. Brings up the `sonarqube` service if it isn't already running.
#   2. Generates the backend coverage XML (98% on v1.0.1).
#   3. Normalizes the <source> path so SonarQube matches files in sonar.sources.
#   4. Runs sonar-scanner with a fresh global analysis token.
#   5. Prints the resulting Quality Gate status and coverage.
#
# Requires: docker, curl, python3. Assumes the default admin password is `adminadmin`
# (set during the initial Task 2.8 setup). Edit ADMIN_PASS below if you changed it.

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO_ROOT"

ADMIN_USER="admin"
ADMIN_PASS="${SONAR_ADMIN_PASS:-adminadmin}"
PROJECT_KEY="trycore-evm"
SONAR_URL="http://localhost:9000"

echo "==> Ensuring SonarQube is up..."
docker compose --profile quality up -d sonarqube >/dev/null
for _ in $(seq 1 30); do
  if curl -sf "$SONAR_URL/api/system/status" | grep -q '"status":"UP"'; then
    echo "    SonarQube is UP"
    break
  fi
  sleep 5
done

echo "==> Generating backend coverage..."
docker compose run --rm \
  -v "$REPO_ROOT/api:/host_api" \
  api sh -c "pytest --cov=app --cov-report=xml:/host_api/coverage.xml -q" \
  | tail -3

# coverage.py with relative_files=true still writes the rootdir-based <source>;
# patch it so Sonar can match against sonar.sources=api/app.
sed -i 's|<source>/app/app</source>|<source>api/app</source>|' api/coverage.xml
sed -i 's|<source>/app</source>|<source>api</source>|' api/coverage.xml

echo "==> Generating fresh global analysis token..."
TOKEN_RESP=$(curl -sS -u "$ADMIN_USER:$ADMIN_PASS" \
  -X POST "$SONAR_URL/api/user_tokens/generate?name=scan-$(date +%s)&type=GLOBAL_ANALYSIS_TOKEN")
SONAR_TOKEN=$(echo "$TOKEN_RESP" | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")
export SONAR_TOKEN

echo "==> Running sonar-scanner..."
docker compose --profile quality run --rm sonar-scanner | tail -5

echo "==> Waiting for SonarQube to ingest the report..."
sleep 8

echo "==> Quality Gate status:"
curl -sS -u "$ADMIN_USER:$ADMIN_PASS" \
  "$SONAR_URL/api/qualitygates/project_status?projectKey=$PROJECT_KEY" \
  | python3 -m json.tool

echo "==> Coverage metrics:"
curl -sS -u "$ADMIN_USER:$ADMIN_PASS" \
  "$SONAR_URL/api/measures/component?component=$PROJECT_KEY&metricKeys=coverage,line_coverage,branch_coverage,uncovered_lines" \
  | python3 -m json.tool

echo ""
echo "Dashboard: $SONAR_URL/dashboard?id=$PROJECT_KEY"
