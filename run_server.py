#!/usr/bin/env python3
"""
Runner script for MCP Inspector testing.

This script can be used with: mcp dev run_server.py
"""

from md5_mcp_server.server import mcp

# Expose the FastMCP server for MCP Inspector
# Using standard name 'mcp' as required by MCP Inspector

if __name__ == "__main__":
    # Run the server when executed directly
    mcp.run()
