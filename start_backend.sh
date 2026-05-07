#!/bin/bash
# Script to permanently resolve directory issues when starting the backend

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Go to the exact backend directory regardless of where you call this script from
cd "$DIR/backend"

# Activate the virtual environment
source "$DIR/.venv/bin/activate"

# Run Uvicorn
echo "Starting FastAPI Backend..."
uvicorn main:app --reload
