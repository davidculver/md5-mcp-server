import re
from typing import Any

MD5_HASH_PATTERN = re.compile(r"^[a-fA-F0-9]{32}$")


def validate_md5_hash(hash_val: Any) -> str:
    if not isinstance(hash_val, str):
        raise ValueError("MD5 hash must be a string")

    if not MD5_HASH_PATTERN.match(hash_val):
        raise ValueError("MD5 hash must be 32 hex characters")

    return hash_val.lower()


def validate_encoding(enc: str) -> str:
    try:
        "".encode(enc)
        return enc
    except LookupError:
        raise ValueError(f"Unsupported encoding: {enc}")


def validate_int(val: Any, name: str, min_val: int = 1, max_val: int = None) -> int:
    if not isinstance(val, int):
        raise ValueError(f"{name} must be an integer")
    if val < min_val:
        raise ValueError(f"{name} must be at least {min_val}")
    if max_val and val > max_val:
        raise ValueError(f"{name} must be at most {max_val}")
    return val


def format_result(success: bool, data: dict[str, Any], msg: str = None) -> dict[str, Any]:
    result = {"success": success, **data}
    if msg:
        result["message"] = msg
    return result
