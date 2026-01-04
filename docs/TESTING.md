# Testing Guide for MD5 MCP Server

This guide covers testing the MD5 MCP Server using both automated unit tests and the MCP Inspector.

## Prerequisites

Make sure you have installed the package and dependencies:

```bash
# Activate virtual environment
source .venv/bin/activate

# Install in editable mode
pip install -e .
```

## Automated Unit Tests

### Running All Tests

Run the complete test suite:

```bash
pytest tests/test_tools.py -v
```

### Running Specific Test Classes

```bash
# Test verify_content tool only
pytest tests/test_tools.py::TestVerifyContent -v

# Test verify_md5 tool only
pytest tests/test_tools.py::TestVerifyMD5 -v

# Test crack_simple_md5 tool only
pytest tests/test_tools.py::TestCrackSimpleMD5 -v
```

### Running with Coverage

```bash
pytest tests/test_tools.py --cov=md5_mcp_server --cov-report=html
```

View coverage report:
```bash
open htmlcov/index.html
```

## Testing with MCP Inspector

The MCP Inspector provides an interactive UI for testing MCP servers.

### Starting MCP Inspector

```bash
# Method 1: Using the runner script
mcp dev run_server.py

# Method 2: Using the installed command
mcp run md5-mcp-server
```

The inspector will open in your browser at `http://localhost:5173` (or similar).

### Manual Testing via Command Line

You can also test the server directly via stdio:

```bash
# Start the server
md5-mcp-server --log-level DEBUG

# The server is now waiting for JSON-RPC messages on stdin
```

## Test Cases

### 1. verify_content Tool

**Purpose**: Compute MD5 hash of content

**Test Case 1: Basic Hash**
```json
{
  "content": "hello"
}
```

**Expected Result**:
```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "content_length": 5,
  "byte_length": 5,
  "encoding": "utf-8"
}
```

**Test Case 2: Empty String**
```json
{
  "content": ""
}
```

**Expected Result**:
```json
{
  "hash": "d41d8cd98f00b204e9800998ecf8427e",
  "content_length": 0,
  "byte_length": 0,
  "encoding": "utf-8"
}
```

**Test Case 3: Custom Encoding**
```json
{
  "content": "hello",
  "encoding": "ascii"
}
```

### 2. verify_md5 Tool

**Purpose**: Verify if a hash matches content

**Test Case 1: Matching Hash**
```json
{
  "content": "hello",
  "expected_hash": "5d41402abc4b2a76b9719d911017c592"
}
```

**Expected Result**:
```json
{
  "matches": true,
  "expected_hash": "5d41402abc4b2a76b9719d911017c592",
  "actual_hash": "5d41402abc4b2a76b9719d911017c592",
  "content_length": 5,
  "message": "Hash matches!"
}
```

**Test Case 2: Non-Matching Hash**
```json
{
  "content": "hello",
  "expected_hash": "00000000000000000000000000000000"
}
```

**Expected Result**:
```json
{
  "matches": false,
  "expected_hash": "00000000000000000000000000000000",
  "actual_hash": "5d41402abc4b2a76b9719d911017c592",
  "content_length": 5,
  "message": "Hash does not match."
}
```

**Test Case 3: Case Insensitive**
```json
{
  "content": "hello",
  "expected_hash": "5D41402ABC4B2A76B9719D911017C592"
}
```

### 3. crack_simple_md5 Tool

**Purpose**: Attempt to crack MD5 hashes

**Test Case 1: Numeric Brute Force**
```json
{
  "hash": "202cb962ac59075b964b07152d234b70",
  "method": "numeric",
  "max_length": 3
}
```

**Expected Result**:
```json
{
  "success": true,
  "cracked_value": {
    "value": "123",
    "attempts": 123
  },
  "method": "numeric",
  "attempts": 123,
  "time_seconds": 0.001,
  "message": "Successfully cracked!"
}
```

**Test Case 2: Alphanumeric Brute Force**
```json
{
  "hash": "c81e728d9d4c2f636f067f89cc14862c",
  "method": "alphanumeric",
  "max_length": 2
}
```

**Test Case 3: Dictionary Attack**

First, ensure you have a dictionary file at `tests/test_dictionary.txt`, then:

```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "method": "dictionary",
  "dictionary_path": "tests/test_dictionary.txt"
}
```

**Expected Result**:
```json
{
  "success": true,
  "cracked_value": {
    "value": "hello",
    "attempts": 18
  },
  "method": "dictionary",
  "attempts": 18,
  "time_seconds": 0.001,
  "message": "Successfully cracked!"
}
```

**Test Case 4: Failed Crack Attempt**
```json
{
  "hash": "00000000000000000000000000000000",
  "method": "numeric",
  "max_length": 3
}
```

**Expected Result**:
```json
{
  "success": false,
  "cracked_value": null,
  "method": "numeric",
  "attempts": 0,
  "time_seconds": 0.1,
  "message": "Unable to crack hash."
}
```

## Common MD5 Hashes for Testing

Here are some known MD5 hashes for testing:

| Plaintext | MD5 Hash |
|-----------|----------|
| "" (empty) | `d41d8cd98f00b204e9800998ecf8427e` |
| "hello" | `5d41402abc4b2a76b9719d911017c592` |
| "world" | `7d793037a0760186574b0282f2f435e7` |
| "password" | `5f4dcc3b5aa765d61d8327deb882cf99` |
| "123" | `202cb962ac59075b964b07152d234b70` |
| "test" | `098f6bcd4621d373cade4e832627b4f6` |
| "admin" | `21232f297a57a5a743894a0e4a801fc3` |

## Error Testing

### Invalid Hash Format
```json
{
  "hash": "invalid",
  "method": "numeric"
}
```

**Expected**: Error message about invalid hash format

### Missing Required Arguments
```json
{
  "content": "hello"
}
```

**Expected**: Error message about missing expected_hash

### Invalid Method
```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "method": "invalid_method"
}
```

**Expected**: Error message listing valid methods

## Continuous Testing

Run tests automatically on file changes:

```bash
pytest-watch tests/
```

Or use:

```bash
pytest tests/ --looponfail
```

## Performance Testing

Test the crack_simple_md5 performance:

```bash
time .venv/bin/python -c "
import asyncio
from md5_mcp_server.tools.crack_simple_md5 import crack_simple_md5_handler

async def test():
    result = await crack_simple_md5_handler({
        'hash': '5d41402abc4b2a76b9719d911017c592',
        'method': 'numeric',
        'max_length': 6
    })
    print(result)

asyncio.run(test())
"
```

## Troubleshooting

### Server Won't Start
- Check that the virtual environment is activated
- Verify installation: `pip show md5-mcp-server`
- Check for syntax errors: `python -m py_compile src/md5_mcp_server/*.py`

### Tests Failing
- Ensure all dependencies are installed: `pip install -e .[dev]`
- Check Python version: `python --version` (requires 3.10+)
- Clear pytest cache: `rm -rf .pytest_cache`

### MCP Inspector Connection Issues
- Ensure no other process is using the port
- Check firewall settings
- Try using `--log-level DEBUG` for more information
