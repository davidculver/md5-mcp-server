import json
import pytest
from md5_mcp_server.tools.verify_md5 import verify_md5_handler
from md5_mcp_server.tools.verify_content import verify_content_handler
from md5_mcp_server.tools.crack_simple_md5 import crack_simple_md5_handler


class TestVerifyContent:
    @pytest.mark.asyncio
    async def test_basic_hash(self):
        result = await verify_content_handler({"content": "hello"})
        data = json.loads(result)

        assert data["hash"] == "5d41402abc4b2a76b9719d911017c592"
        assert data["content_length"] == 5
        assert data["encoding"] == "utf-8"

    @pytest.mark.asyncio
    async def test_empty_string(self):
        result = await verify_content_handler({"content": ""})
        data = json.loads(result)
        assert data["hash"] == "d41d8cd98f00b204e9800998ecf8427e"
        assert data["content_length"] == 0

    @pytest.mark.asyncio
    async def test_custom_encoding(self):
        result = await verify_content_handler({"content": "hello", "encoding": "ascii"})
        data = json.loads(result)
        assert data["hash"] == "5d41402abc4b2a76b9719d911017c592"
        assert data["encoding"] == "ascii"

    @pytest.mark.asyncio
    async def test_missing_content(self):
        with pytest.raises(ValueError, match="Missing required argument: content"):
            await verify_content_handler({})

    @pytest.mark.asyncio
    async def test_invalid_encoding(self):
        with pytest.raises(ValueError, match="Unknown encoding"):
            await verify_content_handler({"content": "hello", "encoding": "invalid_encoding"})


class TestVerifyMD5:
    @pytest.mark.asyncio
    async def test_matching_hash(self):
        result = await verify_md5_handler({
            "content": "hello",
            "expected_hash": "5d41402abc4b2a76b9719d911017c592"
        })
        data = json.loads(result)
        assert data["matches"] is True
        assert data["expected_hash"] == "5d41402abc4b2a76b9719d911017c592"

    @pytest.mark.asyncio
    async def test_non_matching_hash(self):
        result = await verify_md5_handler({
            "content": "hello",
            "expected_hash": "00000000000000000000000000000000"
        })
        data = json.loads(result)
        assert data["matches"] is False

    @pytest.mark.asyncio
    async def test_case_insensitive(self):
        result = await verify_md5_handler({
            "content": "hello",
            "expected_hash": "5D41402ABC4B2A76B9719D911017C592"
        })
        data = json.loads(result)
        assert data["matches"] is True

    @pytest.mark.asyncio
    async def test_invalid_hash_format(self):
        with pytest.raises(ValueError, match="must be a 32-character hexadecimal string"):
            await verify_md5_handler({"content": "hello", "expected_hash": "invalid"})

    @pytest.mark.asyncio
    async def test_missing_arguments(self):
        with pytest.raises(ValueError, match="Missing required argument"):
            await verify_md5_handler({"content": "hello"})
        with pytest.raises(ValueError, match="Missing required argument"):
            await verify_md5_handler({"expected_hash": "5d41402abc4b2a76b9719d911017c592"})


class TestCrackSimpleMD5:
    @pytest.mark.asyncio
    async def test_numeric_crack_simple(self):
        # "123" -> 202cb962ac59075b964b07152d234b70
        result = await crack_simple_md5_handler({
            "hash": "202cb962ac59075b964b07152d234b70",
            "method": "numeric",
            "max_length": 3
        })
        data = json.loads(result)
        assert data["success"] is True
        assert data["cracked_value"]["value"] == "123"

    @pytest.mark.asyncio
    async def test_numeric_crack_fails(self):
        result = await crack_simple_md5_handler({
            "hash": "00000000000000000000000000000000",
            "method": "numeric",
            "max_length": 3
        })
        data = json.loads(result)
        assert data["success"] is False

    @pytest.mark.asyncio
    async def test_alphanumeric_crack(self):
        result = await crack_simple_md5_handler({
            "hash": "c81e728d9d4c2f636f067f89cc14862c",
            "method": "alphanumeric",
            "max_length": 2
        })
        data = json.loads(result)
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_dictionary_crack(self):
        import tempfile, os

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("password\ntest\nhello\n")
            dict_path = f.name

        try:
            result = await crack_simple_md5_handler({
                "hash": "5d41402abc4b2a76b9719d911017c592",
                "method": "dictionary",
                "dictionary_path": dict_path
            })
            data = json.loads(result)
            assert data["success"] is True
            assert data["cracked_value"]["value"] == "hello"
        finally:
            os.unlink(dict_path)

    @pytest.mark.asyncio
    async def test_invalid_hash_format(self):
        with pytest.raises(ValueError, match="must be a 32-character hexadecimal string"):
            await crack_simple_md5_handler({"hash": "invalid", "method": "numeric"})

    @pytest.mark.asyncio
    async def test_invalid_method(self):
        with pytest.raises(ValueError, match="method must be one of"):
            await crack_simple_md5_handler({
                "hash": "5d41402abc4b2a76b9719d911017c592",
                "method": "invalid_method"
            })

    @pytest.mark.asyncio
    async def test_dictionary_missing_path(self):
        with pytest.raises(ValueError, match="dictionary_path is required"):
            await crack_simple_md5_handler({
                "hash": "5d41402abc4b2a76b9719d911017c592",
                "method": "dictionary"
            })

    @pytest.mark.asyncio
    async def test_dictionary_file_not_found(self):
        with pytest.raises(ValueError, match="Dictionary file not found"):
            await crack_simple_md5_handler({
                "hash": "5d41402abc4b2a76b9719d911017c592",
                "method": "dictionary",
                "dictionary_path": "/nonexistent/file.txt"
            })
