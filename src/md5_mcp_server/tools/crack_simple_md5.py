import hashlib
import json
import logging
import time
import string
from itertools import product
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 1_000_000


async def crack_simple_md5_handler(args: dict[str, Any]) -> str:
    target = args.get("hash")
    method = args.get("method", "numeric")
    max_len = args.get("max_length", 6)
    dict_path = args.get("dictionary_path")

    if target is None:
        raise ValueError("Missing required argument: hash")

    if not isinstance(target, str) or len(target) != 32:
        raise ValueError("hash must be a 32-character hexadecimal string")

    try:
        int(target, 16)
    except ValueError:
        raise ValueError("hash must contain only hexadecimal characters")

    valid_methods = ["dictionary", "numeric", "alphanumeric"]
    if method not in valid_methods:
        raise ValueError(f"method must be one of: {', '.join(valid_methods)}")

    if not isinstance(max_len, int) or max_len < 1 or max_len > 8:
        raise ValueError("max_length must be between 1 and 8")

    logger.info(f"Cracking {target} with {method}")

    start = time.time()
    target = target.lower()

    if method == "dictionary":
        result = await _crack_dictionary(target, dict_path)
    elif method == "numeric":
        result = await _crack_numeric(target, max_len)
    else:
        result = await _crack_alphanumeric(target, max_len)

    elapsed = time.time() - start

    response = {
        "success": result is not None,
        "cracked_value": result,
        "method": method,
        "attempts": result.get("attempts", 0) if isinstance(result, dict) else 0,
        "time_seconds": round(elapsed, 3),
        "message": "Successfully cracked!" if result else "Unable to crack hash."
    }

    logger.info(f"Result: {'success' if result else 'failed'} in {elapsed:.3f}s")
    return json.dumps(response, indent=2)


async def _crack_dictionary(target: str, path: Optional[str]) -> Optional[dict[str, Any]]:
    if not path:
        raise ValueError("dictionary_path is required for dictionary method")

    dict_file = Path(path)
    if not dict_file.exists():
        raise ValueError(f"Dictionary file not found: {path}")

    attempts = 0
    with open(dict_file, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if attempts >= MAX_ATTEMPTS:
                logger.warning(f"Hit max attempts: {MAX_ATTEMPTS}")
                break

            word = line.strip()
            if not word:
                continue

            attempts += 1
            if hashlib.md5(word.encode("utf-8")).hexdigest() == target:
                return {"value": word, "attempts": attempts}

    return None


async def _crack_numeric(target: str, max_len: int) -> Optional[dict[str, Any]]:
    attempts = 0
    for length in range(1, max_len + 1):
        for digits in product(string.digits, repeat=length):
            if attempts >= MAX_ATTEMPTS:
                return None

            val = "".join(digits)
            attempts += 1

            if hashlib.md5(val.encode("utf-8")).hexdigest() == target:
                return {"value": val, "attempts": attempts}

    return None


async def _crack_alphanumeric(target: str, max_len: int) -> Optional[dict[str, Any]]:
    if max_len > 5:
        logger.warning(f"Capping alphanumeric from {max_len} to 5")
        max_len = 5

    charset = string.ascii_lowercase + string.digits
    attempts = 0

    for length in range(1, max_len + 1):
        for chars in product(charset, repeat=length):
            if attempts >= MAX_ATTEMPTS:
                return None

            val = "".join(chars)
            attempts += 1

            if hashlib.md5(val.encode("utf-8")).hexdigest() == target:
                return {"value": val, "attempts": attempts}

    return None
