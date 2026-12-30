#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
source .venv/bin/activate
export HF_HUB_DISABLE_XET=1 HF_HUB_DOWNLOAD_TIMEOUT=180
if [[ "$(uname)" == "Linux" ]]; then python -m pip install "torch>=2.6,<3" --index-url https://download.pytorch.org/whl/cpu; fi
python -m pip install -r requirements.txt
python setup_models.py
