#!/bin/bash

# SmartTransDoc Startup Script

echo "Starting SmartTransDoc..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Checking dependencies..."
pip install -q -r requirements.txt

# Run application
echo "Launching application..."
python main.py
