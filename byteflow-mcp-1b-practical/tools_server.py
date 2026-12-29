from mcp.server.fastmcp import FastMCP

mcp = FastMCP("inventory-demo")
STOCK = {"KB-101": 7, "MS-202": 12}
PRICE = {"KB-101": 1499, "MS-202": 599}

@mcp.tool()
def get_stock(sku: str) -> int:
    """Return the available quantity for an inventory SKU."""
    if sku not in STOCK:
        raise ValueError("Unknown SKU")
    return STOCK[sku]

@mcp.tool()
def get_price(sku: str) -> int:
    """Return the unit price in INR for an inventory SKU."""
    if sku not in PRICE:
        raise ValueError("Unknown SKU")
    return PRICE[sku]

if __name__ == "__main__":
    mcp.run(transport="stdio")
