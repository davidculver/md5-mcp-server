"""
Utility functions for MD5 MCP Server.

This module provides common validation and helper functions used across tools.
"""

import re
from typing import Any


# Regex pattern for validating MD5 hashes (32 hex characters)
MD5_HASH_PATTERN = re.compile(r"^[a-fA-F0-9]{32}$")


def validate_md5_hash(hash_value: Any) -> str:
    """
    Validate that a value is a properly formatted MD5 hash.

    Args:
        hash_value: Value to validate

    Returns:
        Normalized (lowercase) MD5 hash string

    Raises:
        ValueError: If the hash is not valid
    """
    if not isinstance(hash_value, str):
        raise ValueError("MD5 hash must be a string")

    if not MD5_HASH_PATTERN.match(hash_value):
        raise ValueError(
            "MD5 hash must be exactly 32 hexadecimal characters "
            "(0-9, a-f, A-F)"
        )

    return hash_value.lower()


def validate_encoding(encoding: str) -> str:
    """
    Validate that an encoding name is supported by Python.

    Args:
        encoding: Encoding name to validate

    Returns:
        The validated encoding name

    Raises:
        ValueError: If the encoding is not supported
    """
    try:
        # Try encoding an empty string to check if encoding is valid
        "".encode(encoding)
        return encoding
    except LookupError:
        raise ValueError(f"Unsupported encoding: {encoding}")


def validate_positive_integer(value: Any, name: str, min_val: int = 1, max_val: int = None) -> int:
    """
    Validate that a value is a positive integer within bounds.

    Args:
        value: Value to validate
        name: Parameter name (for error messages)
        min_val: Minimum allowed value
        max_val: Maximum allowed value (optional)

    Returns:
        The validated integer

    Raises:
        ValueError: If the value is not valid
    """
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")

    if value < min_val:
        raise ValueError(f"{name} must be at least {min_val}")

    if max_val is not None and value > max_val:
        raise ValueError(f"{name} must be at most {max_val}")

    return value


def format_result(success: bool, data: dict[str, Any], message: str = None) -> dict[str, Any]:
    """
    Format a tool result in a consistent structure.

    Args:
        success: Whether the operation was successful
        data: Result data
        message: Optional message

    Returns:
        Formatted result dictionary
    """
    result = {
        "success": success,
        **data
    }

    if message:
        result["message"] = message

    return result
