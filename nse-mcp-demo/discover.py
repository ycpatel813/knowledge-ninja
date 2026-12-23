"""Read-only tool discovery. Does not download market records."""
import asyncio
import json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

SERVERS = {
    "nse-bhavcopy": "https://mcp.nseindia.in/bhavcopy/cm/mcp",
    "cm-market": "https://mcp.nseindia.in/cmmkt/mcp",
}

async def discover(name, url):
    print(f"Connecting: {name}", flush=True)
    async with asyncio.timeout(25):
        async with streamablehttp_client(url, timeout=15) as (read, write, _):
            async with ClientSession(read, write) as session:
                await session.initialize()
                result = await session.list_tools()
                print(f"Connection OK: {name}")
                print(f"Tools on first page: {len(result.tools)}")
                print("Tool names:", ", ".join(t.name for t in result.tools))
                target = {"nse-bhavcopy": "get_stock_history",
                          "cm-market": "cm_get_stock_quote"}[name]
                for tool in result.tools:
                    if tool.name == target:
                        print(f"Schema for {target}:")
                        print(json.dumps(tool.inputSchema, ensure_ascii=True))
                if result.nextCursor:
                    print("More pages available")
                print("No market data requested.")

async def main():
    for name, url in SERVERS.items():
        try:
            await discover(name, url)
        except Exception as exc:
            print(f"Connection failed: {name} ({type(exc).__name__})")
            # Do not print transport details that could include private tokens.

if __name__ == "__main__":
    asyncio.run(main())
