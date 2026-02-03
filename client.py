"""
Test client for the mcp server. Use --test-all, --test-github or --test-docs.
"""

import argparse
import os
import sys
from pathlib import Path

import anyio
from mcp.client.session import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client


def _script_dir() -> Path:
    return Path(__file__).resolve().parent


def _print_tool_result(name: str, arguments: dict, result) -> None:
    """prints tool name args and result text"""
    print(f"\n--- Tool: {name} ---")
    print(f"Arguments: {arguments}")
    if result.isError:
        print("Result (error):", getattr(result, "content", result))
        return
    content = getattr(result, "content", []) or []
    for block in content:
        if getattr(block, "type", None) == "text":
            print(block.text)
        else:
            print(block)


async def _run_tests(test_all: bool, test_github: bool, test_docs: bool) -> None:
    cwd = str(_script_dir())
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"],
        cwd=cwd,
        env=dict(os.environ),
    )
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            if test_all:
                test_github = True
                test_docs = True

            if test_github:
                # repo with defaults
                result = await session.call_tool("get_repository", {})
                _print_tool_result("get_repository", {}, result)
                # file README.md
                result = await session.call_tool(
                    "get_file_content",
                    {"path": "README.md"},
                )
                _print_tool_result("get_file_content", {"path": "README.md"}, result)

            if test_docs:
                # search for Configuration
                result = await session.call_tool("search_docs", {"query": "Configuration"})
                _print_tool_result("search_docs", {"query": "Configuration"}, result)

            if not test_all and not test_github and not test_docs:
                print("Use --test-all, --test-github, or --test-docs.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Test MCP Code Review Assistant server")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--test-all", action="store_true", help="Run all three tools")
    group.add_argument("--test-github", action="store_true", help="Run get_repository and get_file_content")
    group.add_argument("--test-docs", action="store_true", help="Run search_docs only")
    args = parser.parse_args()
    anyio.run(_run_tests, args.test_all, args.test_github, args.test_docs)


if __name__ == "__main__":
    main()
