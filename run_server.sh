#!/bin/bash
# Quick start script for ImageLayerRender

echo "=========================================="
echo "ImageLayerRender - Starting Server"
echo "=========================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Generate assets if they don't exist
if [ ! -f "assets/bg.png" ]; then
    echo "Generating sample assets..."
    python create_sample_assets.py
fi

# Start the server
echo ""
echo "Starting FastAPI server..."
echo "API will be available at: http://localhost:8000"
echo "API docs at: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=========================================="
echo ""

python main.py
