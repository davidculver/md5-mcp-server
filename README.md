# MD5 MCP Server

Model Context Protocol server providing MD5 hashing tools for verification, computation, and basic hash cracking.

**Warning**: MD5 is cryptographically broken. This is for educational/testing purposes only.

## Features

Three tools available via MCP protocol:

- `verify_content` - Compute MD5 hash of content
- `verify_md5` - Verify hash against content
- `crack_simple_md5` - Attempt to crack hashes (dictionary/brute force)

## Installation

Requirements: Python 3.10+

```bash
cd md5-mcp-server
./setup.sh

# Manual install:
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Running the Server

```bash
md5-mcp-server

# Debug mode
md5-mcp-server --log-level DEBUG
```

Server uses stdio for MCP transport.

## Testing with MCP Inspector

### Local Testing

```bash
source .venv/bin/activate
npx @modelcontextprotocol/inspector
```

Configuration:
- Command: `/absolute/path/to/.venv/bin/md5-mcp-server`
- Arguments: (none)

### Docker Testing

Build image:
```bash
docker build -t md5-mcp-server .
```

Launch inspector:
```bash
npx @modelcontextprotocol/inspector
```

Configuration:
- Command: `docker`
- Arguments: `run -i --rm md5-mcp-server`

See `MCP_INSPECTOR_GUIDE.md` for details.

## Tool Reference

### verify_content

Computes MD5 hash.

Arguments:
- `content` (string, required)
- `encoding` (string, optional, default: utf-8)

Example:
```json
{"content": "hello world"}
```

Response:
```json
{
  "hash": "5eb63bbbe01eeed093cb22bb8f5acdc3",
  "content_length": 11,
  "byte_length": 11,
  "encoding": "utf-8"
}
```

### verify_md5

Verifies hash matches content.

Arguments:
- `content` (string, required)
- `expected_hash` (string, required) - 32 hex characters

Example:
```json
{
  "content": "hello",
  "expected_hash": "5d41402abc4b2a76b9719d911017c592"
}
```

### crack_simple_md5

Attempts to crack MD5 hash. Limited to 1M attempts.

Arguments:
- `hash` (string, required) - 32 hex characters
- `method` (string, optional) - "dictionary", "numeric", or "alphanumeric" (default: numeric)
- `max_length` (integer, optional) - max length for brute force (default: 6, max: 8)
- `dictionary_path` (string) - required for dictionary method

Example:
```json
{
  "hash": "202cb962ac59075b964b07152d234b70",
  "method": "numeric",
  "max_length": 4
}
```

Note: Dictionary method requires file access. Not available in Docker without volume mounts.

## Development

### Tests

```bash
source .venv/bin/activate
pytest tests/ -v

# Coverage
pytest tests/ --cov=md5_mcp_server --cov-report=html
```

### Code Quality

```bash
black src/ tests/
ruff check src/ tests/
mypy src/
```

### Project Structure

```
src/md5_mcp_server/
├── __init__.py
├── __main__.py         # Entry point
├── server.py           # MCP server
├── utils.py            # Validation helpers
└── tools/              # Tool implementations
    ├── verify_content.py
    ├── verify_md5.py
    └── crack_simple_md5.py
```

## Docker

Build:
```bash
docker build -t md5-mcp-server .
```

Run:
```bash
docker run -i --rm md5-mcp-server
```

Image size: ~174MB (Python 3.11 slim)

### Docker Notes

- Runs as non-root (UID 1000)
- stdio transport only, no ports exposed
- Logs to stderr, MCP messages to stdout

### Testing Docker Container

Quick test:
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server
```

Automated tests:
```bash
./test_docker_mcp.sh
```

## Troubleshooting

**Server won't start**
- Check Python version: `python3 --version`
- Reinstall: `pip install -e . --force-reinstall`

**Tests failing**
- Install dev deps: `pip install -e .[dev]`
- Clear cache: `rm -rf .pytest_cache`

**MCP Inspector connection issues**
- Verify paths in configuration
- Check logs: `md5-mcp-server --log-level DEBUG`

## License

MIT License

## Links

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
