"""
Tool for computing MD5 hashes of content.

This tool generates the MD5 hash of provided content with support
for different character encodings.
"""

import hashlib
import json
import logging
from typing import Any


logger = logging.getLogger(__name__)


async def verify_content_handler(arguments: dict[str, Any]) -> str:
    """
    Compute the MD5 hash of given content.

    Args:
        arguments: Dictionary containing:
            - content (str): The content to hash
            - encoding (str, optional): Character encoding (default: utf-8)

    Returns:
        JSON string with hash result

    Raises:
        ValueError: If arguments are invalid
    """
    # Extract and validate arguments
    content = arguments.get("content")
    encoding = arguments.get("encoding", "utf-8")

    if content is None:
        raise ValueError("Missing required argument: content")

    if not isinstance(encoding, str):
        raise ValueError("encoding must be a string")

    logger.debug(f"Computing MD5 hash with encoding: {encoding}")

    # Validate encoding
    try:
        content_bytes = content.encode(encoding)
    except LookupError:
        raise ValueError(f"Unknown encoding: {encoding}")
    except Exception as e:
        raise ValueError(f"Error encoding content: {e}")

    # Compute MD5 hash
    md5_hash = hashlib.md5(content_bytes).hexdigest()

    result = {
        "hash": md5_hash,
        "content_length": len(content),
        "byte_length": len(content_bytes),
        "encoding": encoding
    }

    logger.info(f"Generated MD5 hash: {md5_hash}")
    return json.dumps(result, indent=2)
