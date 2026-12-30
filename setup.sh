#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  py=python3
  for candidate in python3.12 python3.11 python3.13 python3.10; do
    if command -v "$candidate" >/dev/null; then py="$candidate"; break; fi
  done
  "$py" -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-core.txt 'spacy>=3.8,<3.9' models/en_core_web_sm-3.8.0-py3-none-any.whl
python -c 'import spacy; spacy.load("en_core_web_sm")'
echo "Core ready. Installing semantic search and transformer comparison."
if ! bash models.sh; then
  echo "Partial setup. Core ready. Retry with bash models.sh when online."
  exit 2
fi
echo "Setup complete. Run bash start.sh"
