#!/usr/bin/env bash
set -e

echo "☁️  Cloud Infrastructure Monitoring Platform — Installer"
echo "==========================================================="

# Check Python version
PYTHON=$(command -v python3 || command -v python)
if [ -z "$PYTHON" ]; then
    echo "❌ Python 3.10+ is required but not found."
    exit 1
fi

PY_VERSION=$($PYTHON -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "✓ Python $PY_VERSION found"

# Create venv
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment..."
    $PYTHON -m venv venv
fi

source venv/bin/activate

# Install dependencies
echo "→ Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# Install CLI
echo "→ Installing cimp CLI..."
pip install -e . -q

# Copy example config if not present
if [ ! -f "config/config.yaml" ]; then
    cp config/config.example.yaml config/config.yaml
    echo "→ Created config/config.yaml from example — please edit it!"
fi

# Copy .env if not present
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "→ Created .env from example — please fill in your secrets!"
fi

echo ""
echo "✅ Installation complete!"
echo "   Activate venv:  source venv/bin/activate"
echo "   Run CLI:        cimp --help"
