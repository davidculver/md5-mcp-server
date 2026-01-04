"""
Tool for cracking simple MD5 hashes.

This tool attempts to crack MD5 hashes using various methods including
dictionary attacks and brute force approaches.

WARNING: This is for educational/testing purposes only. MD5 is not
cryptographically secure and should not be used for password hashing.
"""

import hashlib
import json
import logging
import time
import string
from itertools import product
from pathlib import Path
from typing import Any, Optional


logger = logging.getLogger(__name__)


# Maximum attempts to prevent excessive computation
MAX_ATTEMPTS = 1_000_000


async def crack_simple_md5_handler(arguments: dict[str, Any]) -> str:
    """
    Attempt to crack a simple MD5 hash.

    Args:
        arguments: Dictionary containing:
            - hash (str): The MD5 hash to crack
            - method (str): Cracking method (dictionary, numeric, alphanumeric)
            - max_length (int, optional): Maximum length for brute force (default: 6)
            - dictionary_path (str, optional): Path to dictionary file

    Returns:
        JSON string with cracking result

    Raises:
        ValueError: If arguments are invalid
    """
    # Extract and validate arguments
    target_hash = arguments.get("hash")
    method = arguments.get("method", "numeric")
    max_length = arguments.get("max_length", 6)
    dictionary_path = arguments.get("dictionary_path")

    if target_hash is None:
        raise ValueError("Missing required argument: hash")

    # Validate hash format
    if not isinstance(target_hash, str) or len(target_hash) != 32:
        raise ValueError("hash must be a 32-character hexadecimal string")

    try:
        int(target_hash, 16)
    except ValueError:
        raise ValueError("hash must contain only hexadecimal characters")

    # Validate method
    valid_methods = ["dictionary", "numeric", "alphanumeric"]
    if method not in valid_methods:
        raise ValueError(f"method must be one of: {', '.join(valid_methods)}")

    # Validate max_length
    if not isinstance(max_length, int) or max_length < 1 or max_length > 8:
        raise ValueError("max_length must be between 1 and 8")

    logger.info(f"Attempting to crack hash: {target_hash} using method: {method}")

    start_time = time.time()
    target_hash_lower = target_hash.lower()

    # Execute the appropriate cracking method
    if method == "dictionary":
        result = await _crack_dictionary(target_hash_lower, dictionary_path)
    elif method == "numeric":
        result = await _crack_numeric(target_hash_lower, max_length)
    elif method == "alphanumeric":
        result = await _crack_alphanumeric(target_hash_lower, max_length)
    else:
        raise ValueError(f"Unsupported method: {method}")

    elapsed_time = time.time() - start_time

    response = {
        "success": result is not None,
        "cracked_value": result,
        "method": method,
        "attempts": result.get("attempts", 0) if isinstance(result, dict) else 0,
        "time_seconds": round(elapsed_time, 3),
        "message": "Successfully cracked!" if result else "Unable to crack hash."
    }

    logger.info(f"Cracking result: {'success' if result else 'failed'} in {elapsed_time:.3f}s")
    return json.dumps(response, indent=2)


async def _crack_dictionary(
    target_hash: str, dictionary_path: Optional[str]
) -> Optional[dict[str, Any]]:
    """
    Attempt to crack hash using a dictionary file.

    Args:
        target_hash: Target MD5 hash (lowercase)
        dictionary_path: Path to dictionary file

    Returns:
        Dict with cracked value and attempts, or None if not found
    """
    if not dictionary_path:
        raise ValueError("dictionary_path is required for dictionary method")

    dict_file = Path(dictionary_path)
    if not dict_file.exists():
        raise ValueError(f"Dictionary file not found: {dictionary_path}")

    logger.debug(f"Using dictionary: {dictionary_path}")

    attempts = 0
    try:
        with open(dict_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if attempts >= MAX_ATTEMPTS:
                    logger.warning(f"Reached maximum attempts: {MAX_ATTEMPTS}")
                    break

                word = line.strip()
                if not word:
                    continue

                attempts += 1
                word_hash = hashlib.md5(word.encode("utf-8")).hexdigest()

                if word_hash == target_hash:
                    return {"value": word, "attempts": attempts}

    except Exception as e:
        raise ValueError(f"Error reading dictionary file: {e}")

    return None


async def _crack_numeric(target_hash: str, max_length: int) -> Optional[dict[str, Any]]:
    """
    Attempt to crack hash using numeric brute force.

    Args:
        target_hash: Target MD5 hash (lowercase)
        max_length: Maximum number length to try

    Returns:
        Dict with cracked value and attempts, or None if not found
    """
    logger.debug(f"Trying numeric brute force up to {max_length} digits")

    attempts = 0
    for length in range(1, max_length + 1):
        for digits in product(string.digits, repeat=length):
            if attempts >= MAX_ATTEMPTS:
                logger.warning(f"Reached maximum attempts: {MAX_ATTEMPTS}")
                return None

            value = "".join(digits)
            attempts += 1

            value_hash = hashlib.md5(value.encode("utf-8")).hexdigest()
            if value_hash == target_hash:
                return {"value": value, "attempts": attempts}

    return None


async def _crack_alphanumeric(
    target_hash: str, max_length: int
) -> Optional[dict[str, Any]]:
    """
    Attempt to crack hash using alphanumeric brute force.

    Args:
        target_hash: Target MD5 hash (lowercase)
        max_length: Maximum string length to try

    Returns:
        Dict with cracked value and attempts, or None if not found
    """
    # Limit alphanumeric to smaller max_length to prevent excessive computation
    if max_length > 5:
        logger.warning(f"Limiting alphanumeric max_length from {max_length} to 5")
        max_length = 5

    logger.debug(f"Trying alphanumeric brute force up to {max_length} characters")

    charset = string.ascii_lowercase + string.digits
    attempts = 0

    for length in range(1, max_length + 1):
        for chars in product(charset, repeat=length):
            if attempts >= MAX_ATTEMPTS:
                logger.warning(f"Reached maximum attempts: {MAX_ATTEMPTS}")
                return None

            value = "".join(chars)
            attempts += 1

            value_hash = hashlib.md5(value.encode("utf-8")).hexdigest()
            if value_hash == target_hash:
                return {"value": value, "attempts": attempts}

    return None
