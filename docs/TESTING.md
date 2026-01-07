# Testing Guide

How to test the MD5 MCP server.

## Setup

```bash
source .venv/bin/activate
pip install -e .
```

## Unit Tests

```bash
pytest tests/test_tools.py -v

# specific tests
pytest tests/test_tools.py::TestVerifyContent -v
pytest tests/test_tools.py::TestVerifyMD5 -v
pytest tests/test_tools.py::TestCrackSimpleMD5 -v

# with coverage
pytest tests/test_tools.py --cov=md5_mcp_server --cov-report=html
open htmlcov/index.html
```

## MCP Inspector

```bash
mcp dev run_server.py
# or
mcp run md5-mcp-server
```

Opens in browser at `http://localhost:5173`.

You can also test via stdio directly:
```bash
md5-mcp-server --log-level DEBUG
# pipe JSON-RPC messages to stdin
```

## Test Cases

### verify_content

Compute MD5 hash of content.

**Basic hash:**
```json
{
  "content": "hello"
}
```

Returns:
```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "content_length": 5,
  "byte_length": 5,
  "encoding": "utf-8"
}
```

**Empty string:**
```json
{
  "content": ""
}
```

Returns `d41d8cd98f00b204e9800998ecf8427e`.

**Custom encoding:**
```json
{
  "content": "hello",
  "encoding": "ascii"
}
```

### verify_md5

Verify if a hash matches content.

**Matching hash:**
```json
{
  "content": "hello",
  "expected_hash": "5d41402abc4b2a76b9719d911017c592"
}
```

Returns `matches: true`.

**Non-matching:**
```json
{
  "content": "hello",
  "expected_hash": "00000000000000000000000000000000"
}
```

Returns `matches: false` with both hashes.

**Case insensitive:**
```json
{
  "content": "hello",
  "expected_hash": "5D41402ABC4B2A76B9719D911017C592"
}
```

Uppercase hash still matches.

### crack_simple_md5

Try to crack MD5 hashes.

**Numeric brute force:**
```json
{
  "hash": "202cb962ac59075b964b07152d234b70",
  "method": "numeric",
  "max_length": 3
}
```

Cracks to "123" after 123 attempts.

**Alphanumeric:**
```json
{
  "hash": "c81e728d9d4c2f636f067f89cc14862c",
  "method": "alphanumeric",
  "max_length": 2
}
```

**Dictionary attack** (needs `tests/test_dictionary.txt`):

```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "method": "dictionary",
  "dictionary_path": "tests/test_dictionary.txt"
}
```

Finds "hello" if it's in the dictionary.

**Failed attempt:**
```json
{
  "hash": "00000000000000000000000000000000",
  "method": "numeric",
  "max_length": 3
}
```

Returns `success: false`.

## Known test hashes

| Plaintext | MD5 Hash |
|-----------|----------|
| "" (empty) | `d41d8cd98f00b204e9800998ecf8427e` |
| "hello" | `5d41402abc4b2a76b9719d911017c592` |
| "world" | `7d793037a0760186574b0282f2f435e7` |
| "password" | `5f4dcc3b5aa765d61d8327deb882cf99` |
| "123" | `202cb962ac59075b964b07152d234b70` |
| "test" | `098f6bcd4621d373cade4e832627b4f6` |
| "admin" | `21232f297a57a5a743894a0e4a801fc3` |

## Error cases

Invalid hash format, missing args, invalid method - all should return descriptive error messages.

## Watch mode

```bash
pytest-watch tests/
# or
pytest tests/ --looponfail
```

## Troubleshooting

Server won't start? Check venv is activated, run `pip show md5-mcp-server`.

Tests failing? Install dev deps with `pip install -e .[dev]`, check Python version (needs 3.10+), maybe clear pytest cache.

Inspector won't connect? Check firewall, try `--log-level DEBUG`.
