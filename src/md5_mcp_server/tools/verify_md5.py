"""
Tool for verifying MD5 hashes against content.

This tool computes the MD5 hash of provided content and compares it
to an expected hash value.
"""

import hashlib
import json
import logging
from typing import Any


logger = logging.getLogger(__name__)


async def verify_md5_handler(arguments: dict[str, Any]) -> str:
    """
    Verify if a given MD5 hash matches the provided content.

    Args:
        arguments: Dictionary containing:
            - content (str): The content to hash
            - expected_hash (str): The expected MD5 hash

    Returns:
        JSON string with verification result

    Raises:
        ValueError: If arguments are invalid
    """
    # Extract and validate arguments
    content = arguments.get("content")
    expected_hash = arguments.get("expected_hash")

    if content is None:
        raise ValueError("Missing required argument: content")
    if expected_hash is None:
        raise ValueError("Missing required argument: expected_hash")

    # Validate expected_hash format (32 hex characters)
    if not isinstance(expected_hash, str) or len(expected_hash) != 32:
        raise ValueError("expected_hash must be a 32-character hexadecimal string")

    try:
        int(expected_hash, 16)
    except ValueError:
        raise ValueError("expected_hash must contain only hexadecimal characters")

    logger.debug(f"Verifying content against hash: {expected_hash}")

    # Compute MD5 hash of content
    content_bytes = content.encode("utf-8")
    actual_hash = hashlib.md5(content_bytes).hexdigest()

    # Compare hashes (case-insensitive)
    matches = actual_hash.lower() == expected_hash.lower()

    result = {
        "matches": matches,
        "expected_hash": expected_hash.lower(),
        "actual_hash": actual_hash.lower(),
        "content_length": len(content),
        "message": "Hash matches!" if matches else "Hash does not match."
    }

    logger.info(f"Verification result: {matches}")
    return json.dumps(result, indent=2)
