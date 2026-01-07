# MD5 MCP Server

MCP server that exposes MD5 hashing tools - compute hashes, verify them, and even try to crack simple ones.

**Warning**: MD5 is cryptographically broken and shouldn't be used for anything security-critical. This is for educational/testing purposes.

## What's included

Three tools:
- `verify_content` - Compute MD5 hash of content
- `verify_md5` - Check if a hash matches content
- `crack_simple_md5` - Try to crack hashes using dictionary or brute force

## Getting started

Needs Python 3.10 or newer.

```bash
cd md5-mcp-server
./setup.sh
```

Or do it manually:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run it:
```bash
md5-mcp-server

# or with debug logging
md5-mcp-server --log-level DEBUG
```

The server communicates over stdio.

## Testing

Use MCP Inspector to test the server interactively:

```bash
source .venv/bin/activate
npx @modelcontextprotocol/inspector
```

Point it at `/absolute/path/to/.venv/bin/md5-mcp-server` with no arguments.

If you want to test the Docker version:
```bash
docker build -t md5-mcp-server .
npx @modelcontextprotocol/inspector
```

Then configure it to run `docker` with args `run -i --rm md5-mcp-server`.

More details in `MCP_INSPECTOR_GUIDE.md`.

## Tools

**verify_content** - Hashes some content

Takes `content` (required) and optionally `encoding` (defaults to utf-8).

```json
{"content": "hello world"}
```

Returns the hash along with length info:
```json
{
  "hash": "5eb63bbbe01eeed093cb22bb8f5acdc3",
  "content_length": 11,
  "byte_length": 11,
  "encoding": "utf-8"
}
```

**verify_md5** - Checks if a hash matches

Needs `content` and `expected_hash` (32 hex chars).

```json
{
  "content": "hello",
  "expected_hash": "5d41402abc4b2a76b9719d911017c592"
}
```

**crack_simple_md5** - Tries to crack a hash

Pass in the `hash`, optionally specify `method` (dictionary/numeric/alphanumeric, defaults to numeric) and `max_length` (defaults to 6, max 8). Dictionary method needs a `dictionary_path`.

```json
{
  "hash": "202cb962ac59075b964b07152d234b70",
  "method": "numeric",
  "max_length": 4
}
```

Limited to 1M attempts to avoid running forever. Dictionary method won't work in Docker unless you mount a volume.

## Development

Run tests:
```bash
source .venv/bin/activate
pytest tests/ -v
pytest tests/ --cov=md5_mcp_server --cov-report=html
```

Format/lint:
```bash
black src/ tests/
ruff check src/ tests/
mypy src/
```

Structure:
```
src/md5_mcp_server/
├── __init__.py
├── __main__.py         # entry point
├── server.py           # mcp server setup
├── utils.py            # validation
└── tools/              # tool implementations
    ├── verify_content.py
    ├── verify_md5.py
    └── crack_simple_md5.py
```

## Docker

```bash
docker build -t md5-mcp-server .
docker run -i --rm md5-mcp-server
```

Image is about 174MB (Python 3.11 slim). Runs as non-root user, uses stdio for transport. Logs go to stderr, MCP protocol messages to stdout.

Quick sanity check:
```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server
```

Or run `./test_docker_mcp.sh` for automated tests.

## Troubleshooting

Server won't start? Check your Python version (`python3 --version`) or try `pip install -e . --force-reinstall`.

Tests failing? Make sure dev dependencies are installed: `pip install -e .[dev]`. You can also try clearing the pytest cache with `rm -rf .pytest_cache`.

Inspector won't connect? Double-check your paths and try running with `--log-level DEBUG` to see what's happening.

## License

MIT License

## Links

- [MCP Documentation](https://modelcontextprotocol.io)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
