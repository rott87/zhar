#!/bin/bash
# Setup script for ЖАР Playground

set -e

echo "🚀 Setting up ЖАР Playground..."

# Navigate to playground directory
cd "$(dirname "$0")/../playground_v3"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10+."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Setup complete!"
echo ""
echo "To run the playground:"
echo "  cd playground_v3"
echo "  source venv/bin/activate  # Linux/Mac"
echo "  # venv\\Scripts\\activate   # Windows"
echo "  python server.py"
echo ""
echo "Then open: http://localhost:8080"

