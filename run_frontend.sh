#!/usr/bin/env bash
set -e
# Build frontend and run API (Unix)
SCRIPT_DIR="$(dirname "${BASH_SOURCE[0]}")"
cd "$SCRIPT_DIR/frontend"
if [ ! -d node_modules ]; then
  echo "Installing npm dependencies..."
  npm install
fi
echo "Building frontend (production)..."
npm run build
cd "$SCRIPT_DIR"
echo "Starting API server..."
python api_app.py