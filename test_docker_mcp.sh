#!/bin/bash
# Test Docker MCP Server

set -e

echo "Testing MD5 MCP Server in Docker"
echo ""

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

PASS=0
FAIL=0

# Test 1: Server Initialization
echo "Test 1: Server initialization..."
INIT_RESULT=$(echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}' | docker run -i --rm md5-mcp-server 2>&1 | grep -o '"name":"md5-mcp-server"')

if [[ $INIT_RESULT == *"md5-mcp-server"* ]]; then
    echo -e "   ${GREEN}PASS${NC} - Server initialization"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Server initialization"
    ((FAIL++))
fi

# Test 2: Tool Listing
echo ""
echo "Test 2: Tool listing..."
TOOLS_RESULT=$(cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -c '"name":"verify_content"\|"name":"verify_md5"\|"name":"crack_simple_md5"'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
EOF
)

if [[ $TOOLS_RESULT -ge 3 ]]; then
    echo -e "   ${GREEN}PASS${NC} - All 3 tools available"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Not all tools found (found: $TOOLS_RESULT)"
    ((FAIL++))
fi

# Test 3: verify_content tool
echo ""
echo "Test 3: verify_content tool (hash of 'hello')..."
HASH_RESULT=$(cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -o '5d41402abc4b2a76b9719d911017c592'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"verify_content","arguments":{"content":"hello"}}}
EOF
)

if [[ $HASH_RESULT == "5d41402abc4b2a76b9719d911017c592" ]]; then
    echo -e "   ${GREEN}PASS${NC} - Correct MD5 hash"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Incorrect hash (got: $HASH_RESULT)"
    ((FAIL++))
fi

# Test 4: verify_md5 tool
echo ""
echo "Test 4: verify_md5 tool (verify 'hello' hash)..."
VERIFY_RESULT=$(cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -o '"matches": true'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"verify_md5","arguments":{"content":"hello","expected_hash":"5d41402abc4b2a76b9719d911017c592"}}}
EOF
)

if [[ $VERIFY_RESULT == *"true"* ]]; then
    echo -e "   ${GREEN}PASS${NC} - Hash verification"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Hash verification"
    ((FAIL++))
fi

# Test 5: crack_simple_md5 tool
echo ""
echo "Test 5: crack_simple_md5 tool (crack hash of '123')..."
CRACK_RESULT=$(cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -o '"value": "123"'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"crack_simple_md5","arguments":{"hash":"202cb962ac59075b964b07152d234b70","method":"numeric","max_length":3}}}
EOF
)

if [[ $CRACK_RESULT == *"123"* ]]; then
    echo -e "   ${GREEN}PASS${NC} - Hash cracked"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Hash cracking"
    ((FAIL++))
fi

# Test 6: Error handling (invalid hash)
echo ""
echo "Test 6: Error handling (invalid hash format)..."
ERROR_RESULT=$(cat <<'EOF' | docker run -i --rm md5-mcp-server 2>&1 | grep -o '"isError":true'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"verify_md5","arguments":{"content":"test","expected_hash":"invalid"}}}
EOF
)

if [[ $ERROR_RESULT == *"true"* ]]; then
    echo -e "   ${GREEN}PASS${NC} - Error handling"
    ((PASS++))
else
    echo -e "   ${RED}FAIL${NC} - Error handling"
    ((FAIL++))
fi

# Summary
echo ""
echo "Test Summary"
echo "-----------"
echo -e "Total: $((PASS + FAIL))"
echo -e "${GREEN}Passed: $PASS${NC}"
echo -e "${RED}Failed: $FAIL${NC}"
echo ""

if [[ $FAIL -eq 0 ]]; then
    echo -e "${GREEN}All tests passed${NC}"
    exit 0
else
    echo -e "${RED}$FAIL test(s) failed${NC}"
    exit 1
fi
