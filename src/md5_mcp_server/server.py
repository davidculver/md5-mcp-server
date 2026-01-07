import logging
from mcp.server.fastmcp import FastMCP
from .tools import execute_tool

logger = logging.getLogger(__name__)
mcp = FastMCP("md5-mcp-server")


@mcp.tool()
async def verify_content(content: str, encoding: str = "utf-8") -> str:
    """Compute MD5 hash of content."""
    logger.info("verify_content called")
    logger.debug(f"content_len={len(content)}, encoding={encoding}")

    try:
        return await execute_tool("verify_content", {"content": content, "encoding": encoding})
    except ValueError as e:
        logger.warning(f"Validation error: {e}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return f"Internal error: {str(e)}"


@mcp.tool()
async def verify_md5(content: str, expected_hash: str) -> str:
    """Verify if hash matches content."""
    logger.info("verify_md5 called")

    try:
        return await execute_tool("verify_md5", {"content": content, "expected_hash": expected_hash})
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return f"Internal error: {str(e)}"


@mcp.tool()
async def crack_simple_md5(
    hash: str,
    method: str = "numeric",
    max_length: int = 6,
    dictionary_path: str | None = None
) -> str:
    """Try to crack an MD5 hash."""
    logger.info("crack_simple_md5 called")

    try:
        args = {"hash": hash, "method": method, "max_length": max_length}
        if dictionary_path:
            args["dictionary_path"] = dictionary_path

        return await execute_tool("crack_simple_md5", args)
    except ValueError as e:
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return f"Internal error: {str(e)}"
