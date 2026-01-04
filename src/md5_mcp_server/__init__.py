"""
MD5 MCP Server

A Model Context Protocol (MCP) server providing MD5 hashing tools including:
- verify_md5: Verify MD5 hashes against content
- verify_content: Compute MD5 hashes of content
- crack_simple_md5: Attempt to crack simple MD5 hashes

This package is for educational and testing purposes.
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__license__ = "MIT"

from .server import mcp

__all__ = ["mcp", "__version__"]
