"""A tiny deterministic, instrumented tool-routing agent."""
import mlflow

ORDERS = {"KN-104": "SHIPPED", "KN-105": "PENDING"}

@mlflow.trace(span_type="TOOL", name="lookup_order")
def lookup_order(order_id: str) -> str:
    return ORDERS[order_id]

@mlflow.trace(span_type="AGENT", name="order_agent")
def order_agent(question: str, fixed: bool = False) -> str:
    # Route a synthetic request to the local lookup tool.
    order_id = question.split()[-1]
    if fixed:
        order_id = order_id.upper()
    return lookup_order(order_id)
