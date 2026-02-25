#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
(uvicorn server.app:app --reload --port 8000) &
cd web
npm install
npm run dev
