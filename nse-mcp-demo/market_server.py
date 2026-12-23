from mcp.server.fastmcp import FastMCP

mcp = FastMCP("knowledge-ninja-sample-market")

# Fictional values; not NSE prices or actual listed companies.
CLOSES = {"DEMO-A": [100, 104, 102, 105],
          "DEMO-B": [200, 198, 201, 196]}

@mcp.tool()
def sample_history(symbol: str) -> dict:
    """Return fictional daily closing values for a demo symbol."""
    if symbol not in CLOSES:
        return {"error": "Unknown demo symbol", "source": "fictional"}
    return {"symbol": symbol, "closes": CLOSES[symbol],
            "source": "fictional"}

if __name__ == "__main__":
    mcp.run(transport="stdio")
