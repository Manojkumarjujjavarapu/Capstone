#!/bin/bash
# Unified Start Script for ShopNex
# This script starts both the Backend and Frontend simultaneously without errors.

# 1. Get the absolute path to this project folder
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "========================================="
echo "🚀 Booting up the ShopNex AI System..."
echo "========================================="

# 2. Start the Backend in the background
echo "-> Starting FastAPI Backend..."
cd "$DIR/backend"
source ../.venv/bin/activate
uvicorn main:app --reload --port 8000 &
BACKEND_PID=$!

# Give the backend a second to boot up
sleep 2

# 3. Start the Frontend in the foreground
echo "-> Starting React Frontend..."
cd "$DIR/frontend"
npm run dev

# 4. Cleanup: If you press Ctrl+C to stop the frontend, this will cleanly shut down the backend too.
kill $BACKEND_PID
echo "ShopNex System safely shut down."
