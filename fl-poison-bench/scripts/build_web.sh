#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../web"
npm install
npm run build
cd ..
rm -rf server/static/*
cp -r web/dist/* server/static/
