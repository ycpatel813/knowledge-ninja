"""Original inventory check example for Knowledge Ninja."""
from time import perf_counter
from typing import Annotated
import sys
from pydantic import BaseModel, Field
from mcp.server import MCPServer, MethodMiddleware

class AuditCalls(MethodMiddleware):
    async def on_call_tool(self, ctx, params, call_next):
        start = perf_counter()
        try:
            return await call_next(ctx, params)
        finally:
            ms = (perf_counter() - start) * 1000
            print(f"[audit] {params.name}: {ms:.2f} ms", file=sys.stderr)

server = MCPServer("Inventory Check", middleware=[AuditCalls()])

# Fictional inventory, read-only; no external API or account.
STOCK = {"KB-101": 12, "MS-202": 4}

class StockResult(BaseModel):
    sku: str
    requested: int
    stock: int
    can_fulfill: bool

@server.tool()
def check_stock(
    sku: str,
    quantity: Annotated[int, Field(gt=0, le=100)],
) -> StockResult:
    """Check stock availability without placing an order."""
    available = STOCK.get(sku, 0)
    return StockResult(
        sku=sku, requested=quantity, stock=available,
        can_fulfill=available >= quantity,
    )

if __name__ == "__main__":
    server.run(transport="stdio")
