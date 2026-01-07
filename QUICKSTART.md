# Quick Start

```bash
cd md5-mcp-server
./setup.sh
source .venv/bin/activate
md5-mcp-server
```

## Test it

```bash
npx @modelcontextprotocol/inspector
```

Point to `/path/to/md5-mcp-server/.venv/bin/md5-mcp-server`, no args.

For Docker:
```bash
docker build -t md5-mcp-server .
npx @modelcontextprotocol/inspector
```

Use `docker` with args `run -i --rm md5-mcp-server`.

## Try these

```json
{"content": "hello"}
{"content": "hello", "expected_hash": "5d41402abc4b2a76b9719d911017c592"}
{"hash": "202cb962ac59075b964b07152d234b70", "method": "numeric", "max_length": 3}
```

More in `README.md`.
