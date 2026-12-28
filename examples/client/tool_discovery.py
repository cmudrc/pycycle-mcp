"""List the current pyCycle MCP tools using the in-process FastMCP app."""

from __future__ import annotations

import asyncio
import json

from fastmcp import Client

from pycycle_mcp.fastmcp_server import build_server


async def _collect_tools() -> dict[str, object]:
    """Collect tool metadata in a stable JSON shape."""
    server = build_server()
    async with Client(server) as client:
        tools = await client.list_tools()
    tool_names = sorted(tool.name for tool in tools)
    return {
        "tool_count": len(tool_names),
        "tool_names": tool_names,
    }


async def main() -> None:
    """Print discovered tool names as JSON."""
    print(json.dumps(await _collect_tools(), indent=2, sort_keys=True))


if __name__ == "__main__":
    asyncio.run(main())
