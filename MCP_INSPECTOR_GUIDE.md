# Testing with MCP Inspector

Guide for testing MD5 MCP Server using MCP Inspector (local and Docker deployments).

## Prerequisites

- Docker 20.10+ (for Docker testing)
- Node.js with npx (for MCP Inspector)
- Project cloned locally

## Local Testing

### Setup

```bash
cd /path/to/md5-mcp-server
source .venv/bin/activate
```

If not installed yet:
```bash
./setup.sh
```

### Launch Inspector

```bash
npx @modelcontextprotocol/inspector
```

Opens at `http://localhost:5173`

### Configuration

In Inspector UI:

```
Command:   /absolute/path/to/md5-mcp-server/.venv/bin/md5-mcp-server
Arguments: (leave empty)
```

Get absolute path:
```bash
cd /path/to/md5-mcp-server
echo "$PWD/.venv/bin/md5-mcp-server"
```

Click Connect. Should see 3 tools available.

## Docker Testing

### Build Image

```bash
cd /path/to/md5-mcp-server
docker build -t md5-mcp-server .
```

Verify:
```bash
docker images md5-mcp-server
```

### Launch Inspector

```bash
npx @modelcontextprotocol/inspector
```

### Configuration

In Inspector UI:

```
Command:   docker
Arguments: run -i --rm md5-mcp-server
```

Click Connect.

## Test Cases

### verify_content

Basic hash computation:
```json
{"content": "hello"}
```

Expected hash: `5d41402abc4b2a76b9719d911017c592`

Empty string:
```json
{"content": ""}
```

Expected hash: `d41d8cd98f00b204e9800998ecf8427e`

### verify_md5

Matching hash:
```json
{
  "content": "hello",
  "expected_hash": "5d41402abc4b2a76b9719d911017c592"
}
```

Expected: `matches: true`

Non-matching hash:
```json
{
  "content": "hello",
  "expected_hash": "00000000000000000000000000000000"
}
```

Expected: `matches: false`

### crack_simple_md5

Numeric brute force:
```json
{
  "hash": "202cb962ac59075b964b07152d234b70",
  "method": "numeric",
  "max_length": 3
}
```

Expected: Cracks to "123"

Alphanumeric:
```json
{
  "hash": "c4ca4238a0b923820dcc509a6f75849b",
  "method": "alphanumeric",
  "max_length": 1
}
```

Expected: Cracks to "1"

Dictionary method (local only):
```json
{
  "hash": "5d41402abc4b2a76b9719d911017c592",
  "method": "dictionary",
  "dictionary_path": "/absolute/path/to/tests/test_dictionary.txt"
}
```

Note: Dictionary method requires file access. Not available in Docker without volume mounting:
```
Command:   docker
Arguments: run -i --rm -v /path/to/dicts:/dicts:ro md5-mcp-server
```

## Known Hashes

| Plaintext | MD5 Hash |
|-----------|----------|
| "" | `d41d8cd98f00b204e9800998ecf8427e` |
| "hello" | `5d41402abc4b2a76b9719d911017c592` |
| "world" | `7d793037a0760186574b0282f2f435e7` |
| "test" | `098f6bcd4621d373cade4e832627b4f6` |
| "password" | `5f4dcc3b5aa765d61d8327deb882cf99` |
| "123" | `202cb962ac59075b964b07152d234b70` |
| "1" | `c4ca4238a0b923820dcc509a6f75849b` |
| "2" | `c81e728d9d4c2f636f067f89cc14862c` |

## Troubleshooting

### Inspector won't connect

Check Docker image exists:
```bash
docker images md5-mcp-server
```

Test container manually:
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server
```

Verify configuration has no typos.

### Port already in use

Kill existing Inspector:
```bash
lsof -ti:6277 | xargs kill -9
lsof -ti:6274 | xargs kill -9
```

Or:
```bash
pkill -f "@modelcontextprotocol/inspector"
```

### Dictionary path errors

Dictionary method requires `dictionary_path` parameter. Use `numeric` or `alphanumeric` for Docker testing unless volumes are mounted.

### Invalid JSON errors

Ensure proper JSON syntax:
- Double quotes for strings
- No trailing commas
- Valid escape sequences

## Quick Reference

### Local Configuration
```
Command:   /path/to/.venv/bin/md5-mcp-server
Arguments: (empty)
```

### Docker Configuration
```
Command:   docker
Arguments: run -i --rm md5-mcp-server
```

### Test Data
```json
{"content": "hello"}
```

```json
{"content": "hello", "expected_hash": "5d41402abc4b2a76b9719d911017c592"}
```

```json
{"hash": "202cb962ac59075b964b07152d234b70", "method": "numeric", "max_length": 3}
```
