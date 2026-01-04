"""
Tool implementations for MD5 MCP Server.

This module provides the registry and execution logic for all MCP tools.
"""

import json
import logging
from typing import Any, Callable, Awaitable

from .verify_md5 import verify_md5_handler
from .verify_content import verify_content_handler
from .crack_simple_md5 import crack_simple_md5_handler


logger = logging.getLogger(__name__)


# Tool registry mapping tool names to their handler functions
TOOL_HANDLERS: dict[str, Callable[[dict[str, Any]], Awaitable[str]]] = {
    "verify_md5": verify_md5_handler,
    "verify_content": verify_content_handler,
    "crack_simple_md5": crack_simple_md5_handler,
}


def register_tools() -> None:
    """
    Register all available tools.

    This function is called during server initialization to set up all tools.
    Currently, tools are statically registered in TOOL_HANDLERS.
    """
    logger.info(f"Registered {len(TOOL_HANDLERS)} tools")
    for tool_name in TOOL_HANDLERS:
        logger.debug(f"  - {tool_name}")


async def execute_tool(name: str, arguments: dict[str, Any]) -> str:
    """
    Execute a tool by name with the given arguments.

    Args:
        name: Name of the tool to execute
        arguments: Tool-specific arguments

    Returns:
        JSON string containing the tool result

    Raises:
        ValueError: If the tool name is not recognized
    """
    if name not in TOOL_HANDLERS:
        raise ValueError(f"Unknown tool: {name}")

    handler = TOOL_HANDLERS[name]
    logger.debug(f"Executing tool: {name}")

    try:
        result = await handler(arguments)
        return result
    except Exception as e:
        logger.error(f"Error in {name}: {e}", exc_info=True)
        raise


__all__ = ["register_tools", "execute_tool", "TOOL_HANDLERS"]
