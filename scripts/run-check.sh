#!/usr/bin/env bash
set -euo pipefail

: "${CHECK_URL:?CHECK_URL is required}"
MIN_SCORE="${MIN_SCORE:-0}"

echo "Running geo-optimizer analyze against ${CHECK_URL} ..."

JSON_OUT="$(mktemp)"
if ! geo-optimizer analyze "${CHECK_URL}" --json > "${JSON_OUT}"; then
  echo "::error title=Causabi GEO Optimizer::Failed to crawl ${CHECK_URL} (see logs above)."
  cat "${JSON_OUT}" || true
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "${SCRIPT_DIR}/report.py" "${JSON_OUT}" "${CHECK_URL}" "${MIN_SCORE}"
