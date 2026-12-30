#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -f .venv/bin/python ]; then echo 'Run ./setup.sh first'; exit 1; fi
export HF_HUB_OFFLINE=${HF_HUB_OFFLINE:-1}
.venv/bin/python run.py
