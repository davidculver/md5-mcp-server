#!/usr/bin/env python3
"""Simple client to test MCP tools directly without Claude."""

import asyncio
import json
from md5_mcp_server.tools import execute_tool


async def test_verify_content():
    """Test verify_content tool."""
    print("=" * 60)
    print("Testing verify_content")
    print("=" * 60)

    test_cases = [
        {"content": "hello world"},
        {"content": ""},
        {"content": "hello", "encoding": "utf-8"},
    ]

    for i, args in enumerate(test_cases, 1):
        print(f"\nTest {i}: {args}")
        result = await execute_tool("verify_content", args)
        print(json.dumps(json.loads(result), indent=2))


async def test_verify_md5():
    """Test verify_md5 tool."""
    print("\n" + "=" * 60)
    print("Testing verify_md5")
    print("=" * 60)

    test_cases = [
        {
            "content": "hello",
            "expected_hash": "5d41402abc4b2a76b9719d911017c592",
            "description": "Matching hash"
        },
        {
            "content": "hello",
            "expected_hash": "00000000000000000000000000000000",
            "description": "Non-matching hash"
        },
        {
            "content": "hello",
            "expected_hash": "5D41402ABC4B2A76B9719D911017C592",
            "description": "Case insensitive"
        },
    ]

    for i, test in enumerate(test_cases, 1):
        desc = test.pop("description")
        print(f"\nTest {i}: {desc}")
        print(f"Args: {test}")
        result = await execute_tool("verify_md5", test)
        data = json.loads(result)
        print(f"Result: Matches={data['matches']}")


async def test_crack_simple_md5():
    """Test crack_simple_md5 tool."""
    print("\n" + "=" * 60)
    print("Testing crack_simple_md5")
    print("=" * 60)

    test_cases = [
        {
            "hash": "202cb962ac59075b964b07152d234b70",  # "123"
            "method": "numeric",
            "max_length": 3,
            "description": "Crack '123' with numeric"
        },
        {
            "hash": "c81e728d9d4c2f636f067f89cc14862c",  # "2"
            "method": "numeric",
            "max_length": 2,
            "description": "Crack '2' with numeric"
        },
        {
            "hash": "5f4dcc3b5aa765d61d8327deb882cf99",  # "password"
            "method": "dictionary",
            "dictionary_path": "tests/test_dictionary.txt",
            "description": "Crack 'password' with dictionary"
        },
        {
            "hash": "00000000000000000000000000000000",
            "method": "numeric",
            "max_length": 2,
            "description": "Fail to crack unknown hash"
        },
    ]

    for i, test in enumerate(test_cases, 1):
        desc = test.pop("description")
        print(f"\nTest {i}: {desc}")
        print(f"Args: {test}")
        result = await execute_tool("crack_simple_md5", test)
        data = json.loads(result)
        print(f"Result: Success={data['success']}, Time={data['time_seconds']}s", end="")
        if data['success']:
            print(f", Cracked='{data['cracked_value']['value']}'")
        else:
            print()


async def test_errors():
    """Test error handling."""
    print("\n" + "=" * 60)
    print("Testing Error Handling")
    print("=" * 60)

    error_cases = [
        {
            "tool": "verify_md5",
            "args": {"content": "hello", "expected_hash": "invalid"},
            "description": "Invalid hash format"
        },
        {
            "tool": "verify_content",
            "args": {},
            "description": "Missing content argument"
        },
        {
            "tool": "crack_simple_md5",
            "args": {"hash": "5d41402abc4b2a76b9719d911017c592", "method": "invalid"},
            "description": "Invalid cracking method"
        },
    ]

    for i, test in enumerate(error_cases, 1):
        print(f"\nTest {i}: {test['description']}")
        print(f"Tool: {test['tool']}, Args: {test['args']}")
        try:
            result = await execute_tool(test['tool'], test['args'])
            print(f"❌ Should have raised error! Got: {result}")
        except ValueError as e:
            print(f"✅ Caught expected error: {e}")
        except Exception as e:
            print(f"⚠️  Unexpected error type: {type(e).__name__}: {e}")


async def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 10 + "MD5 MCP Server - Direct Tool Testing" + " " * 11 + "║")
    print("╚" + "=" * 58 + "╝")
    print()

    await test_verify_content()
    await test_verify_md5()
    await test_crack_simple_md5()
    await test_errors()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
