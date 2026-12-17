#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
exec python3 -B -m unittest discover -s "$root/tests" -p 'test_*_workflow.py' "$@"
