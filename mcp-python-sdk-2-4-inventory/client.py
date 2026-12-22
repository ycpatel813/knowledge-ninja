"""Call the real local MCP server using SDK 2.4."""
import asyncio
from importlib.metadata import version
from pathlib import Path
import sys
from mcp import Client, StdioServerParameters

async def main():
    print("MCP SDK version:", version("mcp"), flush=True)
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
    )
    async with Client(params) as client:
        listed = await client.list_tools()
        print("Tools:", [tool.name for tool in listed.tools], flush=True)
        cases = [("KB-101", 3, True), ("MS-202", 8, False), ("KB-101", 0, None)]
        for sku, qty, expected in cases:
            print(f"\nRequest: {sku}, quantity={qty}", flush=True)
            response = await client.call_tool(
                "check_stock", {"sku": sku, "quantity": qty}
            )
            if response.is_error:
                print("REJECTED:", response.content[0].text, flush=True)
                assert expected is None
            else:
                print("Result:", response.structured_content, flush=True)
                assert expected is not None
                assert response.structured_content["can_fulfill"] is expected
    print("\nAll 3 checks passed.", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
