import hashlib
import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


async def verify_content_handler(args: dict[str, Any]) -> str:
    content = args.get("content")
    encoding = args.get("encoding", "utf-8")

    if content is None:
        raise ValueError("Missing required argument: content")

    if not isinstance(encoding, str):
        raise ValueError("encoding must be a string")

    try:
        content_bytes = content.encode(encoding)
    except LookupError:
        raise ValueError(f"Unknown encoding: {encoding}")

    hash_val = hashlib.md5(content_bytes).hexdigest()

    result = {
        "hash": hash_val,
        "content_length": len(content),
        "byte_length": len(content_bytes),
        "encoding": encoding
    }

    logger.info(f"Generated hash: {hash_val}")
    return json.dumps(result, indent=2)
