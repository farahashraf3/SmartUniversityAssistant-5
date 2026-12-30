#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ] || ! .venv/bin/python -c 'from app.discussion_app import app; from app.preprocessing import nlp_model; assert nlp_model()' ; then
  bash setup.sh || { code=$?; if [ "$code" != 2 ]; then exit "$code"; fi; }
fi
bash start.sh
