import hashlib
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


async def verify_md5_handler(args: dict[str, Any]) -> str:
    content = args.get("content")
    expected = args.get("expected_hash")

    if content is None:
        raise ValueError("Missing required argument: content")
    if expected is None:
        raise ValueError("Missing required argument: expected_hash")

    if not isinstance(expected, str) or len(expected) != 32:
        raise ValueError("expected_hash must be a 32-character hexadecimal string")

    try:
        int(expected, 16)
    except ValueError:
        raise ValueError("expected_hash must contain only hexadecimal characters")

    actual = hashlib.md5(content.encode("utf-8")).hexdigest()
    matches = actual.lower() == expected.lower()

    result = {
        "matches": matches,
        "expected_hash": expected.lower(),
        "actual_hash": actual.lower(),
        "content_length": len(content),
        "message": "Hash matches!" if matches else "Hash does not match."
    }

    logger.info(f"Verification: {matches}")
    return json.dumps(result, indent=2)
