#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2
.venv/bin/python -m app.release_check
.venv/bin/python -m unittest discover -s tests -v
