#!/bin/bash

# Script to launch MCP Inspector for testing md5-mcp-server

set -e

echo "Starting MCP Inspector for md5-mcp-server..."
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Please run ./setup.sh first to set up the development environment."
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate

# Check if mcp-cli is installed
if ! command -v mcp &> /dev/null; then
    echo "Error: mcp-cli not found!"
    echo "Installing mcp-cli..."
    pip install mcp-cli
fi

# Check if run_server.py exists
if [ ! -f "run_server.py" ]; then
    echo "Error: run_server.py not found!"
    exit 1
fi

echo ""
echo "Launching MCP Inspector..."
echo "You can now test the following tools:"
echo "  - verify_content: Compute MD5 hash of content"
echo "  - verify_md5: Verify if a hash matches content"
echo "  - crack_simple_md5: Attempt to crack simple MD5 hashes"
echo ""
echo "Press Ctrl+C to exit"
echo ""

# Launch MCP Inspector
mcp dev run_server.py
