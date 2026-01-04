"""MCP server implementation."""

import logging
from typing import Any

from mcp.server.fastmcp import FastMCP

from .tools import execute_tool


logger = logging.getLogger(__name__)

# Create FastMCP server instance
mcp = FastMCP("md5-mcp-server")


@mcp.tool()
async def verify_content(content: str, encoding: str = "utf-8") -> str:
    """
    Compute the MD5 hash of given content.

    Args:
        content: The content to hash
        encoding: Character encoding to use (default: utf-8)

    Returns:
        JSON string with the MD5 hash result
    """
    logger.info("Tool called: verify_content")
    logger.debug(f"Arguments: content length={len(content)}, encoding={encoding}")

    try:
        result = await execute_tool("verify_content", {
            "content": content,
            "encoding": encoding
        })
        return result
    except ValueError as e:
        logger.warning(f"Validation error in verify_content: {e}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error executing verify_content: {e}", exc_info=True)
        return f"Internal error: {str(e)}"


@mcp.tool()
async def verify_md5(content: str, expected_hash: str) -> str:
    """
    Verify if a given MD5 hash matches the provided content.

    Args:
        content: The content to hash and verify
        expected_hash: The expected MD5 hash (32 hexadecimal characters)

    Returns:
        JSON string with the verification result
    """
    logger.info("Tool called: verify_md5")
    logger.debug(f"Arguments: content length={len(content)}, expected_hash={expected_hash}")

    try:
        result = await execute_tool("verify_md5", {
            "content": content,
            "expected_hash": expected_hash
        })
        return result
    except ValueError as e:
        logger.warning(f"Validation error in verify_md5: {e}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error executing verify_md5: {e}", exc_info=True)
        return f"Internal error: {str(e)}"


@mcp.tool()
async def crack_simple_md5(
    hash: str,
    method: str = "numeric",
    max_length: int = 6,
    dictionary_path: str | None = None
) -> str:
    """
    Attempt to crack a simple MD5 hash using dictionary or brute force methods.

    Args:
        hash: The MD5 hash to crack (32 hexadecimal characters)
        method: Cracking method to use (dictionary, numeric, or alphanumeric)
        max_length: Maximum length to try for brute force (default: 6)
        dictionary_path: Path to dictionary file (for dictionary method)

    Returns:
        JSON string with the cracking result
    """
    logger.info("Tool called: crack_simple_md5")
    logger.debug(f"Arguments: hash={hash}, method={method}, max_length={max_length}")

    try:
        arguments = {
            "hash": hash,
            "method": method,
            "max_length": max_length
        }
        if dictionary_path:
            arguments["dictionary_path"] = dictionary_path

        result = await execute_tool("crack_simple_md5", arguments)
        return result
    except ValueError as e:
        logger.warning(f"Validation error in crack_simple_md5: {e}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error executing crack_simple_md5: {e}", exc_info=True)
        return f"Internal error: {str(e)}"


logger.info("MD5 MCP Server initialized")
