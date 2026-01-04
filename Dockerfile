# Use Python 3.11 slim image for smaller size
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Copy dependency files first for better layer caching
COPY pyproject.toml ./
COPY requirements.txt* ./

# Install the package dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir build

# Copy source code
COPY src/ ./src/
COPY README.md ./

# Build and install the package
RUN pip install --no-cache-dir .

# Create a non-root user for security
RUN useradd -m -u 1000 mcp && \
    chown -R mcp:mcp /app

# Switch to non-root user
USER mcp

# The server uses stdio for MCP communication
# Run with: docker run -i md5-mcp-server
ENTRYPOINT ["md5-mcp-server"]

# Default to INFO log level (can be overridden)
CMD []
