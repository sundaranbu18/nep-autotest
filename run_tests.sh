#!/usr/bin/env bash
# Run the NEP Liftoff E2E suite in Google Chrome.
#
#   ./run_tests.sh                 every scenario, visible Chrome windows
#   ./run_tests.sh --safe          skip scenarios that change dev data
#   ./run_tests.sh --background    no visible windows (faster)
#   ./run_tests.sh -m buyers       any extra pytest options are passed through
#
# Results: reports/junit.xml, reports/allure-results (open with: make report),
# and traces/videos of failed tests under reports/test-results.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -x .venv/bin/python ]; then
  echo "First run: setting up the virtual environment..."
  python3 -m venv .venv
  .venv/bin/python -m pip install -q -U pip
  .venv/bin/python -m pip install -q -r requirements.txt
fi
[ -f .env ] || cp .env.example .env

export NEP_BROWSER_CHANNEL=chrome
export NEP_HEADED=true
export NEP_ALLOW_DESTRUCTIVE=true
WORKERS=2

args=()
for arg in "$@"; do
  case "$arg" in
    --safe)       export NEP_ALLOW_DESTRUCTIVE=false ;;
    --background) export NEP_HEADED=false; WORKERS=4 ;;
    *)            args+=("$arg") ;;
  esac
done

exec .venv/bin/python -m pytest -n "$WORKERS" "${args[@]+"${args[@]}"}"
