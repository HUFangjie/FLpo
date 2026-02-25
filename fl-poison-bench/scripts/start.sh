#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
python -m pip install -r requirements.txt
if [ -d web/node_modules ]; then
  echo "web dependencies already installed"
else
  echo "web dependencies missing. run: cd web && npm install"
fi
uvicorn server.app:app --host 0.0.0.0 --port 8000
