# Docker Deployment Guide for MD5 MCP Server

This guide covers building, testing, and deploying the MD5 MCP Server using Docker.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Building the Image](#building-the-image)
3. [Testing the Container](#testing-the-container)
4. [Integration with MCP Clients](#integration-with-mcp-clients)
5. [Advanced Usage](#advanced-usage)
6. [Troubleshooting](#troubleshooting)

## Prerequisites

- **Docker** installed and running
  ```bash
  docker --version
  # Should show Docker version 20.10 or higher
  ```
- Basic understanding of Docker concepts
- Project files cloned locally

## Building the Image

### Standard Build

```bash
# Navigate to project root
cd /path/to/md5-mcp-server

# Build the image
docker build -t md5-mcp-server .

# Verify the build
docker images md5-mcp-server
```

**Expected output**:
```
REPOSITORY       TAG       IMAGE ID       CREATED         SIZE
md5-mcp-server   latest    <image-id>     X seconds ago   174MB
```

### Build with Custom Tag

```bash
# Build with version tag
docker build -t md5-mcp-server:v0.1.0 .

# Build with multiple tags
docker build -t md5-mcp-server:latest -t md5-mcp-server:v0.1.0 .
```

### Understanding the Dockerfile

The Dockerfile is optimized for:
- **Small size**: Uses Python 3.11 slim base (~174MB total)
- **Security**: Runs as non-root user (UID 1000)
- **Layer caching**: Dependencies installed before source code
- **Production-ready**: No dev dependencies included

## Testing the Container

### 1. Basic Functionality Test

Test that the server initializes correctly:

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server
```

**Expected response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "serverInfo": {
      "name": "md5-mcp-server",
      "version": "1.25.0"
    }
  }
}
```

### 2. Test All Tools

Test initialization, tool listing, and tool execution:

```bash
cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"verify_content","arguments":{"content":"hello"}}}
EOF
```

### 3. Test Individual Tools

**Test verify_content**:
```bash
cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -A 10 '"id":3'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"verify_content","arguments":{"content":"hello"}}}
EOF
```

**Test verify_md5**:
```bash
cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -A 10 '"id":4'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"verify_md5","arguments":{"content":"hello","expected_hash":"5d41402abc4b2a76b9719d911017c592"}}}
EOF
```

**Test crack_simple_md5**:
```bash
cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -A 10 '"id":5'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"crack_simple_md5","arguments":{"hash":"202cb962ac59075b964b07152d234b70","method":"numeric","max_length":3}}}
EOF
```

### 4. Debug Logging

Run with debug logging enabled:

```bash
docker run -i --rm md5-mcp-server --log-level DEBUG
```

Then send MCP messages via stdin. You'll see detailed debug output on stderr.

### 5. Interactive Testing

For interactive testing, you can run the container and manually send JSON-RPC messages:

```bash
docker run -i --rm md5-mcp-server
# Type or paste JSON-RPC messages
# Press Ctrl+D to exit
```

## Integration with MCP Clients

### Claude Desktop

Add to your Claude Desktop configuration:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
**Linux**: `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "md5-docker": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "md5-mcp-server"]
    }
  }
}
```

Restart Claude Desktop to apply changes.

### Custom MCP Client

If you're building a custom MCP client:

```python
import subprocess
import json

# Start the Docker container
process = subprocess.Popen(
    ["docker", "run", "-i", "--rm", "md5-mcp-server"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

# Send initialize message
init_msg = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "custom-client", "version": "1.0"}
    }
}

process.stdin.write(json.dumps(init_msg) + "\n")
process.stdin.flush()

# Read response
response = process.stdout.readline()
print(response)
```

### Shell Script Wrapper

For convenience, use the provided shell script:

```bash
# Use the wrapper script
./docker-mcp-server.sh

# Or create your own
cat > /usr/local/bin/md5-mcp-docker <<'EOF'
#!/bin/bash
exec docker run -i --rm md5-mcp-server "$@"
EOF
chmod +x /usr/local/bin/md5-mcp-docker
```

## Advanced Usage

### Custom Network Configuration

If you need to access external resources (e.g., dictionary files from a network volume):

```bash
docker run -i --rm \
  --network=host \
  md5-mcp-server
```

### Volume Mounts for Dictionary Files

Mount a local directory with dictionary files:

```bash
docker run -i --rm \
  -v /path/to/dictionaries:/dictionaries:ro \
  md5-mcp-server
```

Then reference files as `/dictionaries/wordlist.txt` in tool calls.

### Resource Limits

Limit CPU and memory:

```bash
docker run -i --rm \
  --cpus="1.0" \
  --memory="512m" \
  md5-mcp-server
```

### Running as Different User

Override the default user (UID 1000):

```bash
docker run -i --rm \
  --user 1001:1001 \
  md5-mcp-server
```

### Health Checks

Add a health check wrapper script:

```bash
#!/bin/bash
# health-check.sh
timeout 5 echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"health","version":"1.0"}}}' | \
  docker run -i --rm md5-mcp-server 2>&1 | \
  grep -q '"serverInfo"' && echo "OK" || echo "FAIL"
```

## Troubleshooting

### Container Won't Start

**Problem**: `docker: Error response from daemon`

**Solutions**:
```bash
# Check Docker is running
docker ps

# Check image exists
docker images md5-mcp-server

# Rebuild if needed
docker build -t md5-mcp-server . --no-cache
```

### Permission Denied Errors

**Problem**: Permission errors when mounting volumes

**Solution**:
```bash
# Ensure files are readable by UID 1000
chown -R 1000:1000 /path/to/dictionaries

# Or run as root (not recommended)
docker run -i --rm --user root md5-mcp-server
```

### No Response from Container

**Problem**: Container starts but doesn't respond

**Solution**:
```bash
# Check logs
docker logs <container-id>

# Run with debug logging
docker run -i --rm md5-mcp-server --log-level DEBUG

# Test with simple echo
echo 'test' | docker run -i --rm md5-mcp-server
```

### Memory Issues with Cracking

**Problem**: Container crashes during hash cracking

**Solution**:
```bash
# Increase memory limit
docker run -i --rm --memory="1g" md5-mcp-server

# Or limit max_length in crack requests
# Use max_length <= 6 for alphanumeric
```

### Image Size Too Large

**Problem**: Image is larger than expected

**Solution**:
```bash
# Inspect image layers
docker history md5-mcp-server

# Rebuild with --squash (if available)
docker build --squash -t md5-mcp-server .

# Use multi-stage build (already optimized)
```

## Performance Considerations

### Container Startup Time

The container starts in ~1-2 seconds:
- Python interpreter: ~0.5s
- Package imports: ~0.5s
- MCP server init: ~0.5s

### Resource Usage

Typical resource usage:
- **Memory**: 50-100MB baseline, up to 500MB during intensive cracking
- **CPU**: Minimal (idle), 100% during brute force cracking
- **Disk**: 174MB image size

### Optimization Tips

1. **Keep containers running**: Use `docker run` without `--rm` and reuse containers
2. **Pre-pull images**: `docker pull md5-mcp-server` on deployment
3. **Use volume caching**: Mount dictionaries as read-only volumes
4. **Resource limits**: Set appropriate CPU/memory limits

## Security Notes

- Container runs as **non-root user** (UID 1000, username: mcp)
- No network ports exposed (stdio only)
- Read-only root filesystem possible (add `--read-only` flag)
- No sensitive data stored in image
- Logs sent to stderr, not written to disk

## Comparison: Docker vs Native

| Feature | Docker | Native (venv) |
|---------|--------|---------------|
| Setup time | ~30 seconds (build) | ~2 minutes |
| Startup time | ~1-2 seconds | ~0.5 seconds |
| Memory overhead | +20-30MB | Baseline |
| Isolation | Excellent | Good (venv) |
| Portability | Excellent | Good |
| Updates | Rebuild image | `pip install -U` |

## Next Steps

- Review [QUICKSTART.md](../QUICKSTART.md) for non-Docker setup
- See [TESTING.md](TESTING.md) for comprehensive testing guide
- Check [README.md](../README.md) for all features and tools

## Support

For Docker-specific issues:
1. Check Docker installation: `docker info`
2. Verify image integrity: `docker inspect md5-mcp-server`
3. Test with minimal example from this guide
4. Review Docker logs: `docker logs <container-id>`
