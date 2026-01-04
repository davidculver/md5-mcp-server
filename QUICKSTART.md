# Quick Start

## Install

```bash
cd md5-mcp-server
./setup.sh
```

## Run Server

```bash
source .venv/bin/activate
md5-mcp-server
```

## Test with MCP Inspector

### Local

```bash
npx @modelcontextprotocol/inspector
```

Configuration:
- Command: `/path/to/md5-mcp-server/.venv/bin/md5-mcp-server`
- Arguments: (empty)

### Docker

Build:
```bash
docker build -t md5-mcp-server .
```

Launch Inspector:
```bash
npx @modelcontextprotocol/inspector
```

Configuration:
- Command: `docker`
- Arguments: `run -i --rm md5-mcp-server`

## Test Data

```json
{"content": "hello"}
```

```json
{"content": "hello", "expected_hash": "5d41402abc4b2a76b9719d911017c592"}
```

```json
{"hash": "202cb962ac59075b964b07152d234b70", "method": "numeric", "max_length": 3}
```

See `README.md` for full documentation.
