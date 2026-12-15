#!/usr/bin/env bash
set -euo pipefail
BASE_URL="${1:-http://localhost}"
curl -fsS "${BASE_URL}/openapi.json" | head -c 300
echo ""
curl -i -s -X POST "${BASE_URL}/recognize" -F "qr_code=TEST-123" || true
