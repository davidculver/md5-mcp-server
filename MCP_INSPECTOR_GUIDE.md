# MCP Inspector Guide

How to test the MD5 MCP Server with MCP Inspector.

## Prerequisites

Docker 20.10+, Node.js with npx

## Local Testing

```bash
cd /path/to/md5-mcp-server
source .venv/bin/activate
# if needed: ./setup.sh

npx @modelcontextprotocol/inspector
```

Opens at `http://localhost:5173`.

Configure in the UI:
```
Command:   /absolute/path/to/md5-mcp-server/.venv/bin/md5-mcp-server
Arguments: (empty)
```

Get the path with `echo "$PWD/.venv/bin/md5-mcp-server"`. Click Connect, should see 3 tools.

## Docker Testing

```bash
docker build -t md5-mcp-server .
docker images md5-mcp-server  # verify

npx @modelcontextprotocol/inspector
```

Configure:
```
Command:   docker
Arguments: run -i --rm md5-mcp-server
```

## Test Cases

**verify_content**

`{"content": "hello"}` returns `5d41402abc4b2a76b9719d911017c592`

`{"content": ""}` returns `d41d8cd98f00b204e9800998ecf8427e`

**verify_md5**

```json
{"content": "hello", "expected_hash": "5d41402abc4b2a76b9719d911017c592"}
```
Returns `matches: true`.

```json
{"content": "hello", "expected_hash": "00000000000000000000000000000000"}
```
Returns `matches: false`.

**crack_simple_md5**

```json
{"hash": "202cb962ac59075b964b07152d234b70", "method": "numeric", "max_length": 3}
```
Cracks to "123".

```json
{"hash": "c4ca4238a0b923820dcc509a6f75849b", "method": "alphanumeric", "max_length": 1}
```
Cracks to "1".

Dictionary method (local only, needs file path):
```json
{"hash": "5d41402abc4b2a76b9719d911017c592", "method": "dictionary", "dictionary_path": "/absolute/path/to/tests/test_dictionary.txt"}
```

For Docker with dictionary, mount a volume: `run -i --rm -v /path/to/dicts:/dicts:ro md5-mcp-server`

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

**Inspector won't connect?** Check `docker images md5-mcp-server`, test manually with:
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server
```

**Port in use?** Kill existing: `pkill -f "@modelcontextprotocol/inspector"`

**Dictionary path errors?** Dictionary method needs file access - use `numeric` or `alphanumeric` for Docker unless you mount volumes.

**JSON errors?** Use double quotes, no trailing commas.

## Quick Reference

Local: `/path/to/.venv/bin/md5-mcp-server` (no args)
Docker: `docker` with args `run -i --rm md5-mcp-server`

Test data:
```json
{"content": "hello"}
{"content": "hello", "expected_hash": "5d41402abc4b2a76b9719d911017c592"}
{"hash": "202cb962ac59075b964b07152d234b70", "method": "numeric", "max_length": 3}
```
