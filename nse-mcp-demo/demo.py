import asyncio
import json
import sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("market_server.py"))],
    )
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            catalog = await session.list_tools()
            print("Connected to LOCAL fictional market server")
            print("Tools:", [t.name for t in catalog.tools])
            for symbol in ("DEMO-A", "DEMO-B"):
                result = await session.call_tool(
                    "sample_history", {"symbol": symbol})
                if result.isError:
                    raise RuntimeError("MCP tool failed")
                payload = result.structuredContent or json.loads(result.content[0].text)
                assert payload["source"] == "fictional"
                prices = payload["closes"]
                change = (prices[-1] / prices[0] - 1) * 100
                print(f"{symbol}: {prices}; change {change:+.2f}%")
            missing = await session.call_tool(
                "sample_history", {"symbol": "NOT-FOUND"})
            assert (missing.structuredContent or json.loads(missing.content[0].text))["error"]
            print("PASS: unknown symbol handled; no fabricated result")

if __name__ == "__main__":
    asyncio.run(main())
