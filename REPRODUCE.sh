#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2
for module in discussion_evidence release_check audit compare_audit; do
  .venv/bin/python -m "app.$module"
done
