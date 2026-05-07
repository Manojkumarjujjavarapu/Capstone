#!/bin/bash
# Script to permanently resolve directory issues when starting the frontend

# Get the directory where this script is located
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Go to the exact frontend directory
cd "$DIR/frontend"

# Run NPM
echo "Starting React Frontend..."
npm run dev
