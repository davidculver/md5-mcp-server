#!/usr/bin/env python3
"""
Wrapper script to run md5-mcp-server in Docker for MCP Inspector.
This script forwards stdin/stdout between the Docker container and MCP Inspector.
"""
import subprocess
import sys

def main():
    """Run the Docker container with stdio forwarding."""
    # Run docker with interactive mode to keep stdin open
    cmd = [
        "docker", "run",
        "-i",  # Keep stdin open
        "--rm",  # Remove container when it exits
        "md5-mcp-server"
    ]

    # Forward all args to the container
    if len(sys.argv) > 1:
        cmd.extend(sys.argv[1:])

    # Run the container with stdin/stdout/stderr forwarding
    try:
        subprocess.run(cmd, check=False)
    except KeyboardInterrupt:
        sys.exit(0)

if __name__ == "__main__":
    main()
