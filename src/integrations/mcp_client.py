"""MCP client for Financial Pulse."""

import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parents[2]
SERVER = ROOT / "src/integrations/mcp_server.py"


async def financial_pulse(month):

    params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER)],
        cwd=str(ROOT)
    )

    async with stdio_client(params) as (read, write):

        async with ClientSession(read, write) as session:

            initialized = await session.initialize()

            discovered = await session.list_tools()

            tools = [
                tool.name for tool in discovered.tools
            ]

            tool_name = "monthly_expense_summary"

            if tool_name not in tools:
                raise RuntimeError("Financial tool unavailable.")

            result = await session.call_tool(
                tool_name,
                arguments={"month": month}
            )

            if result.isError:
                raise RuntimeError(str(result.content))

            data = result.structuredContent

            if data is None:
                data = json.loads(result.content[0].text)

            return {
                "status": "success",
                "protocol": "Model Context Protocol",
                "protocol_version": initialized.protocolVersion,
                "transport": "stdio",
                "server": initialized.serverInfo.name,
                "discovered_tools": tools,
                "executed_tool": tool_name,
                "data": data
            }


if __name__ == "__main__":

    month = sys.argv[1] if len(sys.argv) > 1 else "2019-07"

    result = asyncio.run(financial_pulse(month))

    print(json.dumps(result, indent=2))
