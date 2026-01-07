import logging
from typing import Any, Callable, Awaitable

from .verify_md5 import verify_md5_handler
from .verify_content import verify_content_handler
from .crack_simple_md5 import crack_simple_md5_handler

logger = logging.getLogger(__name__)

TOOL_HANDLERS: dict[str, Callable[[dict[str, Any]], Awaitable[str]]] = {
    "verify_md5": verify_md5_handler,
    "verify_content": verify_content_handler,
    "crack_simple_md5": crack_simple_md5_handler,
}


def register_tools():
    logger.info(f"Registered {len(TOOL_HANDLERS)} tools")
    for name in TOOL_HANDLERS:
        logger.debug(f"  - {name}")


async def execute_tool(name: str, args: dict[str, Any]) -> str:
    if name not in TOOL_HANDLERS:
        raise ValueError(f"Unknown tool: {name}")

    handler = TOOL_HANDLERS[name]
    logger.debug(f"Executing: {name}")

    return await handler(args)


__all__ = ["register_tools", "execute_tool", "TOOL_HANDLERS"]
