#!/bin/bash
# Launch MCP Inspector for testing MD5 MCP Server

set -e

echo "MD5 MCP Inspector Setup"
echo ""

# Check npx
if ! command -v npx &> /dev/null; then
    echo "Error: npx not installed (requires Node.js)"
    echo "Install from: https://nodejs.org/"
    exit 1
fi

# Select deployment
echo "Select deployment to test:"
echo ""
echo "1) Local (virtual environment)"
echo "2) Docker container"
echo ""
read -p "Choice (1 or 2): " -r CHOICE
echo ""

case $CHOICE in
    1)
        echo "Local deployment selected"
        echo ""

        if [ ! -d ".venv" ]; then
            echo "Error: .venv not found"
            echo "Run: ./setup.sh"
            exit 1
        fi

        if [ ! -f ".venv/bin/md5-mcp-server" ]; then
            echo "Error: md5-mcp-server not installed"
            echo "Run: pip install -e ."
            exit 1
        fi

        COMMAND="$PWD/.venv/bin/md5-mcp-server"
        ARGUMENTS=""
        echo "Configuration:"
        echo "  Command: $COMMAND"
        echo "  Arguments: (none)"
        ;;

    2)
        echo "Docker deployment selected"
        echo ""

        if ! docker images | grep -q md5-mcp-server; then
            echo "Error: md5-mcp-server image not found"
            echo "Run: docker build -t md5-mcp-server ."
            exit 1
        fi

        COMMAND="docker"
        ARGUMENTS="run -i --rm md5-mcp-server"
        echo "Configuration:"
        echo "  Command: $COMMAND"
        echo "  Arguments: $ARGUMENTS"
        ;;

    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

echo ""
echo "Launching MCP Inspector..."
echo ""
echo "In the Inspector UI, enter:"
echo "  Command: $COMMAND"
if [ -n "$ARGUMENTS" ]; then
    echo "  Arguments: $ARGUMENTS"
fi
echo ""
echo "Test cases:"
echo "  verify_content:   {\"content\": \"hello\"}"
echo "  verify_md5:       {\"content\": \"hello\", \"expected_hash\": \"5d41402abc4b2a76b9719d911017c592\"}"
echo "  crack_simple_md5: {\"hash\": \"202cb962ac59075b964b07152d234b70\", \"method\": \"numeric\", \"max_length\": 3}"
echo ""
read -p "Press Enter to launch..." -s

echo ""
npx @modelcontextprotocol/inspector

echo ""
echo "Inspector closed"
echo ""
